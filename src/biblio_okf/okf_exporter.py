"""Export bibliographic SearchResponse or Work lists into valid OKF v0.3 + ODKN v0.4 bundles."""

from __future__ import annotations

import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import yaml

from biblio_okf.models import (
    SearchResponse,
    Work,
    _clean_doi_url,
    _is_http_url,
    _normalize_tag,
    _sanitize_markdown_text,
    utc_now_iso,
)

ACTOR_ID = "biblio-okf/0.1.0"
DEFAULT_BASE_URI = "https://andres-chirinos.github.io/ciencia/"

SOURCE_BASE_URLS: dict[str, str] = {
    "openalex": "https://openalex.org",
    "arxiv": "https://arxiv.org",
    "crossref": "https://www.crossref.org",
    "semantic_scholar": "https://www.semanticscholar.org",
    "europepmc": "https://europepmc.org",
    "scielo": "https://scielo.org",
    "orcid": "https://orcid.org",
    "local": "https://andres-chirinos.github.io/ciencia",
}


def _slugify(text: str, max_len: int = 56) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return (cleaned[:max_len].strip("-") or "work")


def _build_sources(work: Work) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    doi_url = _clean_doi_url(work.doi)
    work_url = (work.url.strip() if _is_http_url(work.url) else None) or doi_url

    for src in work.sources or [work.source]:
        src_key = _normalize_tag(src or "unknown") or "unknown"
        if src_key in seen_ids:
            continue
        seen_ids.add(src_key)
        resource_uri = work_url or SOURCE_BASE_URLS.get(src_key, "https://openalex.org")
        entries.append({
            "id": src_key,
            "resource": resource_uri,
            "title": f"Source: {src}",
        })

    if doi_url and "doi" not in seen_ids and doi_url != work_url:
        seen_ids.add("doi")
        entries.append({
            "id": "doi",
            "resource": doi_url,
            "title": f"DOI: {work.doi}",
        })

    if work.oa_url and _is_http_url(work.oa_url) and "open-access-copy" not in seen_ids:
        entries.append({
            "id": "open-access-copy",
            "resource": work.oa_url.strip(),
            "title": "Open Access Full Text",
        })
    return entries


def work_to_okf_document(work: Work, *, slug: str | None = None, generated_at: str | None = None) -> str:
    """Render a Work object as an OKF v0.3 + ODKN v0.4 Reference markdown document."""
    _ = slug  # Kept in signature for backwards compatibility.
    ts = generated_at or utc_now_iso()
    clean_title = _sanitize_markdown_text(work.title or work.id).strip() or work.id
    doi_url = _clean_doi_url(work.doi)
    resource_uri = (
        doi_url
        or (work.url.strip() if _is_http_url(work.url) else None)
        or (work.oa_url.strip() if _is_http_url(work.oa_url) else None)
    )

    desc = _sanitize_markdown_text(work.abstract or clean_title).replace("\n", " ").strip()
    if len(desc) > 280:
        desc = desc[:277].rstrip() + "..."

    source_entries = _build_sources(work)
    biblio_meta: dict[str, Any] = {
        "id": work.id,
        "license": "CC-BY-4.0" if work.is_open_access else "all-rights-reserved",
        "doi": work.doi,
        "arxiv_id": work.arxiv_id,
        "openalex_id": work.openalex_id,
        "pmid": work.pmid,
        "year": work.year,
        "publication_date": work.publication_date,
        "venue": work.venue,
        "authors": list(work.authors),
        "institutions": list(work.institutions),
        "countries": list(work.countries),
        "is_open_access": work.is_open_access,
        "oa_url": work.oa_url.strip() if _is_http_url(work.oa_url) else None,
        "cited_by_count": work.cited_by_count,
        "topics": list(work.topics),
        "language": work.language,
        "work_type": work.work_type,
    }
    cleaned_biblio = {k: v for k, v in biblio_meta.items() if v is not None and v != []}

    frontmatter: dict[str, Any] = {
        "type": "Reference",
        "title": clean_title,
        "description": desc,
        "resource": resource_uri,
        "tags": work._build_odkn_tags(),
        "status": "stable",
        "generated": {
            "by": ACTOR_ID,
            "at": ts,
        },
        "sources": source_entries if source_entries else None,
        "x-odkn": {
            "labels": {
                "pref_label": clean_title,
            },
            "relations": work._build_odkn_relations(),
        },
        "x-biblio": cleaned_biblio,
    }
    cleaned_fm = {k: v for k, v in frontmatter.items() if v is not None and v != []}
    yaml_text = yaml.safe_dump(cleaned_fm, allow_unicode=True, sort_keys=False).strip()

    authors_str = _sanitize_markdown_text(", ".join(work.authors)) if work.authors else "Unknown"
    institutions_str = (
        _sanitize_markdown_text(", ".join(work.institutions)) if work.institutions else "N/A"
    )
    venue_str = _sanitize_markdown_text(work.venue) if work.venue else "N/A"
    sources_str = ", ".join(work.sources or [work.source])
    footnotes = " ".join(f"[^{entry['id']}]" for entry in source_entries)
    if footnotes:
        sources_str = f"{sources_str} {footnotes}"
    abstract_text = (
        _sanitize_markdown_text(work.abstract).strip()
        if work.abstract
        else "No abstract available."
    )
    resource_line = f"- **Resource URI:** `{resource_uri}`\n" if resource_uri else ""

    doc = (
        f"---\n{yaml_text}\n---\n\n"
        f"# {clean_title}\n\n"
        f"- **Authors:** {authors_str}\n"
        f"- **Institutions:** {institutions_str}\n"
        f"- **Year:** {work.year or 'N/A'}\n"
        f"- **Venue:** {venue_str}\n"
        f"- **Open Access:** {'Yes' if work.is_open_access else 'No'}\n"
        f"- **Sources:** {sources_str}\n"
        f"{resource_line}\n"
        f"## Abstract\n\n{abstract_text}\n\n"
        f"## BibTeX\n\n```bibtex\n{work.to_bibtex()}\n```\n"
    )
    return _sanitize_markdown_text(doc)


work_to_odkn_document = work_to_okf_document


def export_to_okf_bundle(
    data: SearchResponse | Sequence[Work],
    output_dir: str | Path,
    *,
    bundle_title: str = "Biblio-OKF Exported Knowledge Bundle",
    query: str | None = None,
) -> dict[str, Any]:
    """Convert a SearchResponse or sequence of Work records into a valid OKF v0.3 + ODKN v0.4 bundle."""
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
    clean_bundle_title = _sanitize_markdown_text(bundle_title).strip() or "Exported Knowledge Bundle"
    clean_query = _sanitize_markdown_text(resolved_query).strip() or "custom-export"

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
            newline="\n",
        )
        written_files.append(str(work_file))
        exported_works.append({
            "slug": slug,
            "path": work_rel,
            "title": _sanitize_markdown_text(work.title or work.id).strip() or work.id,
            "source": ", ".join(work.sources or [work.source]),
            "year": str(work.year or ""),
        })

    # works/index.md MUST have NO frontmatter (OKF v0.3 E004)
    works_index_lines = [
        "# Exported Works\n",
    ]
    if exported_works:
        for item in exported_works:
            year_label = f" ({item['year']})" if item["year"] else ""
            works_index_lines.append(
                f"- [{item['title']}]({item['slug']}.md){year_label} — `{item['source']}`"
            )
    else:
        works_index_lines.append("_No works exported for this query._")
    works_index_lines.append("")
    works_index_file = works_dir / "index.md"
    works_index_file.write_text(
        "\n".join(works_index_lines),
        encoding="utf-8",
        newline="\n",
    )
    written_files.append(str(works_index_file))

    # Root index.md: OKF v0.3 + ODKN v0.4 bundle metadata (NO conformsTo, NO generated, NO concept-only keys)
    index_fm = yaml.safe_dump(
        {
            "okf_version": "0.3",
            "title": clean_bundle_title,
            "description": f"ODKN v0.4 / OKF v0.3 bibliographic export for query: {clean_query}",
            "license": "CC-BY-4.0",
            "x-odkn": {
                "base_uri": DEFAULT_BASE_URI,
                "tlp_ceiling": "TLP:CLEAR",
                "prefixes": {
                    "dct": "http://purl.org/dc/terms/",
                    "dcat": "http://www.w3.org/ns/dcat#",
                    "skos": "http://www.w3.org/2004/02/skos/core#",
                    "wd": "https://www.wikidata.org/wiki/",
                },
            },
        },
        allow_unicode=True,
        sort_keys=False,
    ).strip()

    index_lines = [
        f"---\n{index_fm}\n---\n",
        f"# {clean_bundle_title}\n",
        f"- **Query:** `{clean_query}`",
        f"- **Sources:** {', '.join(sources_queried) if sources_queried else 'N/A'}",
        f"- **Exported works:** {len(exported_works)}",
        "- **Directory:** [Works Index](works/index.md) | [Changelog](log.md)\n",
        "## Works\n",
    ]
    if exported_works:
        for item in exported_works:
            year_label = f" ({item['year']})" if item["year"] else ""
            index_lines.append(
                f"- [{item['title']}]({item['path']}){year_label} — `{item['source']}`"
            )
    else:
        index_lines.append("_No works exported for this query._")
    index_lines.append("")

    index_file = out_path / "index.md"
    index_file.write_text("\n".join(index_lines), encoding="utf-8", newline="\n")
    written_files.append(str(index_file))

    # log.md MUST have NO frontmatter (OKF v0.3 E006) and YYYY-MM-DD headings newest-first (E005)
    log_content = (
        f"# Bundle History\n\n"
        f"## {date_prefix}\n\n"
        f"- **Exported {len(exported_works)} works** by `{ACTOR_ID}` at `{now_iso}` "
        f"for query `{clean_query}` (sources: {', '.join(sources_queried) or 'none'}).\n"
    )
    log_file = out_path / "log.md"
    log_file.write_text(log_content, encoding="utf-8", newline="\n")
    written_files.append(str(log_file))

    # .gitattributes enforcing LF endings for raw-byte signature stability
    gitattributes_file = out_path / ".gitattributes"
    gitattributes_file.write_text("* text=auto eol=lf\n", encoding="utf-8", newline="\n")
    written_files.append(str(gitattributes_file))

    return {
        "bundle_dir": str(out_path),
        "okf_version": "0.3",
        "odkn_version": "0.4",
        "query": clean_query,
        "sources_queried": sources_queried,
        "works_exported": len(exported_works),
        "index_path": str(index_file),
        "works_index_path": str(works_index_file),
        "log_path": str(log_file),
        "gitattributes_path": str(gitattributes_file),
        "works": exported_works,
        "files": written_files,
        "generated_at": now_iso,
    }


export_okf_bundle = export_to_okf_bundle
export_to_odkn_bundle = export_to_okf_bundle
