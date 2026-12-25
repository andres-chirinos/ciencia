"""DuckDB-backed analytical engine for Bolivia Science ODKN v0.4 / OKF v0.3 datasets.

Loads harvested Parquet (with CSV fallback) tables into an isolated in-memory
DuckDB instance (`works`, `institutions`, `collaborations`, `topics`, `annual`),
disables external filesystem/network access after loading, and provides both
structured query methods and a strictly read-only SQL execution gate.
"""

from __future__ import annotations

import json
import re
import threading
from pathlib import Path
from typing import Any, Self

import duckdb

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = REPO_ROOT / "data" / "processed" / "datasets"

TABLE_FILES: dict[str, str] = {
    "works": "bolivia_works",
    "institutions": "bolivia_institutions",
    "collaborations": "bolivia_collaborations",
    "topics": "bolivia_topics",
    "annual": "bolivia_annual",
}

OPTIONAL_TABLE_FILES: dict[str, str] = {
    "dept_disciplines": "bolivia_dept_disciplines",
    "inst_disciplines": "bolivia_inst_disciplines",
    "inst_collaborations": "bolivia_inst_collaborations",
    "source_coverage": "bolivia_source_coverage",
    "institution_audit": "bolivia_institution_audit",
}

ALLOWED_INSTITUTION_SORTS: dict[str, str] = {
    "works_count": "works_count DESC",
    "cited_by_count": "cited_by_count DESC",
    "oa_works_count": "oa_works_count DESC",
    "oa_rate": "oa_rate DESC",
    "avg_citations": "avg_citations DESC",
    "h_index_est": "h_index_est DESC",
    "intl_collab_rate": "intl_collab_rate DESC",
    "orcid_researchers_count": "orcid_researchers_count DESC",
    "scielo_works_count": "scielo_works_count DESC",
    "corpus_works_count": "corpus_works_count DESC",
    "name": "name ASC",
    "rank": "rank ASC",
}

# Forbidden SQL tokens (case-insensitive) for read-only analytical sandbox.
FORBIDDEN_SQL_KEYWORDS = re.compile(
    r"\b("
    r"insert|update|delete|drop|alter|create|replace|truncate|"
    r"copy|attach|detach|export|import|load|install|pragma|"
    r"call|exec|execute|set|use|vacuum|"
    r"read_csv|read_csv_auto|read_parquet|read_json|read_json_auto|"
    r"read_text|read_blob|glob|duckdb_secrets|sqlite_attach|postgres_attach"
    r")\b",
    re.IGNORECASE,
)

FORBIDDEN_SQL_SCHEMES = re.compile(r"(http://|https://|ftp://|s3://|file:|\bhttp\b)", re.IGNORECASE)


def validate_readonly_sql(sql: str) -> str:
    """Validate that `sql` is a safe single-statement SELECT/WITH query.

    Raises ValueError on empty input, multiple statements, SQL comments,
    mutation/DDL/extension keywords, file/network readers, or URI schemes.
    """
    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL query must be a non-empty string.")

    cleaned = sql.strip()
    if ";" in cleaned:
        raise ValueError("Semicolons and multi-statement SQL queries are forbidden.")
    if "--" in cleaned or "/*" in cleaned or "*/" in cleaned:
        raise ValueError("SQL comments are forbidden in read-only query mode.")

    if not re.match(r"^(select|with)\b", cleaned, re.IGNORECASE):
        raise ValueError("Only SELECT or WITH read-only queries are permitted.")

    kw_match = FORBIDDEN_SQL_KEYWORDS.search(cleaned)
    if kw_match:
        raise ValueError(f"Forbidden SQL keyword or function: '{kw_match.group(1)}'.")

    scheme_match = FORBIDDEN_SQL_SCHEMES.search(cleaned)
    if scheme_match:
        raise ValueError(f"Forbidden URI/external access token in SQL: '{scheme_match.group(1)}'.")

    return cleaned


class BoliviaScienceAnalytics:
    """In-memory DuckDB analytical engine over Bolivia scientific production tables."""

    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = Path(data_dir).resolve() if data_dir is not None else DEFAULT_DATA_DIR
        if not self.data_dir.exists():
            raise FileNotFoundError(f"Bolivia data directory does not exist: {self.data_dir}")

        self._lock = threading.RLock()
        self._conn = duckdb.connect(database=":memory:")
        self._loaded_sources: dict[str, str] = {}
        self._optional_tables: set[str] = set()
        self._load_tables()

    def _load_tables(self) -> None:
        """Materialize Parquet (preferred) or CSV files as in-memory DuckDB tables."""
        with self._lock:
            for table_name, file_stem in TABLE_FILES.items():
                parquet_path = self.data_dir / f"{file_stem}.parquet"
                csv_path = self.data_dir / f"{file_stem}.csv"
                if parquet_path.exists():
                    safe_path = str(parquet_path).replace("'", "''")
                    self._conn.execute(
                        f"CREATE TABLE {table_name} AS SELECT * FROM read_parquet('{safe_path}')"
                    )
                    self._loaded_sources[table_name] = str(parquet_path)
                elif csv_path.exists():
                    safe_path = str(csv_path).replace("'", "''")
                    self._conn.execute(
                        f"CREATE TABLE {table_name} AS SELECT * FROM read_csv_auto('{safe_path}', header=true)"
                    )
                    self._loaded_sources[table_name] = str(csv_path)
                else:
                    raise FileNotFoundError(
                        f"Missing dataset file for '{table_name}': expected {parquet_path} or {csv_path}"
                    )

            for table_name, file_stem in OPTIONAL_TABLE_FILES.items():
                parquet_path = self.data_dir / f"{file_stem}.parquet"
                csv_path = self.data_dir / f"{file_stem}.csv"
                if parquet_path.exists():
                    safe_path = str(parquet_path).replace("'", "''")
                    self._conn.execute(
                        f"CREATE TABLE {table_name} AS SELECT * FROM read_parquet('{safe_path}')"
                    )
                    self._loaded_sources[table_name] = str(parquet_path)
                    self._optional_tables.add(table_name)
                elif csv_path.exists():
                    safe_path = str(csv_path).replace("'", "''")
                    self._conn.execute(
                        f"CREATE TABLE {table_name} AS SELECT * FROM read_csv_auto('{safe_path}', header=true)"
                    )
                    self._loaded_sources[table_name] = str(csv_path)
                    self._optional_tables.add(table_name)

            # Lock down external file/HTTP access inside DuckDB after in-memory load.
            self._conn.execute("SET enable_external_access = false")

    def close(self) -> None:
        """Close the underlying DuckDB connection."""
        with self._lock:
            self._conn.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        self.close()

    def _query_dicts(self, sql: str, params: list[Any] | None = None) -> list[dict[str, Any]]:
        """Execute a parameterized query and return a list of row dicts."""
        with self._lock:
            cursor = self._conn.execute(sql, params or [])
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
        return [dict(zip(columns, row)) for row in rows]

    def get_summary(self) -> dict[str, Any]:
        """Return full national summary (from dashboard_summary.json or computed dynamically)."""
        for summary_file in (
            self.data_dir / "dashboard_summary.json",
            self.data_dir.parent / "dashboard_summary.json",
        ):
            if summary_file.exists():
                return json.loads(summary_file.read_text(encoding="utf-8"))

        annual = self.get_annual_trends()
        institutions = self.get_institutions(limit=25)
        collaborations = self.get_collaborations(limit=20)
        topics = self.get_topics(limit=15)
        recent_works = self._query_dicts(
            "SELECT * FROM works ORDER BY publication_date DESC, cited_by_count DESC LIMIT 20"
        )
        total_works = sum(int(r["works_count"]) for r in annual)
        total_oa = sum(int(r["oa_works_count"]) for r in annual)
        total_cit = sum(int(r["cited_by_count"]) for r in annual)
        total_intl = sum(int(r["intl_collab_works"]) for r in annual)
        corpus_count = self._query_dicts("SELECT COUNT(*) AS n FROM works")[0]["n"]

        return {
            "kpis": {
                "total_works": total_works,
                "total_oa_works": total_oa,
                "oa_rate": round(total_oa / max(1, total_works) * 100.0, 2),
                "total_citations": total_cit,
                "avg_citations": round(total_cit / max(1, total_works), 2),
                "active_institutions": len(institutions),
                "partner_countries": len(collaborations),
                "intl_collab_rate": round(total_intl / max(1, total_works) * 100.0, 2),
                "corpus_works_count": int(corpus_count),
            },
            "annual_trends": annual,
            "institutions": institutions,
            "collaborations": collaborations,
            "topics": topics,
            "recent_works": recent_works,
            "sources_coverage": [],
            "provenance": {"data_mode": "duckdb_computed"},
        }

    def get_annual_trends(
        self, year_from: int | None = None, year_to: int | None = None
    ) -> list[dict[str, Any]]:
        """Return annual Bolivian scholarly metrics filtered by optional year bounds."""
        clauses: list[str] = []
        params: list[Any] = []
        if year_from is not None:
            clauses.append("year >= ?")
            params.append(int(year_from))
        if year_to is not None:
            clauses.append("year <= ?")
            params.append(int(year_to))
        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        return self._query_dicts(f"SELECT * FROM annual {where_sql} ORDER BY year ASC", params)

    def get_institutions(
        self, limit: int = 25, sort_by: str = "works_count"
    ) -> list[dict[str, Any]]:
        """Return Bolivian academic institutions sorted by an allowlisted metric."""
        order_clause = ALLOWED_INSTITUTION_SORTS.get(sort_by)
        if not order_clause:
            raise ValueError(
                f"Invalid sort_by '{sort_by}'. Allowed: {', '.join(sorted(ALLOWED_INSTITUTION_SORTS))}"
            )
        safe_limit = max(1, min(int(limit), 500))
        return self._query_dicts(
            f"SELECT * FROM institutions ORDER BY {order_clause} LIMIT ?",
            [safe_limit],
        )

    def get_collaborations(self, limit: int = 20) -> list[dict[str, Any]]:
        """Return top international partner countries ranked by shared works."""
        safe_limit = max(1, min(int(limit), 200))
        return self._query_dicts(
            "SELECT * FROM collaborations ORDER BY shared_works_count DESC LIMIT ?",
            [safe_limit],
        )

    def get_topics(self, limit: int = 15) -> list[dict[str, Any]]:
        """Return top scientific disciplines/topics in Bolivia ranked by works count."""
        safe_limit = max(1, min(int(limit), 200))
        return self._query_dicts(
            "SELECT * FROM topics ORDER BY works_count DESC LIMIT ?",
            [safe_limit],
        )

    def get_dept_disciplines(
        self, codigo_ine_dep: str = "", limit: int = 200
    ) -> list[dict[str, Any]]:
        """Return Department x Discipline specialization matrix when loaded."""
        if "dept_disciplines" not in self._optional_tables:
            return []
        safe_limit = max(1, min(int(limit), 500))
        dep_clean = (codigo_ine_dep or "").strip()
        if dep_clean:
            return self._query_dicts(
                "SELECT * FROM dept_disciplines WHERE codigo_ine_dep = ? ORDER BY works_count DESC LIMIT ?",
                [dep_clean, safe_limit],
            )
        return self._query_dicts(
            "SELECT * FROM dept_disciplines ORDER BY codigo_ine_dep ASC, works_count DESC LIMIT ?",
            [safe_limit],
        )

    def get_inst_disciplines(
        self, institution_id: str = "", limit: int = 200
    ) -> list[dict[str, Any]]:
        """Return Institution x Discipline breakdown when loaded."""
        if "inst_disciplines" not in self._optional_tables:
            return []
        safe_limit = max(1, min(int(limit), 1000))
        inst_clean = (institution_id or "").strip()
        if inst_clean:
            return self._query_dicts(
                "SELECT * FROM inst_disciplines WHERE institution_id = ? ORDER BY works_count DESC LIMIT ?",
                [inst_clean, safe_limit],
            )
        return self._query_dicts(
            "SELECT * FROM inst_disciplines ORDER BY works_count DESC LIMIT ?",
            [safe_limit],
        )

    def get_inst_collaborations(
        self, institution_id: str = "", country_code: str = "", limit: int = 200
    ) -> list[dict[str, Any]]:
        """Return Institution x Partner Country collaborations when loaded."""
        if "inst_collaborations" not in self._optional_tables:
            return []
        clauses: list[str] = []
        params: list[Any] = []
        if (institution_id or "").strip():
            clauses.append("institution_id = ?")
            params.append(institution_id.strip())
        if (country_code or "").strip():
            clauses.append("country_code = ?")
            params.append(country_code.strip().upper())
        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        safe_limit = max(1, min(int(limit), 1000))
        params.append(safe_limit)
        return self._query_dicts(
            f"SELECT * FROM inst_collaborations {where_sql} ORDER BY shared_works_count DESC LIMIT ?",
            params,
        )

    def get_source_coverage(self) -> list[dict[str, Any]]:
        """Return multi-source bibliographic coverage metrics when loaded."""
        if "source_coverage" not in self._optional_tables:
            return []
        return self._query_dicts("SELECT * FROM source_coverage ORDER BY works_total DESC")

    def get_institution_audit(self) -> list[dict[str, Any]]:
        """Return institutional forensic audit table when loaded."""
        if "institution_audit" not in self._optional_tables:
            return []
        return self._query_dicts(
            "SELECT * FROM institution_audit ORDER BY audit_status ASC, raw_works_count DESC"
        )

    def search_local_works(
        self,
        query: str = "",
        institution: str = "",
        topic: str = "",
        year_from: int | None = None,
        year_to: int | None = None,
        open_access_only: bool = False,
        limit: int = 25,
    ) -> list[dict[str, Any]]:
        """Filter the local Bolivia works corpus with parameterized DuckDB predicates."""
        clauses: list[str] = []
        params: list[Any] = []

        q_clean = (query or "").strip()
        if q_clean:
            pattern = f"%{q_clean}%"
            clauses.append(
                "(title ILIKE ? OR abstract ILIKE ? OR authors ILIKE ? OR venue ILIKE ? OR topics ILIKE ?)"
            )
            params.extend([pattern, pattern, pattern, pattern, pattern])

        inst_clean = (institution or "").strip()
        if inst_clean:
            inst_pat = f"%{inst_clean}%"
            clauses.append("(institutions ILIKE ? OR primary_institution ILIKE ?)")
            params.extend([inst_pat, inst_pat])

        topic_clean = (topic or "").strip()
        if topic_clean:
            topic_pat = f"%{topic_clean}%"
            clauses.append("(primary_topic ILIKE ? OR topics ILIKE ?)")
            params.extend([topic_pat, topic_pat])

        if year_from is not None:
            clauses.append("year >= ?")
            params.append(int(year_from))
        if year_to is not None:
            clauses.append("year <= ?")
            params.append(int(year_to))
        if open_access_only:
            clauses.append("is_open_access = TRUE")

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        safe_limit = max(1, min(int(limit), 500))
        params.append(safe_limit)

        return self._query_dicts(
            f"SELECT * FROM works {where_sql} ORDER BY cited_by_count DESC, year DESC LIMIT ?",
            params,
        )

    def execute_readonly_sql(self, sql: str, limit: int = 100) -> dict[str, Any]:
        """Execute a strictly validated read-only SQL query on registered in-memory tables."""
        cleaned = validate_readonly_sql(sql)
        safe_limit = max(1, min(int(limit), 1000))
        wrapped = f"SELECT * FROM ({cleaned}) AS _ro_subquery LIMIT {safe_limit + 1}"

        with self._lock:
            cursor = self._conn.execute(wrapped)
            columns = [desc[0] for desc in cursor.description]
            raw_rows = cursor.fetchmany(safe_limit + 1)

        truncated = len(raw_rows) > safe_limit
        trimmed_rows = raw_rows[:safe_limit]
        rows_dicts = [dict(zip(columns, row)) for row in trimmed_rows]
        return {
            "columns": columns,
            "rows": rows_dicts,
            "row_count": len(rows_dicts),
            "truncated": truncated,
        }
