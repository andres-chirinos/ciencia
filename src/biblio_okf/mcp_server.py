"""Pure Python MCP JSON-RPC 2.0 server (protocolVersion 2025-03-26) for ODKN v0.4 / OKF v0.3.

Supports both stdio (newline-delimited JSON-RPC on stdin/stdout, logs strictly to
stderr) and Streamable HTTP (/mcp with Mcp-Session-Id, localhost Origin check,
DELETE /mcp, /health, /.well-known/odkn.json, and /.well-known/okf.json) without
any external `mcp` SDK.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import uuid
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import duckdb
import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse

from biblio_okf.bolivia_analytics import BoliviaScienceAnalytics
from biblio_okf.federated import ALL_SOURCES, WORK_SOURCES, FederatedSearcher
from biblio_okf.okf_exporter import export_to_okf_bundle

PROTOCOL_VERSION = "2025-03-26"
SERVER_NAME = "biblio-okf-mcp"
SERVER_VERSION = "0.1.0"
ODKN_VERSION = "0.4"
OKF_VERSION = "0.3"
CANONICAL_RESOURCE_PREFIX = "odkn://bolivia-science/"
LEGACY_RESOURCE_PREFIX = "okf://bolivia-science/"
DEFAULT_REPO_ROOT = Path(__file__).resolve().parent.parent.parent

logger = logging.getLogger(SERVER_NAME)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stderr)
    _handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    logger.addHandler(_handler)
logger.setLevel(logging.INFO)
logger.propagate = False


def _json_text(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2, default=str)


def _tool_result(payload: Any, *, is_error: bool = False) -> dict[str, Any]:
    text = payload if isinstance(payload, str) else _json_text(payload)
    return {
        "content": [{"type": "text", "text": text}],
        "isError": is_error,
    }


def _search_schema(include_sources: bool = False) -> dict[str, Any]:
    props: dict[str, Any] = {
        "query": {"type": "string", "description": "Search query string."},
        "limit": {"type": "integer", "default": 10, "description": "Maximum results per source."},
        "country": {"type": "string", "description": "Optional ISO 3166-1 alpha-2 country code (e.g. BO)."},
        "year_from": {"type": "integer", "description": "Minimum publication year."},
        "year_to": {"type": "integer", "description": "Maximum publication year."},
        "open_access": {"type": "boolean", "default": False, "description": "Filter open access works only."},
        "offline": {"type": "boolean", "default": False, "description": "Use local cache and curated fallback."},
    }
    if include_sources:
        props["sources"] = {
            "oneOf": [
                {"type": "array", "items": {"type": "string"}},
                {"type": "string"},
            ],
            "description": "List or comma-separated source names (openalex, arxiv, crossref, semantic_scholar, europepmc, scielo, orcid).",
        }
    return {
        "type": "object",
        "properties": props,
        "required": ["query"],
    }


SOURCE_TOOLS: dict[str, tuple[str, str]] = {
    "biblio_search_openalex": ("openalex", "Search OpenAlex scholarly works with inverted-index abstracts and country filters."),
    "biblio_search_arxiv": ("arxiv", "Search arXiv preprints via safe Atom XML parser."),
    "biblio_search_crossref": ("crossref", "Search Crossref works and DOI bibliographic metadata."),
    "biblio_search_semantic_scholar": ("semantic_scholar", "Search Semantic Scholar Academic Graph papers, TLDRs, and openAccessPdf."),
    "biblio_search_europepmc": ("europepmc", "Search Europe PMC biomedical and life sciences publications."),
    "biblio_search_scielo": ("scielo", "Search SciELO Latin American and Bolivian open-access publications."),
    "biblio_search_orcid": ("orcid", "Search ORCID researcher profiles and institutional affiliations."),
}


TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "biblio_federated_search",
        "description": "Execute parallel federated bibliographic search across up to 7 open science databases with deterministic DOI/arXiv/title deduplication.",
        "inputSchema": _search_schema(include_sources=True),
    },
    *[
        {
            "name": tool_name,
            "description": desc,
            "inputSchema": _search_schema(include_sources=False),
        }
        for tool_name, (_, desc) in SOURCE_TOOLS.items()
    ],
    {
        "name": "biblio_get_work",
        "description": "Retrieve a single normalized scholarly work by DOI, arXiv ID, OpenAlex ID, or PMID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "identifier": {"type": "string", "description": "DOI, arXiv ID, OpenAlex ID, or PMID."},
                "source": {"type": "string", "description": "Optional preferred source connector."},
                "offline": {"type": "boolean", "default": False, "description": "Resolve from offline corpus only."},
            },
            "required": ["identifier"],
        },
    },
    {
        "name": "bolivia_science_query",
        "description": "Query the DuckDB-backed Bolivia Science Observatory using structured presets (summary, annual_trends, institutions, collaborations, topics, search_works, dept_disciplines, inst_disciplines, inst_collaborations, source_coverage, institution_audit) or safe read-only SELECT/WITH SQL.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "preset": {
                    "type": "string",
                    "enum": [
                        "summary",
                        "annual_trends",
                        "institutions",
                        "collaborations",
                        "topics",
                        "search_works",
                        "dept_disciplines",
                        "inst_disciplines",
                        "inst_collaborations",
                        "source_coverage",
                        "institution_audit",
                    ],
                    "description": "Analytical preset to run.",
                },
                "sql": {
                    "type": "string",
                    "description": "Read-only SELECT/WITH SQL over tables: works, institutions, collaborations, topics, annual, dept_disciplines, inst_disciplines, inst_collaborations, source_coverage, institution_audit.",
                },
                "query": {"type": "string", "description": "Keyword filter for search_works preset."},
                "institution": {"type": "string", "description": "Institution filter for search_works preset."},
                "institution_id": {"type": "string", "description": "OpenAlex institution_id filter for inst_disciplines / inst_collaborations presets."},
                "codigo_ine_dep": {"type": "string", "description": "INE-DPA department code (01-09) filter for dept_disciplines preset."},
                "country_code": {"type": "string", "description": "ISO-2 partner country code filter for inst_collaborations preset."},
                "topic": {"type": "string", "description": "Topic filter for search_works preset."},
                "year_from": {"type": "integer", "description": "Minimum year filter."},
                "year_to": {"type": "integer", "description": "Maximum year filter."},
                "open_access_only": {"type": "boolean", "default": False, "description": "Filter open access works in search_works."},
                "sort_by": {"type": "string", "default": "works_count", "description": "Sort column for institutions preset."},
                "limit": {"type": "integer", "default": 25, "description": "Maximum rows to return."},
            },
        },
    },
    {
        "name": "okf_export_bundle",
        "description": "Run a bibliographic search and export the resulting works into a valid ODKN v0.4 / OKF v0.3 bundle directory (index.md, log.md, .gitattributes, works/index.md, works/*.md).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query whose works will be exported."},
                "output_dir": {"type": "string", "description": "Destination directory for the ODKN/OKF bundle (defaults to .datamesh/exports/<slug>)."},
                "sources": {
                    "oneOf": [
                        {"type": "array", "items": {"type": "string"}},
                        {"type": "string"},
                    ],
                    "description": "Optional comma-separated or array of sources.",
                },
                "limit": {"type": "integer", "default": 10},
                "country": {"type": "string"},
                "year_from": {"type": "integer"},
                "year_to": {"type": "integer"},
                "open_access": {"type": "boolean", "default": False},
                "offline": {"type": "boolean", "default": False},
                "bundle_title": {"type": "string", "description": "Optional title for the exported ODKN/OKF bundle."},
            },
            "required": ["query"],
        },
    },
]


PROMPT_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "bolivia_literature_review",
        "description": "Structured scientific literature review workflow combining Bolivia national analytics and federated bibliographic search.",
        "arguments": [
            {"name": "topic", "description": "Research topic or keyword (e.g. litio, chagas, glaciares).", "required": True},
            {"name": "year_from", "description": "Start year for synthesis (e.g. 2018).", "required": False},
            {"name": "open_access_only", "description": "Whether to prioritize open access sources (true/false).", "required": False},
        ],
    },
    {
        "name": "bolivia_institution_benchmark",
        "description": "Benchmark Bolivian universities and research centers across productivity, citations, ROR identity, and open access rate.",
        "arguments": [
            {"name": "institution", "description": "Target Bolivian institution name or acronym (e.g. UMSA, UMSS).", "required": False},
            {"name": "metric", "description": "Primary ranking metric (works_count, oa_rate, avg_citations, h_index_est).", "required": False},
        ],
    },
    {
        "name": "cross_database_synthesis",
        "description": "Deduplicate and synthesize scholarly evidence across OpenAlex, arXiv, Crossref, Semantic Scholar, Europe PMC, SciELO, and ORCID.",
        "arguments": [
            {"name": "query", "description": "Cross-database search query.", "required": True},
            {"name": "sources", "description": "Comma-separated sources to compare.", "required": False},
        ],
    },
]


def _parse_sources_arg(raw: Any) -> list[str] | None:
    if raw is None:
        return None
    if isinstance(raw, list):
        return [str(s).strip() for s in raw if str(s).strip()]
    if isinstance(raw, str):
        items = [s.strip() for s in raw.split(",") if s.strip()]
        return items or None
    raise ValueError("'sources' must be a list of strings or comma-separated string.")


def _safe_export_dir(repo_root: Path, raw_output_dir: str | None, query: str) -> Path:
    if not raw_output_dir or not str(raw_output_dir).strip():
        slug = "".join(ch if ch.isalnum() else "-" for ch in query.lower()).strip("-")[:40] or "export"
        return (repo_root / ".datamesh" / "exports" / slug).resolve()

    raw_str = str(raw_output_dir).strip()
    if ".." in Path(raw_str).parts:
        raise ValueError("Path traversal ('..') is forbidden in output_dir.")

    candidate = Path(raw_str)
    if candidate.is_absolute():
        return candidate.resolve()
    resolved = (repo_root / candidate).resolve()
    if not resolved.is_relative_to(repo_root.resolve()):
        raise ValueError("Relative output_dir must stay within the repository root.")
    return resolved


class BiblioMCPServer:
    """Core protocol handler for Biblio-OKF MCP JSON-RPC 2.0 (2025-03-26)."""

    def __init__(
        self,
        *,
        repo_root: Path | None = None,
        data_dir: Path | None = None,
        searcher: FederatedSearcher | None = None,
        analytics: BoliviaScienceAnalytics | None = None,
    ) -> None:
        self.repo_root = Path(repo_root).resolve() if repo_root else DEFAULT_REPO_ROOT
        if data_dir is not None:
            self.data_dir = Path(data_dir).resolve()
        elif (self.repo_root / "data" / "processed" / "datasets").is_dir():
            self.data_dir = self.repo_root / "data" / "processed" / "datasets"
        else:
            self.data_dir = self.repo_root / "data"
        self.bundle_root = (
            self.repo_root / "knowledge"
            if (self.repo_root / "knowledge").is_dir()
            else self.repo_root
        )
        self._searcher = searcher
        self._analytics = analytics

    @property
    def searcher(self) -> FederatedSearcher:
        if self._searcher is None:
            self._searcher = FederatedSearcher(data_dir=self.data_dir)
        return self._searcher

    @property
    def analytics(self) -> BoliviaScienceAnalytics:
        if self._analytics is None:
            self._analytics = BoliviaScienceAnalytics(data_dir=self.data_dir)
        return self._analytics

    def close(self) -> None:
        if self._searcher is not None:
            self._searcher.close()
        if self._analytics is not None:
            self._analytics.close()

    def list_resources(self) -> list[dict[str, Any]]:
        resources: list[dict[str, Any]] = []

        manifest_file = self.bundle_root / ".odkn" / "manifest.json"
        if manifest_file.is_file():
            resources.append({
                "uri": f"{CANONICAL_RESOURCE_PREFIX}.odkn/manifest.json",
                "name": "Bolivia Open Science ODKN Manifest (.odkn/manifest.json)",
                "description": "ODKN v0.4 / OKF v0.3 discovery manifest indexing Layer 1 concepts and Layer 2/3 sidecars.",
                "mimeType": "application/json",
            })

        resources.append({
            "uri": f"{CANONICAL_RESOURCE_PREFIX}index.md",
            "name": "Bolivia Open Science Bundle Root Index",
            "description": "Progressive disclosure root index of the ODKN v0.4 / OKF v0.3 bundle.",
            "mimeType": "text/markdown",
        })
        if (self.bundle_root / "log.md").is_file():
            resources.append({
                "uri": f"{CANONICAL_RESOURCE_PREFIX}log.md",
                "name": "Bolivia Open Science Bundle Changelog (log.md)",
                "description": "Chronological newest-first changelog of the ODKN v0.4 / OKF v0.3 knowledge bundle.",
                "mimeType": "text/markdown",
            })

        section_specs: tuple[tuple[str, str, str], ...] = (
            ("concepts", "ODKN Concept", "OKF v0.3 / ODKN v0.4 SKOS concept definition for"),
            ("datasets", "ODKN Dataset", "ODKN v0.4 Dataset metadata, contracts, coverage, and lineage for"),
            ("services", "ODKN Service", "ODKN v0.4 API Endpoint specification and OpenAPI contract for"),
            ("classifications", "ODKN Classification", "ODKN v0.4 controlled vocabulary classification for"),
            ("crosswalks", "ODKN Crosswalk", "ODKN v0.4 XKOS crosswalk mapping for"),
            ("variables", "ODKN Variable", "ODKN v0.4 Contract-First DRY variable definition for"),
            ("rules", "ODKN Rule", "ODKN v0.4 normative data-quality or governance rule for"),
            ("computations", "ODKN Computation", "OKF v0.3 / ODKN v0.4 Attested Computation specification for"),
            ("metrics", "ODKN Metric", "OKF v0.3 / ODKN v0.4 Metric specification and lineage for"),
            ("skills", "ODKN Skill", "OKF v0.3 / ODKN v0.4 execution runbook for"),
        )
        for dirname, label, desc_prefix in section_specs:
            section_dir = self.bundle_root / dirname
            if not section_dir.is_dir():
                continue
            for md_file in sorted(section_dir.glob("*.md")):
                if md_file.name.lower() in {"index.md", "log.md", "readme.md"}:
                    continue
                resources.append({
                    "uri": f"{CANONICAL_RESOURCE_PREFIX}{dirname}/{md_file.name}",
                    "name": f"{label}: {md_file.stem}",
                    "description": f"{desc_prefix} {md_file.stem}.",
                    "mimeType": "text/markdown",
                })

        if (self.bundle_root / "attesters" / "index.md").is_file():
            resources.append({
                "uri": f"{CANONICAL_RESOURCE_PREFIX}attesters/index.md",
                "name": "ODKN Attesters Index",
                "description": "Index of deterministic SQL attesters for OKF v0.3 Attested Computations.",
                "mimeType": "text/markdown",
            })

        return resources

    def read_resource(self, uri: str) -> dict[str, Any]:
        if not isinstance(uri, str) or not uri.startswith(
            (CANONICAL_RESOURCE_PREFIX, LEGACY_RESOURCE_PREFIX)
        ):
            raise ValueError(f"Unsupported resource URI: {uri}")

        if uri.startswith(CANONICAL_RESOURCE_PREFIX):
            rel_str = uri[len(CANONICAL_RESOURCE_PREFIX) :].strip("/")
        else:
            rel_str = uri[len(LEGACY_RESOURCE_PREFIX) :].strip("/")

        parts = Path(rel_str).parts
        if not rel_str or ".." in parts:
            raise ValueError(f"Invalid resource path in URI: {uri}")

        allowed_top = {
            "index.md",
            "log.md",
            ".odkn",
            "services",
            "connectors",
            "datasets",
            "concepts",
            "classifications",
            "crosswalks",
            "variables",
            "rules",
            "skills",
            "computations",
            "metrics",
            "attesters",
        }
        top_part = parts[0]
        if top_part not in allowed_top:
            raise ValueError(f"Resource path '{rel_str}' is not exposed via MCP.")

        if top_part == ".odkn":
            allowed_odkn_subdirs = {"access", "policy", "drift", "origins", "attestations"}
            is_manifest = rel_str == ".odkn/manifest.json"
            is_sidecar_json = (
                len(parts) >= 3
                and parts[1] in allowed_odkn_subdirs
                and Path(rel_str).suffix == ".json"
            )
            if not (is_manifest or is_sidecar_json):
                raise ValueError(f"Resource path '{rel_str}' is not exposed via MCP.")

        # Support legacy connectors/<slug> -> services/<slug> resolution
        if top_part == "connectors" and not (self.bundle_root / rel_str).is_file():
            rel_str = "services/" + "/".join(parts[1:])

        target = (self.bundle_root / rel_str).resolve()
        if not target.is_relative_to(self.bundle_root) or not target.is_file():
            raise FileNotFoundError(f"Resource not found: {uri}")

        mime_map = {
            ".json": "application/json",
            ".txt": "text/plain",
            ".yaml": "application/yaml",
            ".yml": "application/yaml",
            ".py": "text/x-python",
            ".csv": "text/csv",
        }
        mime = mime_map.get(target.suffix.lower(), "text/markdown")
        return {
            "contents": [
                {
                    "uri": uri,
                    "mimeType": mime,
                    "text": target.read_text(encoding="utf-8"),
                }
            ]
        }

    def get_prompt(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        args = arguments or {}
        if name == "bolivia_literature_review":
            topic = str(args.get("topic") or "").strip()
            if not topic:
                raise ValueError("Prompt 'bolivia_literature_review' requires argument 'topic'.")
            year_from = args.get("year_from")
            oa_only = args.get("open_access_only", False)
            year_clause = f" since {year_from}" if year_from else ""
            oa_clause = " prioritizing open-access full text" if str(oa_only).lower() == "true" else ""
            prompt_text = (
                f"Conduct a systematic scientific literature review on '{topic}' in Bolivia{year_clause}{oa_clause}.\n"
                f"1. Call `bolivia_science_query` with preset='search_works' and query='{topic}' to inspect local curated works.\n"
                f"2. Call `biblio_federated_search` with query='{topic}' and country='BO' across openalex, arxiv, crossref, "
                f"semantic_scholar, europepmc, and scielo.\n"
                f"3. Synthesize key themes, leading Bolivian institutions, open-access availability, and BibTeX citations."
            )
            return {
                "description": PROMPT_DEFINITIONS[0]["description"],
                "messages": [{"role": "user", "content": {"type": "text", "text": prompt_text}}],
            }

        if name == "bolivia_institution_benchmark":
            institution = str(args.get("institution") or "").strip()
            metric = str(args.get("metric") or "works_count").strip()
            inst_note = f" focusing on '{institution}'" if institution else ""
            prompt_text = (
                f"Benchmark Bolivian research institutions{inst_note} sorted by '{metric}'.\n"
                f"1. Call `bolivia_science_query` with preset='institutions' and sort_by='{metric}'.\n"
                f"2. Call `bolivia_science_query` with preset='collaborations' to contextualize international co-authorship.\n"
                f"3. If an institution is specified, run `biblio_search_orcid` with country='BO' and query='{institution or 'Bolivia'}' "
                f"to identify affiliated researchers."
            )
            return {
                "description": PROMPT_DEFINITIONS[1]["description"],
                "messages": [{"role": "user", "content": {"type": "text", "text": prompt_text}}],
            }

        if name == "cross_database_synthesis":
            query = str(args.get("query") or "").strip()
            if not query:
                raise ValueError("Prompt 'cross_database_synthesis' requires argument 'query'.")
            sources = str(args.get("sources") or ",".join(WORK_SOURCES)).strip()
            prompt_text = (
                f"Perform a cross-database bibliographic synthesis for '{query}' across sources: {sources}.\n"
                f"1. Call `biblio_federated_search` with query='{query}' and sources='{sources}'.\n"
                f"2. Report raw vs. deduplicated counts, overlap across databases, citation leaders, and open-access URLs.\n"
                f"3. Optionally call `okf_export_bundle` to materialize the synthesized corpus as an ODKN v0.4 / OKF v0.3 bundle."
            )
            return {
                "description": PROMPT_DEFINITIONS[2]["description"],
                "messages": [{"role": "user", "content": {"type": "text", "text": prompt_text}}],
            }

        raise KeyError(f"Unknown prompt: {name}")

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        args = arguments or {}
        try:
            if name == "biblio_federated_search":
                query = str(args.get("query") or "").strip()
                if not query:
                    return _tool_result({"error": "Parameter 'query' is required."}, is_error=True)
                sources = _parse_sources_arg(args.get("sources"))
                resp = self.searcher.search(
                    query,
                    sources=sources,
                    limit=int(args.get("limit", 10)),
                    country=args.get("country"),
                    year_from=args.get("year_from"),
                    year_to=args.get("year_to"),
                    open_access=bool(args.get("open_access", False)),
                    offline=bool(args.get("offline", False)),
                )
                return _tool_result(resp.to_dict())

            if name in SOURCE_TOOLS:
                source_key, _ = SOURCE_TOOLS[name]
                query = str(args.get("query") or "").strip()
                if not query:
                    return _tool_result({"error": "Parameter 'query' is required."}, is_error=True)
                resp = self.searcher.search_source(
                    source_key,
                    query,
                    limit=int(args.get("limit", 10)),
                    country=args.get("country"),
                    year_from=args.get("year_from"),
                    year_to=args.get("year_to"),
                    open_access=bool(args.get("open_access", False)),
                    offline=bool(args.get("offline", False)),
                )
                return _tool_result(resp.to_dict())

            if name == "biblio_get_work":
                identifier = str(args.get("identifier") or "").strip()
                if not identifier:
                    return _tool_result({"error": "Parameter 'identifier' is required."}, is_error=True)
                work = self.searcher.get_work(
                    identifier,
                    source=args.get("source"),
                    offline=bool(args.get("offline", False)),
                )
                if work is None:
                    return _tool_result({"found": False, "identifier": identifier, "work": None})
                return _tool_result({"found": True, "work": work.to_dict()})

            if name == "bolivia_science_query":
                return self._run_bolivia_query(args)

            if name == "okf_export_bundle":
                query = str(args.get("query") or "").strip()
                if not query:
                    return _tool_result({"error": "Parameter 'query' is required."}, is_error=True)
                sources = _parse_sources_arg(args.get("sources"))
                resp = self.searcher.search(
                    query,
                    sources=sources,
                    limit=int(args.get("limit", 10)),
                    country=args.get("country"),
                    year_from=args.get("year_from"),
                    year_to=args.get("year_to"),
                    open_access=bool(args.get("open_access", False)),
                    offline=bool(args.get("offline", False)),
                )
                dest = _safe_export_dir(self.repo_root, args.get("output_dir"), query)
                title = str(args.get("bundle_title") or f"Biblio-OKF Export: {query}")
                manifest = export_to_okf_bundle(resp, dest, bundle_title=title, query=query)
                return _tool_result(manifest)

            return _tool_result({"error": f"Unknown tool '{name}'."}, is_error=True)
        except (
            ValueError,
            KeyError,
            TypeError,
            FileNotFoundError,
            RuntimeError,
            OSError,
            duckdb.Error,
            httpx.HTTPError,
        ) as exc:
            logger.warning("Tool '%s' error: %s", name, exc)
            return _tool_result({"error": str(exc)}, is_error=True)

    def _run_bolivia_query(self, args: dict[str, Any]) -> dict[str, Any]:
        sql = args.get("sql")
        preset = args.get("preset")
        limit = int(args.get("limit", 25))

        if sql is not None and str(sql).strip():
            result = self.analytics.execute_readonly_sql(str(sql), limit=limit)
            return _tool_result({"mode": "sql", **result})

        selected = (preset or "summary").strip().lower()
        if selected == "summary":
            return _tool_result({"mode": "preset", "preset": "summary", "data": self.analytics.get_summary()})
        if selected == "annual_trends":
            rows = self.analytics.get_annual_trends(
                year_from=args.get("year_from"),
                year_to=args.get("year_to"),
            )
            return _tool_result({"mode": "preset", "preset": "annual_trends", "rows": rows})
        if selected == "institutions":
            rows = self.analytics.get_institutions(
                limit=limit,
                sort_by=str(args.get("sort_by") or "works_count"),
            )
            return _tool_result({"mode": "preset", "preset": "institutions", "rows": rows})
        if selected == "collaborations":
            rows = self.analytics.get_collaborations(limit=limit)
            return _tool_result({"mode": "preset", "preset": "collaborations", "rows": rows})
        if selected == "topics":
            rows = self.analytics.get_topics(limit=limit)
            return _tool_result({"mode": "preset", "preset": "topics", "rows": rows})
        if selected == "search_works":
            rows = self.analytics.search_local_works(
                query=str(args.get("query") or ""),
                institution=str(args.get("institution") or ""),
                topic=str(args.get("topic") or ""),
                year_from=args.get("year_from"),
                year_to=args.get("year_to"),
                open_access_only=bool(args.get("open_access_only", False)),
                limit=limit,
            )
            return _tool_result({"mode": "preset", "preset": "search_works", "rows": rows, "count": len(rows)})
        if selected == "dept_disciplines":
            rows = self.analytics.get_dept_disciplines(
                codigo_ine_dep=str(args.get("codigo_ine_dep") or ""),
                limit=limit,
            )
            return _tool_result({"mode": "preset", "preset": "dept_disciplines", "rows": rows, "count": len(rows)})
        if selected == "inst_disciplines":
            rows = self.analytics.get_inst_disciplines(
                institution_id=str(args.get("institution_id") or ""),
                limit=limit,
            )
            return _tool_result({"mode": "preset", "preset": "inst_disciplines", "rows": rows, "count": len(rows)})
        if selected == "inst_collaborations":
            rows = self.analytics.get_inst_collaborations(
                institution_id=str(args.get("institution_id") or ""),
                country_code=str(args.get("country_code") or ""),
                limit=limit,
            )
            return _tool_result({"mode": "preset", "preset": "inst_collaborations", "rows": rows, "count": len(rows)})
        if selected == "source_coverage":
            rows = self.analytics.get_source_coverage()
            return _tool_result({"mode": "preset", "preset": "source_coverage", "rows": rows, "count": len(rows)})
        if selected == "institution_audit":
            rows = self.analytics.get_institution_audit()
            return _tool_result({"mode": "preset", "preset": "institution_audit", "rows": rows, "count": len(rows)})

        raise ValueError(
            f"Invalid preset '{preset}'. Allowed: summary, annual_trends, institutions, collaborations, topics, "
            "search_works, dept_disciplines, inst_disciplines, inst_collaborations, source_coverage, institution_audit."
        )

    def handle_message(self, msg: Any) -> dict[str, Any] | None:
        """Handle a single JSON-RPC 2.0 request or notification; return None for notifications."""
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or "method" not in msg:
            req_id = msg.get("id") if isinstance(msg, dict) else None
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32600, "message": "Invalid JSON-RPC 2.0 Request."},
            }

        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}
        is_notification = "id" not in msg or req_id is None

        if method == "notifications/initialized" or (isinstance(method, str) and method.startswith("notifications/")):
            return None

        def ok(result: Any) -> dict[str, Any] | None:
            if is_notification:
                return None
            return {"jsonrpc": "2.0", "id": req_id, "result": result}

        def err(code: int, message: str) -> dict[str, Any] | None:
            if is_notification:
                return None
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}

        if method == "initialize":
            return ok({
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "resources": {"subscribe": False, "listChanged": False},
                    "prompts": {"listChanged": False},
                },
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                "instructions": (
                    "Biblio-OKF MCP server (ODKN v0.4 / OKF v0.3) providing federated search across 7 bibliographic databases, "
                    "DuckDB Bolivia open science analytics, ODKN/OKF bundle export, and odkn://bolivia-science/ resources."
                ),
            })

        if method == "ping":
            return ok({})

        if method == "tools/list":
            return ok({"tools": TOOL_DEFINITIONS})

        if method == "tools/call":
            if not isinstance(params, dict) or not params.get("name"):
                return err(-32602, "tools/call requires params.name.")
            tool_res = self.call_tool(str(params["name"]), params.get("arguments") or {})
            return ok(tool_res)

        if method == "resources/list":
            return ok({"resources": self.list_resources()})

        if method == "resources/read":
            if not isinstance(params, dict) or not params.get("uri"):
                return err(-32602, "resources/read requires params.uri.")
            try:
                return ok(self.read_resource(str(params["uri"])))
            except (ValueError, FileNotFoundError) as exc:
                return err(-32602, str(exc))

        if method == "prompts/list":
            return ok({"prompts": PROMPT_DEFINITIONS})

        if method == "prompts/get":
            if not isinstance(params, dict) or not params.get("name"):
                return err(-32602, "prompts/get requires params.name.")
            try:
                return ok(self.get_prompt(str(params["name"]), params.get("arguments") or {}))
            except (KeyError, ValueError) as exc:
                return err(-32602, str(exc))

        return err(-32601, f"Method not found: {method}")


def _is_localhost_origin(origin: str | None) -> bool:
    if not origin:
        return True
    parsed = urlparse(origin.strip())
    if parsed.scheme not in {"http", "https"}:
        return False
    host = (parsed.hostname or "").lower()
    return host in {"localhost", "127.0.0.1", "::1"}


def _build_well_known_odkn(mcp: BiblioMCPServer) -> dict[str, Any]:
    """Load knowledge/.odkn/manifest.json (if present) and merge with ODKN v0.4 MCP discovery."""
    manifest_data: dict[str, Any] = {}
    manifest_path = mcp.bundle_root / ".odkn" / "manifest.json"
    if manifest_path.is_file():
        try:
            loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                manifest_data = loaded
        except (OSError, json.JSONDecodeError):
            manifest_data = {}

    payload: dict[str, Any] = {
        "schema_version": str(manifest_data.get("schema_version") or OKF_VERSION),
        "odkn_version": ODKN_VERSION,
        "okf_version": OKF_VERSION,
        "name": "bolivia-open-science",
        "title": "Observatorio de Ciencia Abierta — Bolivia (ODKN)",
        "bundle_subpath": "knowledge",
        "manifest": "/.well-known/odkn.json",
        "mcp_endpoint": "/mcp",
    }
    if manifest_data.get("generated_at"):
        payload["generated_at"] = manifest_data["generated_at"]
    payload["concepts"] = (
        manifest_data["concepts"]
        if isinstance(manifest_data.get("concepts"), list)
        else []
    )
    payload["mcp"] = {
        "protocolVersion": PROTOCOL_VERSION,
        "endpoint": "/mcp",
        "transport": "streamable-http",
        "tools": [t["name"] for t in TOOL_DEFINITIONS],
        "resources_count": len(mcp.list_resources()),
        "prompts": [p["name"] for p in PROMPT_DEFINITIONS],
    }
    return payload


def create_http_app(server: BiblioMCPServer | None = None) -> FastAPI:
    """Create FastAPI app implementing MCP Streamable HTTP (2025-03-26) and ODKN discovery."""
    mcp = server or BiblioMCPServer()
    sessions: dict[str, bool] = {}

    app = FastAPI(title="Biblio-OKF ODKN MCP Server", version=SERVER_VERSION)
    app.state.mcp_server = mcp
    app.state.sessions = sessions

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "server": SERVER_NAME,
            "version": SERVER_VERSION,
            "odkn_version": ODKN_VERSION,
            "okf_version": OKF_VERSION,
            "protocolVersion": PROTOCOL_VERSION,
            "tools_count": len(TOOL_DEFINITIONS),
            "sources": list(ALL_SOURCES),
        }

    @app.get("/.well-known/odkn.json")
    def well_known_odkn() -> dict[str, Any]:
        return _build_well_known_odkn(mcp)

    @app.get("/.well-known/okf.json")
    def well_known_okf() -> dict[str, Any]:
        return _build_well_known_odkn(mcp)

    @app.post("/mcp")
    async def mcp_post(request: Request) -> Response:
        origin = request.headers.get("origin")
        if not _is_localhost_origin(origin):
            raise HTTPException(status_code=403, detail="Origin not permitted (localhost only).")

        session_id = request.headers.get("mcp-session-id")
        try:
            body = await request.json()
        except (ValueError, UnicodeDecodeError):
            return JSONResponse(
                status_code=400,
                content={
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": "Parse error: invalid JSON."},
                },
            )

        is_init = isinstance(body, dict) and body.get("method") == "initialize"
        if session_id and not is_init and session_id not in sessions:
            raise HTTPException(status_code=404, detail="Unknown or terminated MCP session.")

        if is_init and not session_id:
            session_id = uuid.uuid4().hex
            sessions[session_id] = True
        elif session_id and is_init:
            sessions[session_id] = True

        headers: dict[str, str] = {}
        if session_id:
            headers["Mcp-Session-Id"] = session_id

        if isinstance(body, list):
            responses = [resp for item in body if (resp := mcp.handle_message(item)) is not None]
            if not responses:
                return Response(status_code=202, headers=headers)
            return JSONResponse(status_code=200, content=responses, headers=headers)

        resp = mcp.handle_message(body)
        if resp is None:
            return Response(status_code=202, headers=headers)
        return JSONResponse(status_code=200, content=resp, headers=headers)

    @app.delete("/mcp")
    async def mcp_delete(request: Request) -> JSONResponse:
        origin = request.headers.get("origin")
        if not _is_localhost_origin(origin):
            raise HTTPException(status_code=403, detail="Origin not permitted (localhost only).")
        session_id = request.headers.get("mcp-session-id")
        if not session_id or session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found.")
        del sessions[session_id]
        return JSONResponse(status_code=200, content={"terminated": True, "session_id": session_id})

    return app


def run_stdio(server: BiblioMCPServer | None = None) -> int:
    """Run newline-delimited JSON-RPC 2.0 loop over stdin/stdout."""
    mcp = server or BiblioMCPServer()
    logger.info("Starting %s in stdio mode (protocol %s)", SERVER_NAME, PROTOCOL_VERSION)
    try:
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError as exc:
                err_resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": f"Parse error: {exc}"},
                }
                sys.stdout.write(json.dumps(err_resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()
                continue

            if isinstance(msg, list):
                responses = [r for item in msg if (r := mcp.handle_message(item)) is not None]
                if responses:
                    sys.stdout.write(json.dumps(responses, ensure_ascii=False) + "\n")
                    sys.stdout.flush()
                continue

            resp = mcp.handle_message(msg)
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()
    finally:
        mcp.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Biblio-OKF MCP JSON-RPC 2.0 Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "http"],
        default="stdio",
        help="MCP transport mode (stdio or http).",
    )
    parser.add_argument("--host", default="127.0.0.1", help="HTTP bind host.")
    parser.add_argument("--port", type=int, default=8081, help="HTTP bind port.")
    args = parser.parse_args(argv)

    if args.transport == "http":
        logger.info("Starting %s HTTP server on http://%s:%d/mcp", SERVER_NAME, args.host, args.port)
        app = create_http_app()
        uvicorn.run(app, host=args.host, port=args.port, log_level="warning")
        return 0

    return run_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
