#!/usr/bin/env python3
"""Shared CLI runner for bibliographic connectors and federated search."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from biblio_okf.federated import ALL_SOURCES, WORK_SOURCES, FederatedSearcher
from biblio_okf.models import (
    Researcher,
    SearchResponse,
    _is_http_url,
    _sanitize_markdown_text,
    utc_now_iso,
)


class _OptionalBoolAction(argparse.Action):
    """Accept both bare `--flag` and `--flag true|false`."""

    def __init__(self, option_strings: list[str], dest: str, default: bool = False, **kwargs: Any) -> None:
        super().__init__(option_strings=option_strings, dest=dest, nargs="?", const=True, default=default, **kwargs)

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: Any,
        option_string: str | None = None,
    ) -> None:
        if values is None:
            setattr(namespace, self.dest, True)
        elif isinstance(values, bool):
            setattr(namespace, self.dest, values)
        else:
            val = str(values).strip().lower()
            if val in {"1", "true", "yes", "y", "si"}:
                setattr(namespace, self.dest, True)
            elif val in {"0", "false", "no", "n"}:
                setattr(namespace, self.dest, False)
            else:
                parser.error(f"Invalid boolean value for {option_string}: {values!r}")


def _format_researcher_okf(researcher: Researcher) -> str:
    """Render a Researcher profile as an OKF v0.3 + ODKN v0.4 Reference document."""
    import yaml

    clean_name = _sanitize_markdown_text(researcher.name or researcher.id).strip() or researcher.id
    orcid_url = (
        f"https://orcid.org/{researcher.orcid.strip()}"
        if researcher.orcid and not researcher.orcid.strip().startswith("http")
        else (researcher.orcid.strip() if _is_http_url(researcher.orcid) else None)
    )
    resource_uri = (
        (researcher.url.strip() if _is_http_url(researcher.url) else None)
        or orcid_url
    )

    affs = ", ".join(researcher.affiliations) if researcher.affiliations else "N/A"
    desc = f"ORCID researcher profile for {clean_name}"
    if researcher.affiliations:
        desc = f"{desc} ({affs})"

    relations: list[dict[str, str]] = [
        {"predicate": "skos:relatedMatch", "ref": "wd:Q1650915"},
    ]
    if orcid_url and _is_http_url(orcid_url):
        relations.append({"predicate": "skos:exactMatch", "ref": orcid_url})
    elif resource_uri and _is_http_url(resource_uri):
        relations.append({"predicate": "skos:exactMatch", "ref": resource_uri})

    sources: list[dict[str, str]] = []
    if resource_uri and _is_http_url(resource_uri):
        sources.append({
            "id": "orcid",
            "resource": resource_uri,
            "title": f"ORCID profile: {researcher.orcid or clean_name}",
        })

    biblio_meta: dict[str, Any] = {
        "id": researcher.id,
        "orcid": researcher.orcid,
        "source": researcher.source,
        "affiliations": list(researcher.affiliations),
        "countries": list(researcher.countries),
        "works_count": researcher.works_count,
        "cited_by_count": researcher.cited_by_count,
        "topics": list(researcher.topics),
    }
    cleaned_biblio = {k: v for k, v in biblio_meta.items() if v is not None and v != []}

    frontmatter: dict[str, Any] = {
        "type": "Reference",
        "title": clean_name,
        "description": _sanitize_markdown_text(desc).replace("\n", " ").strip(),
        "resource": resource_uri,
        "tags": ["researcher", "orcid", "TLP:CLEAR"],
        "status": "stable",
        "generated": {
            "by": "biblio-okf/0.1.0",
            "at": utc_now_iso(),
        },
        "sources": sources if sources else None,
        "x-odkn": {
            "labels": {
                "pref_label": clean_name,
            },
            "relations": relations,
        },
        "x-biblio": cleaned_biblio,
    }
    cleaned_fm = {k: v for k, v in frontmatter.items() if v is not None and v != []}
    yaml_text = yaml.safe_dump(cleaned_fm, allow_unicode=True, sort_keys=False).strip()

    orcid_display = researcher.orcid or "N/A"
    footnote = " [^orcid]" if sources else ""
    doc = (
        f"---\n{yaml_text}\n---\n\n"
        f"# {clean_name}\n\n"
        f"- **ORCID:** {orcid_display}{footnote}\n"
        f"- **Affiliations:** {_sanitize_markdown_text(affs)}\n"
        f"- **URL:** {resource_uri or 'N/A'}\n"
    )
    return _sanitize_markdown_text(doc)


def _render_output(response: SearchResponse, fmt: str) -> str:
    if fmt == "bibtex":
        if response.works:
            return "\n\n".join(w.to_bibtex() for w in response.works)
        return "% No works returned"
    if fmt in {"okf", "odkn"}:
        chunks = [w.to_okf_markdown() for w in response.works]
        chunks.extend(_format_researcher_okf(r) for r in response.researchers)
        return "\n\n".join(chunks)
    return json.dumps(response.to_dict(), ensure_ascii=False, indent=2)


def _append_provenance(tool_name: str, query: str, response: SearchResponse) -> None:
    prov_path = os.environ.get("OKF_PROVENANCE_OUT", "").strip()
    if not prov_path:
        return
    target = Path(prov_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    event = {
        "tool": tool_name,
        "query": query,
        "sources": response.sources_queried,
        "total_raw": response.total_raw,
        "total_deduped": response.total_deduped,
        "cached": response.cached,
        "timestamp": utc_now_iso(),
    }
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")


def build_parser(*, allow_sources: bool = True, tool_name: str = "biblio_cli") -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=tool_name, description="Bibliographic ODKN / OKF CLI")
    parser.add_argument("--query", "-q", required=True, help="Search query string")
    parser.add_argument("--limit", type=int, default=10, help="Max results (default: 10)")
    parser.add_argument("--country", default=None, help="ISO-2 country filter (e.g. BO)")
    parser.add_argument("--year-from", type=int, default=None, help="Start publication year")
    parser.add_argument("--year-to", type=int, default=None, help="End publication year")
    parser.add_argument("--open-access", action=_OptionalBoolAction, default=False, help="Open access only")
    parser.add_argument(
        "--format",
        choices=["json", "okf", "odkn", "bibtex"],
        default="json",
        help="Output format (json, odkn, okf, bibtex)",
    )
    parser.add_argument("--offline", action=_OptionalBoolAction, default=False, help="Use offline cache/seed")
    if allow_sources:
        parser.add_argument(
            "--sources",
            default=",".join(WORK_SOURCES),
            help=f"Comma-separated sources ({','.join(ALL_SOURCES)})",
        )
    return parser


def main(
    argv: list[str] | None = None,
    *,
    default_source: str | None = None,
    tool_name: str | None = None,
) -> int:
    effective_tool = tool_name or (f"run_{default_source}" if default_source else "run_federated")
    parser = build_parser(allow_sources=(default_source is None), tool_name=effective_tool)
    args = parser.parse_args(argv)

    if default_source is not None:
        sources = [default_source]
    else:
        sources = [s.strip() for s in str(args.sources).split(",") if s.strip()]

    searcher = FederatedSearcher(data_dir=REPO_ROOT / "data")
    try:
        response = searcher.search(
            args.query,
            sources=sources,
            limit=args.limit,
            country=args.country,
            year_from=args.year_from,
            year_to=args.year_to,
            open_access=bool(args.open_access),
            offline=bool(args.offline),
        )
    finally:
        searcher.close()

    _append_provenance(effective_tool, args.query, response)
    print(_render_output(response, args.format))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
