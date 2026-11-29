"""Export bibliographic SearchResponse or Work lists into valid OKF v0.4.1 bundles."""

from __future__ import annotations

import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

from biblio_okf.models import SearchResponse, Work, utc_now_iso

ACTOR_ID = "agent:biblio-okf/0.1"

SOURCE_BASE_URLS: dict[str, str] = {
    "openalex": "https://openalex.org",
    "arxiv": "https://arxiv.org",
    "crossref": "https://www.crossref.org",
    "semantic_scholar": "https://www.semanticscholar.org",
    "europepmc": "https://europepmc.org",
    "scielo": "https://scielo.org",
    "orcid": "https://orcid.org",
    "local": "https://datosbolivia.github.io",
}


def _slugify(text: str, max_len: int = 56) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return (cleaned[:max_len].strip("-") or "work")


def _is_http_url(value: str | None) -> bool:
    if not value:
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme.lower() in {"http", "https"} and bool(parsed.netloc)


def _normalize_tag(raw: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", raw.strip().lower()).strip("-")
    return cleaned


def _build_sources(work: Work) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    seen: set[str] = set()
    work_url = work.url or (f"https://doi.org/{work.doi}" if work.doi else None)

    for src in work.sources or [work.source]:
        src_key = (src or "unknown").strip().lower()
        if not src_key or src_key in seen:
            continue
        seen.add(src_key)
        resource_uri = work_url if _is_http_url(work_url) else SOURCE_BASE_URLS.get(src_key, "https://openalex.org")
        entries.append({
            "id": src_key,
            "resource": resource_uri,
            "title": f"Source: {src_key}",
        })

    if work.oa_url and _is_http_url(work.oa_url):
        entries.append({
            "id": "open-access-copy",
            "resource": work.oa_url,
            "title": "Open Access Full Text",
        })
    return entries


def work_to_okf_document(work: Work, *, slug: str | None = None, generated_at: str | None = None) -> str:
    """Render a Work object as an OKF v0.4.1 ScholarlyArticle concept markdown document."""
    ts = generated_at or utc_now_iso()
    doc_slug = slug or _slugify(work.title or work.id)
    work_url = work.url or (f"https://doi.org/{work.doi}" if work.doi else None)
    resource_uri = work_url if _is_http_url(work_url) else f"okf://bolivia-science/works/{doc_slug}"

    skos_uris = ["https://www.wikidata.org/wiki/Q591041"]
    if work.is_open_access:
        skos_uris.append("https://www.wikidata.org/wiki/Q232932")

    raw_tags = list(work.sources or [work.source]) + list(work.topics[:5])
    if work.is_open_access:
        raw_tags.append("open-access")
    tags: list[str] = []
    for t in raw_tags:
        nt = _normalize_tag(t)
        if nt and nt not in tags:
            tags.append(nt)

    desc = (work.abstract or work.title or work.id).strip().replace("\n", " ")
    if len(desc) > 280:
        desc = desc[:277].rstrip() + "..."

    frontmatter: dict[str, Any] = {
        "type": "schema:ScholarlyArticle",
        "id": work.id,
        "title": work.title or work.id,
        "description": desc,
        "resource": resource_uri,
        "license": "CC-BY-4.0" if work.is_open_access else "all-rights-reserved",
        "tags": tags or ["scholarly-article"],
        "status": "stable",
        "skos": skos_uris,
        "sources": _build_sources(work),
        "generated": {
            "by": ACTOR_ID,
            "at": ts,
        },
        "doi": work.doi,
        "arxiv_id": work.arxiv_id,
        "openalex_id": work.openalex_id,
        "pmid": work.pmid,
        "year": work.year,
        "publication_date": work.publication_date,
        "venue": work.venue,
        "authors": work.authors,
        "institutions": work.institutions,
        "countries": work.countries,
        "is_open_access": work.is_open_access,
        "oa_url": work.oa_url,
        "cited_by_count": work.cited_by_count,
        "topics": work.topics,
        "language": work.language,
        "work_type": work.work_type,
    }
    cleaned_fm = {k: v for k, v in frontmatter.items() if v is not None and v != []}
    yaml_text = yaml.safe_dump(cleaned_fm, allow_unicode=True, sort_keys=False).strip()

    authors_str = ", ".join(work.authors) if work.authors else "Unknown"
    institutions_str = ", ".join(work.institutions) if work.institutions else "N/A"
    sources_str = ", ".join(work.sources or [work.source])
    abstract_text = work.abstract or "No abstract available."

    return (
        f"---\n{yaml_text}\n---\n\n"
        f"# {work.title or work.id}\n\n"
        f"- **Authors:** {authors_str}\n"
        f"- **Institutions:** {institutions_str}\n"
        f"- **Year:** {work.year or 'N/A'}\n"
        f"- **Venue:** {work.venue or 'N/A'}\n"
        f"- **Open Access:** {'Yes' if work.is_open_access else 'No'}\n"
        f"- **Sources:** {sources_str}\n"
        f"- **Resource URI:** `{resource_uri}`\n\n"
        f"## Abstract\n\n{abstract_text}\n\n"
        f"## BibTeX\n\n```bibtex\n{work.to_bibtex()}\n```\n"
    )


def export_to_okf_bundle(
    data: SearchResponse | Sequence[Work],
    output_dir: str | Path,
    *,
    bundle_title: str = "Biblio-OKF Exported Knowledge Bundle",
    query: str | None = None,
) -> dict[str, Any]:
    """Convert a SearchResponse or sequence of Work records into a valid OKF v0.4.1 bundle."""
    if isinstance(data, SearchResponse):
        works = list(data.works)
        resolved_query = query or data.query
        sources_queried = list(data.sources_queried)
    else:
        works = list(data)
        resolved_query = query or "custom-export"
        sources_queried = sorted({w.source for w in works if w.source})

    out_path = Path(output_dir).resolve()
    works_dir = out_path / "works"
    works_dir.mkdir(parents=True, exist_ok=True)

    now_iso = utc_now_iso()
    date_prefix = now_iso[:10]

    used_slugs: set[str] = set()
    exported_works: list[dict[str, str]] = []
    written_files: list[str] = []

    for idx, work in enumerate(works, start=1):
        base_slug = _slugify(work.title or work.id or f"work-{idx}")
        slug = base_slug
        suffix = 2
        while slug in used_slugs:
            slug = f"{base_slug}-{suffix}"
            suffix += 1
        used_slugs.add(slug)

        work_rel = f"works/{slug}.md"
        work_file = out_path / work_rel
        work_file.write_text(
            work_to_okf_document(work, slug=slug, generated_at=now_iso),
            encoding="utf-8",
        )
        written_files.append(str(work_file))
        exported_works.append({
            "slug": slug,
            "path": work_rel,
            "title": work.title or work.id,
            "source": ", ".join(work.sources or [work.source]),
            "year": str(work.year or ""),
        })

    # Root index.md (no single-concept shorthand type so ValidateBundle treats it as catalog index)
    index_fm = yaml.safe_dump(
        {
            "okf_version": "0.4",
            "title": bundle_title,
            "description": f"OKF v0.4.1 bibliographic export for query: {resolved_query}",
            "conformsTo": "https://openknowledge.org/okf/v0.4",
            "generated": {"by": ACTOR_ID, "at": now_iso},
        },
        allow_unicode=True,
        sort_keys=False,
    ).strip()

    index_lines = [
        f"---\n{index_fm}\n---\n",
        f"# {bundle_title}\n",
        f"- **Query:** `{resolved_query}`",
        f"- **Sources:** {', '.join(sources_queried) if sources_queried else 'N/A'}",
        f"- **Exported works:** {len(exported_works)}\n",
        "## Works\n",
    ]
    if exported_works:
        for item in exported_works:
            year_label = f" ({item['year']})" if item["year"] else ""
            index_lines.append(
                f"* [{item['title']}]({item['path']}){year_label} — `{item['source']}`"
            )
    else:
        index_lines.append("_No works exported for this query._")
    index_lines.append("")

    index_file = out_path / "index.md"
    index_file.write_text("\n".join(index_lines), encoding="utf-8")
    written_files.append(str(index_file))

    log_content = (
        f"---\ntype: Log\ntitle: {bundle_title} — Provenance Log\n---\n\n"
        f"# Bundle History\n\n"
        f"## {date_prefix}\n\n"
        f"- **Exported {len(exported_works)} works** by `{ACTOR_ID}` at `{now_iso}` "
        f"for query `{resolved_query}` (sources: {', '.join(sources_queried) or 'none'}).\n"
    )
    log_file = out_path / "log.md"
    log_file.write_text(log_content, encoding="utf-8")
    written_files.append(str(log_file))

    return {
        "bundle_dir": str(out_path),
        "query": resolved_query,
        "sources_queried": sources_queried,
        "works_exported": len(exported_works),
        "index_path": str(index_file),
        "log_path": str(log_file),
        "works": exported_works,
        "files": written_files,
        "generated_at": now_iso,
    }
