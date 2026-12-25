"""Unit and integration tests for Bolivia Science Harvester, DuckDB Analytics, and OKF datasets."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

import harvest_bolivia

from biblio_okf.bolivia_analytics import BoliviaScienceAnalytics, validate_readonly_sql


@pytest.fixture(scope="module")
def harvested_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Harvest a complete baseline dataset into an isolated temporary directory."""
    out_dir = tmp_path_factory.mktemp("bolivia_data")
    result = harvest_bolivia.harvest_bolivia(mode="baseline", out_dir=out_dir)
    assert result["data_mode"] == "baseline_curated"
    return out_dir


def test_harvest_produces_all_files_and_hashes(harvested_dir: Path) -> None:
    expected_stems = [
        "bolivia_works",
        "bolivia_institutions",
        "bolivia_collaborations",
        "bolivia_topics",
        "bolivia_annual",
    ]
    for stem in expected_stems:
        assert (harvested_dir / f"{stem}.csv").exists()
        assert (harvested_dir / f"{stem}.parquet").exists()

    summary_path = harvested_dir / "dashboard_summary.json"
    manifest_path = harvested_dir / "manifest_hashes.json"
    assert summary_path.exists()
    assert manifest_path.exists()

    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert summary["kpis"]["corpus_works_count"] >= 120
    assert summary["kpis"]["departments_covered"] == 9
    assert summary["kpis"]["year_range"] == [2010, 2026]
    assert len(summary["sources_coverage"]) >= 5
    for w in summary["recent_works"] + summary["top_cited_works"]:
        assert not w["doi"]
        assert not w["openalex_id"]
        assert not w["arxiv_id"]
        assert not w["oa_url"]
        assert not w["url"]
        assert "/works/W" not in str(w["oa_url"])

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    script_sha = hashlib.sha256((REPO_ROOT / "scripts/harvest_bolivia.py").read_bytes()).hexdigest()
    assert manifest["script"]["sha256"] == script_sha

    for filename, meta in manifest["files"].items():
        actual_sha = hashlib.sha256((harvested_dir / filename).read_bytes()).hexdigest()
        assert meta["sha256"] == actual_sha


def test_auto_mode_graceful_fallback(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def _fail_live(timeout_sec: float = 5.0):
        return None

    monkeypatch.setattr(harvest_bolivia, "_try_live_harvest", _fail_live)
    res = harvest_bolivia.harvest_bolivia(mode="auto", out_dir=tmp_path)
    assert res["data_mode"] == "baseline_curated"
    assert (tmp_path / "bolivia_works.parquet").exists()


def test_analytics_summary_and_dimensions(harvested_dir: Path) -> None:
    with BoliviaScienceAnalytics(data_dir=harvested_dir) as analytics:
        summary = analytics.get_summary()
        assert summary["kpis"]["total_works"] > 20000
        assert 50.0 < summary["kpis"]["oa_rate"] < 85.0

        trends = analytics.get_annual_trends(year_from=2018, year_to=2024)
        assert [row["year"] for row in trends] == list(range(2018, 2025))

        insts = analytics.get_institutions(limit=5, sort_by="works_count")
        assert len(insts) == 5
        assert insts[0]["short_name"] == "UMSA"
        assert insts[0]["ror_id"].startswith("https://ror.org/")

        insts_oa = analytics.get_institutions(limit=5, sort_by="oa_rate")
        assert insts_oa[0]["oa_rate"] >= insts_oa[-1]["oa_rate"]

        collabs = analytics.get_collaborations(limit=10)
        assert len(collabs) == 10
        assert collabs[0]["country_code"] == "US"

        topics = analytics.get_topics(limit=15)
        assert len(topics) >= 7
        topic_names = {t["topic_name"] for t in topics}
        assert "Medicina y Salud Pública" in topic_names
        assert "Ciencias de la Tierra y Ambiente/Litio" in topic_names


def test_analytics_invalid_sort_rejected(harvested_dir: Path) -> None:
    with (
        BoliviaScienceAnalytics(data_dir=harvested_dir) as analytics,
        pytest.raises(ValueError, match="Invalid sort_by"),
    ):
        analytics.get_institutions(sort_by="works_count; DROP TABLE works")


def test_search_local_works_filters(harvested_dir: Path) -> None:
    with BoliviaScienceAnalytics(data_dir=harvested_dir) as analytics:
        lithium = analytics.search_local_works(query="lithium", limit=20)
        assert len(lithium) >= 1
        assert all(
            "lithium" in (w["title"] + " " + w["abstract"]).lower()
            for w in lithium
        )

        umsa_oa = analytics.search_local_works(
            institution="San Andrés",
            year_from=2020,
            year_to=2026,
            open_access_only=True,
            limit=30,
        )
        assert len(umsa_oa) >= 1
        assert all(w["is_open_access"] is True and 2020 <= w["year"] <= 2026 for w in umsa_oa)

        med = analytics.search_local_works(topic="Medicina", limit=15)
        assert len(med) >= 1


def test_execute_readonly_sql_allows_select_and_with(harvested_dir: Path) -> None:
    with BoliviaScienceAnalytics(data_dir=harvested_dir) as analytics:
        res = analytics.execute_readonly_sql(
            "SELECT department, COUNT(*) AS inst_n, SUM(works_count) AS total_w "
            "FROM institutions GROUP BY department ORDER BY total_w DESC",
            limit=5,
        )
        assert res["row_count"] == 5
        assert res["truncated"] is True
        assert res["columns"] == ["department", "inst_n", "total_w"]
        assert res["rows"][0]["department"] == "La Paz"

        cte_res = analytics.execute_readonly_sql(
            "WITH top_yr AS (SELECT year, works_count FROM annual WHERE year >= 2022) "
            "SELECT MAX(works_count) AS peak_works FROM top_yr"
        )
        assert cte_res["row_count"] == 1
        assert cte_res["rows"][0]["peak_works"] >= 2800


@pytest.mark.parametrize(
    "bad_sql",
    [
        "",
        "SELECT * FROM works; DROP TABLE works",
        "SELECT * FROM works -- comment",
        "SELECT /* inline */ * FROM works",
        "INSERT INTO works (id) VALUES ('x')",
        "UPDATE works SET cited_by_count = 0",
        "DELETE FROM works",
        "DROP TABLE works",
        "ALTER TABLE works ADD COLUMN x INT",
        "COPY works TO '/tmp/out.csv'",
        "ATTACH '/tmp/evil.db' AS evil",
        "EXPORT DATABASE '/tmp/dump'",
        "LOAD httpfs",
        "INSTALL httpfs",
        "PRAGMA table_info('works')",
        "SELECT * FROM read_csv('/etc/passwd')",
        "SELECT * FROM read_parquet('data/bolivia_works.parquet')",
        "SELECT * FROM 'https://evil.example/a.parquet'",
        "SELECT * FROM 'file:///etc/passwd'",
    ],
)
def test_execute_readonly_sql_rejects_unsafe_queries(
    harvested_dir: Path, bad_sql: str
) -> None:
    with pytest.raises(ValueError):
        validate_readonly_sql(bad_sql)

    with (
        BoliviaScienceAnalytics(data_dir=harvested_dir) as analytics,
        pytest.raises(ValueError),
    ):
        analytics.execute_readonly_sql(bad_sql)


def test_okf_datasets_integrity_and_hashes() -> None:
    import csv
    import re

    knowledge_dir = REPO_ROOT / "knowledge"
    datasets_dir = knowledge_dir / "datasets"
    assert (datasets_dir / "index.md").exists()
    index_text = (datasets_dir / "index.md").read_text(encoding="utf-8")
    assert not index_text.lstrip().startswith("---"), "knowledge/datasets/index.md must not have frontmatter"

    dataset_specs = [
        ("bolivia-annual", "bolivia_annual", "stable", "process:bolivia-science-harvester", True),
        ("bolivia-science-works", "bolivia_works", "stable", "process:bolivia-science-harvester", True),
        ("bolivia-institutions", "bolivia_institutions", "stable", "process:bolivia-science-harvester", True),
        ("bolivia-collaborations", "bolivia_collaborations", "stable", "process:bolivia-science-harvester", True),
        ("bolivia-topics", "bolivia_topics", "stable", "process:bolivia-science-harvester", True),
        ("bolivia-dept-disciplines", "bolivia_dept_disciplines", "draft", "antigravity/ciencia-odkn-builder-0.3", False),
        ("bolivia-inst-disciplines", "bolivia_inst_disciplines", "draft", "antigravity/ciencia-odkn-builder-0.3", False),
        ("bolivia-inst-collaborations", "bolivia_inst_collaborations", "draft", "antigravity/ciencia-odkn-builder-0.3", False),
        ("bolivia-source-coverage", "bolivia_source_coverage", "draft", "antigravity/ciencia-odkn-builder-0.3", False),
        ("bolivia-institution-audit", "bolivia_institution_audit", "draft", "antigravity/ciencia-odkn-builder-0.3", False),
    ]
    for slug, stem, expected_status, expected_gen_by, require_wd_ref in dataset_specs:
        md_path = datasets_dir / f"{slug}.md"
        dp_path = datasets_dir / slug / "datapackage.yaml"
        csv_path = datasets_dir / slug / f"{stem}.csv"
        pq_path = datasets_dir / slug / f"{stem}.parquet"
        processed_csv = REPO_ROOT / "data" / "processed" / "datasets" / f"{stem}.csv"
        processed_pq = REPO_ROOT / "data" / "processed" / "datasets" / f"{stem}.parquet"
        assert md_path.exists()
        assert dp_path.exists()
        assert csv_path.exists()
        assert pq_path.exists()
        assert processed_csv.exists()
        assert processed_pq.exists()
        assert csv_path.read_bytes() == processed_csv.read_bytes()
        assert pq_path.read_bytes() == processed_pq.read_bytes()

        raw = md_path.read_text(encoding="utf-8")
        parts = raw.split("---", 2)
        assert len(parts) == 3
        fm = yaml.safe_load(parts[1])
        body = parts[2]

        assert fm["type"] == "Dataset"
        assert fm["resource"] == f"/datasets/{slug}/{stem}.csv"
        assert fm["status"] == expected_status
        assert "TLP:CLEAR" in fm["tags"]
        assert fm["generated"]["by"] == expected_gen_by

        assert isinstance(fm["sources"], list) and len(fm["sources"]) >= 1
        for src in fm["sources"]:
            assert isinstance(src, dict) and src["id"] and src["resource"].startswith("/")
            assert f"[^{src['id']}]" in body

        x_odkn = fm["x-odkn"]
        assert "labels" in x_odkn and "pref_label" in x_odkn["labels"]
        coverage = x_odkn["coverage"]
        assert coverage["temporal"]["start"] <= coverage["temporal"]["end"]
        assert len(coverage["spatial_bbox"]) == 4

        dp_sha = hashlib.sha256(dp_path.read_bytes()).hexdigest()
        csv_bytes = csv_path.read_bytes()
        csv_sha = hashlib.sha256(csv_bytes).hexdigest()

        meta_entry = x_odkn["metadata"][0]
        assert meta_entry["standard"] == "datapackage/2.0"
        assert meta_entry["path"] == f"/datasets/{slug}/datapackage.yaml"
        assert meta_entry["sha256"] == dp_sha
        assert meta_entry["license"] == "CC-BY-4.0"

        contract_entry = x_odkn["contracts"][0]
        assert contract_entry["standard"] == "tableschema/datapackage"
        assert contract_entry["path"] == f"/datasets/{slug}/datapackage.yaml"
        assert contract_entry["sha256"] == dp_sha

        dist_entry = x_odkn["distributions"][0]
        assert dist_entry["path"] == f"/datasets/{slug}/{stem}.csv"
        assert dist_entry["sha256"] == csv_sha
        assert dist_entry["byte_size"] == len(csv_bytes)
        assert dist_entry["format"] == "csv"

        assert len(x_odkn["distributions"]) == 2
        assert x_odkn["distributions"][1]["format"] == "parquet"

        relations = x_odkn["relations"]
        assert any(
            r.get("predicate") == "dct:spatial" and r.get("path") == "/concepts/bolivia.md"
            for r in relations
        )
        if require_wd_ref:
            assert any(str(r.get("ref", "")).startswith("wd:Q") for r in relations)

        dp = yaml.safe_load(dp_path.read_text(encoding="utf-8"))
        assert len(dp["resources"]) == 2
        res = dp["resources"][0]
        assert res["format"] == "csv"
        assert res["path"] == f"{stem}.csv"
        dp_fields = [f["name"] for f in res["schema"]["fields"]]
        assert len(dp_fields) >= 5
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            csv_header = next(csv.reader(handle))
        assert dp_fields == csv_header
        assert "<!--" not in raw
        assert not re.search(r"\[\[[^\]]+\]\]", body)


def test_sql_equality_attester(harvested_dir: Path) -> None:
    """Exercise knowledge/attesters/sql_equality.py against sanctioned SQL computations and receipts."""
    import importlib.util
    import re

    attester_path = REPO_ROOT / "knowledge" / "attesters" / "sql_equality.py"
    assert attester_path.is_file()
    spec = importlib.util.spec_from_file_location("sql_equality", attester_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    comp_path = REPO_ROOT / "knowledge" / "computations" / "annual-production-bo.md"
    comp_text = comp_path.read_text(encoding="utf-8")
    sql_blocks = re.findall(r"```sql\n(.*?)```", comp_text, flags=re.DOTALL)
    assert len(sql_blocks) == 1
    sanctioned_sql = sql_blocks[0].strip()

    variant_sql = f"/* audit */ {sanctioned_sql.lower().replace('select', 'select  ')}; -- ok"
    with BoliviaScienceAnalytics(data_dir=harvested_dir) as analytics:
        rows = analytics.get_annual_trends(year_from=2020, year_to=2024)
        receipt = {
            "executed_sql": variant_sql,
            "row_count": len(rows),
            "columns": list(rows[0].keys()),
            "rows": rows,
        }
        verdict = mod.attest(
            sanctioned_sql=sanctioned_sql,
            receipt=receipt,
            claimed_value=rows[0]["year"],
        )
        assert verdict["ok"] is True
        assert verdict["reason"] is None
        assert verdict["details"]["row_count"] == len(rows)

        bad_claim = mod.attest(
            sanctioned_sql=sanctioned_sql,
            receipt=receipt,
            claimed_value=1999,
        )
        assert bad_claim["ok"] is False
        assert "claimed value" in bad_claim["reason"]

    tampered = mod.attest(
        sanctioned_sql=sanctioned_sql,
        receipt={
            "executed_sql": "SELECT year FROM annual ORDER BY year DESC",
            "row_count": 5,
            "columns": ["year"],
        },
    )
    assert tampered["ok"] is False
    assert "does not match" in tampered["reason"]

    assert mod.attest(sanctioned_sql=sanctioned_sql, receipt={"row_count": 1, "columns": ["a"]})["ok"] is False
    assert mod.attest(sanctioned_sql=sanctioned_sql, receipt={"executed_sql": sanctioned_sql, "row_count": True, "columns": ["a"]})["ok"] is False
    assert mod.attest(sanctioned_sql=sanctioned_sql, receipt={"executed_sql": sanctioned_sql, "row_count": 1, "columns": "year"})["ok"] is False


def test_default_data_dir_populated_with_all_10_tables() -> None:
    """Verify repo data/processed/datasets loads all 10 tables in DuckDB with 9/9 departments and 505 works."""
    data_dir = REPO_ROOT / "data" / "processed" / "datasets"
    for stem in (
        "bolivia_works",
        "bolivia_institutions",
        "bolivia_collaborations",
        "bolivia_topics",
        "bolivia_annual",
        "bolivia_dept_disciplines",
        "bolivia_inst_disciplines",
        "bolivia_inst_collaborations",
        "bolivia_source_coverage",
        "bolivia_institution_audit",
    ):
        assert (data_dir / f"{stem}.csv").exists()
        assert (data_dir / f"{stem}.parquet").exists()

    with BoliviaScienceAnalytics() as analytics:
        summary = analytics.get_summary()
        assert summary["kpis"]["corpus_works_count"] == 505
        assert summary["kpis"]["active_institutions"] == 47
        assert len(summary["departments"]) == 9
        assert all(int(d["institutions_count"]) >= 1 for d in summary["departments"])

        insts = analytics.get_institutions(limit=100)
        assert len(insts) == 47
        inst_depts = {r["department"] for r in insts}
        assert len(inst_depts) == 9
        assert {"Tarija", "Pando"}.issubset(inst_depts)
        short_names = {r["short_name"] for r in insts}
        assert {"UMSA", "UAJMS", "UAP"}.issubset(short_names)

        # Verify all 10 tables are queryable via DuckDB and helper methods
        dept_disc = analytics.get_dept_disciplines(limit=200)
        assert len(dept_disc) == 118
        assert len({r["codigo_ine_dep"] for r in dept_disc}) == 9

        inst_disc = analytics.get_inst_disciplines(limit=500)
        assert len(inst_disc) == 298

        inst_collabs = analytics.get_inst_collaborations(limit=1000)
        assert len(inst_collabs) == 555

        src_cov = analytics.get_source_coverage()
        assert len(src_cov) == 7

        audit = analytics.get_institution_audit()
        assert len(audit) == 55
        assert sum(1 for r in audit if r["audit_status"] == "verified") == 47
        assert sum(1 for r in audit if r["audit_status"] == "quarantined_homonym") == 8

        corrob_sql = analytics.execute_readonly_sql(
            "SELECT COUNT(*) AS total, SUM(CASE WHEN sources_count >= 2 THEN 1 ELSE 0 END) AS multi FROM works"
        )
        assert corrob_sql["rows"][0]["total"] == 505
        assert corrob_sql["rows"][0]["multi"] == 340

