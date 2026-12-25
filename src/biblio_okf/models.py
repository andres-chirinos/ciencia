"""Data models for normalized bibliographic works, researchers, and search responses."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlparse


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format with trailing Z."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _escape_bibtex(value: str) -> str:
    """Escape characters that break BibTeX field braces."""
    return (
        value.replace("\\", "\\\\")
        .replace("{", "\\{")
        .replace("}", "\\}")
        .replace("\n", " ")
        .strip()
    )


def _slugify(text: str, max_len: int = 48) -> str:
    """Build a lowercase ASCII-safe slug for BibTeX keys or OKF/ODKN filenames."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return (cleaned[:max_len].strip("-") or "work")


def _is_http_url(value: str | None) -> bool:
    """Return True if value is a well-formed http/https URL without whitespace."""
    if not value or not isinstance(value, str):
        return False
    cleaned = value.strip()
    if any(ch.isspace() for ch in cleaned):
        return False
    parsed = urlparse(cleaned)
    return parsed.scheme.lower() in {"http", "https"} and bool(parsed.netloc)


def _sanitize_markdown_text(value: str) -> str:
    """Normalize line endings to LF and strip HTML comments (ODKN-W006)."""
    cleaned = value.replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"<!--.*?-->", "", cleaned, flags=re.DOTALL)


def _normalize_tag(raw: str) -> str:
    """Normalize a free-form tag string to a lowercase slug."""
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", raw.strip().lower()).strip("-")


def _clean_doi_url(doi: str | None) -> str | None:
    """Build a valid https://doi.org/... URL from a DOI string."""
    if not doi:
        return None
    cleaned = doi.strip()
    for prefix in (
        "https://doi.org/",
        "http://doi.org/",
        "https://dx.doi.org/",
        "http://dx.doi.org/",
        "doi:",
        "DOI:",
    ):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix) :].strip()
            break
    if not cleaned or any(ch.isspace() for ch in cleaned):
        return None
    url = f"https://doi.org/{cleaned}"
    return url if _is_http_url(url) else None


def _clean_openalex_url(openalex_id: str | None) -> str | None:
    """Build a valid https://openalex.org/W... URL if possible."""
    if not openalex_id:
        return None
    cleaned = openalex_id.strip()
    if _is_http_url(cleaned):
        return cleaned
    if cleaned.upper().startswith("W") and cleaned[1:].isdigit():
        return f"https://openalex.org/{cleaned.upper()}"
    return None


def _clean_arxiv_url(arxiv_id: str | None) -> str | None:
    """Build a valid https://arxiv.org/abs/... URL if possible."""
    if not arxiv_id:
        return None
    cleaned = arxiv_id.strip()
    if _is_http_url(cleaned):
        return cleaned
    if cleaned.lower().startswith("arxiv:"):
        cleaned = cleaned[6:].strip()
    if not cleaned or any(ch.isspace() for ch in cleaned):
        return None
    url = f"https://arxiv.org/abs/{cleaned}"
    return url if _is_http_url(url) else None


def _clean_pmid_url(pmid: str | None) -> str | None:
    """Build a valid PubMed URL from a numeric PMID."""
    if not pmid:
        return None
    cleaned = pmid.strip()
    if cleaned.isdigit():
        return f"https://pubmed.ncbi.nlm.nih.gov/{cleaned}/"
    return None


@dataclass
class Work:
    """Normalized scholarly work across bibliographic databases."""

    id: str
    source: str
    sources: list[str] = field(default_factory=list)
    doi: str | None = None
    arxiv_id: str | None = None
    openalex_id: str | None = None
    pmid: str | None = None
    title: str = ""
    abstract: str | None = None
    authors: list[str] = field(default_factory=list)
    institutions: list[str] = field(default_factory=list)
    countries: list[str] = field(default_factory=list)
    year: int | None = None
    publication_date: str | None = None
    venue: str | None = None
    is_open_access: bool = False
    oa_url: str | None = None
    url: str | None = None
    cited_by_count: int = 0
    topics: list[str] = field(default_factory=list)
    language: str | None = None
    work_type: str | None = None
    raw_ids: dict[str, str] = field(default_factory=dict)
    oa_status: str = ""
    primary_institution_id: str = ""
    primary_ror_id: str = ""
    codigo_ine_dep: str = ""
    field_id: str = ""
    field_name: str = ""
    is_scielo_bolivia: bool = False
    pmcid: str = ""
    funder_names: list[str] = field(default_factory=list)
    license: str = ""
    orcid_count: int = 0
    influential_citations: int = 0
    publisher: str = ""
    reference_count: int = 0

    def __post_init__(self) -> None:
        if not self.sources and self.source:
            self.sources = [self.source]

    def to_dict(self) -> dict[str, Any]:
        """Serialize work to a JSON-compatible dictionary."""
        return asdict(self)

    def to_bibtex(self) -> str:
        """Render the work as a BibTeX entry."""
        first_author = _slugify(self.authors[0].split()[-1], 20) if self.authors else "anon"
        year_part = str(self.year) if self.year else "nd"
        title_word = _slugify(self.title.split()[0], 16) if self.title.split() else "work"
        cite_key = f"{first_author}{year_part}{title_word}"

        entry_type = "article"
        if (self.work_type and self.work_type.lower() in {"preprint", "posted-content"}) or (
            self.arxiv_id and not self.venue
        ):
            entry_type = "misc"

        lines = [f"@{entry_type}{{{cite_key},"]
        if self.title:
            lines.append(f"  title = {{{_escape_bibtex(self.title)}}},")
        if self.authors:
            authors_str = " and ".join(_escape_bibtex(a) for a in self.authors)
            lines.append(f"  author = {{{authors_str}}},")
        if self.year:
            lines.append(f"  year = {{{self.year}}},")
        if self.venue:
            field_name = "journal" if entry_type == "article" else "howpublished"
            lines.append(f"  {field_name} = {{{_escape_bibtex(self.venue)}}},")
        if self.doi:
            lines.append(f"  doi = {{{_escape_bibtex(self.doi)}}},")
        if self.arxiv_id:
            lines.append(f"  eprint = {{{_escape_bibtex(self.arxiv_id)}}},")
            lines.append("  archivePrefix = {arXiv},")
        target_url = self.oa_url or self.url
        if target_url:
            lines.append(f"  url = {{{_escape_bibtex(target_url)}}},")
        lines.append("}")
        return "\n".join(lines)

    def _build_odkn_tags(self) -> list[str]:
        """Build deduplicated OKF v0.3 / ODKN v0.4 tag list including TLP:CLEAR."""
        tags: list[str] = ["scholarly-article", "TLP:CLEAR"]
        if self.is_open_access:
            tags.append("open-access")
        for raw in list(self.sources or [self.source]) + list(self.topics[:5]):
            norm = _normalize_tag(raw)
            if norm and norm not in tags:
                tags.append(norm)
        return tags

    def _build_odkn_relations(self) -> list[dict[str, str]]:
        """Build ODKN v0.4 x-odkn.relations entries (Wikidata, DOI, OpenAlex, arXiv, PMID)."""
        relations: list[dict[str, str]] = [
            {"predicate": "skos:relatedMatch", "ref": "wd:Q591041"},
        ]
        if self.is_open_access:
            relations.append({"predicate": "skos:relatedMatch", "ref": "wd:Q232932"})

        seen_refs = {r["ref"] for r in relations}
        doi_url = _clean_doi_url(self.doi)
        if doi_url and doi_url not in seen_refs:
            relations.append({"predicate": "skos:exactMatch", "ref": doi_url})
            seen_refs.add(doi_url)

        for uri in (
            _clean_openalex_url(self.openalex_id),
            _clean_arxiv_url(self.arxiv_id),
            _clean_pmid_url(self.pmid),
        ):
            if uri and uri not in seen_refs:
                relations.append({"predicate": "skos:closeMatch", "ref": uri})
                seen_refs.add(uri)

        return relations

    def _build_odkn_sources(self) -> list[dict[str, str]]:
        """Build OKF v0.3 sources[] mappings when valid URLs or DOIs are present."""
        entries: list[dict[str, str]] = []
        seen_ids: set[str] = set()
        seen_urls: set[str] = set()

        def _add(source_id: str, uri: str | None, title: str) -> None:
            if not _is_http_url(uri):
                return
            assert uri is not None
            clean_uri = uri.strip()
            if clean_uri in seen_urls or source_id in seen_ids:
                return
            seen_ids.add(source_id)
            seen_urls.add(clean_uri)
            entries.append({"id": source_id, "resource": clean_uri, "title": title})

        doi_url = _clean_doi_url(self.doi)
        if doi_url:
            _add("doi", doi_url, f"DOI: {self.doi}")

        primary_src = _normalize_tag(self.source or "source") or "source"
        if _is_http_url(self.url):
            _add(primary_src, self.url, f"Source record: {self.source or primary_src}")

        if _is_http_url(self.oa_url):
            _add("open-access-copy", self.oa_url, "Open Access Full Text")

        return entries

    def to_okf_markdown(self) -> str:
        """Render the work as an OKF v0.3 + ODKN v0.4 Reference markdown document."""
        import yaml

        clean_title = _sanitize_markdown_text(self.title or self.id).strip() or self.id
        raw_desc = _sanitize_markdown_text(self.abstract or clean_title).replace("\n", " ").strip()
        if len(raw_desc) > 280:
            raw_desc = raw_desc[:277].rstrip() + "..."

        doi_url = _clean_doi_url(self.doi)
        resource_uri = (
            doi_url
            or (self.url.strip() if _is_http_url(self.url) else None)
            or (self.oa_url.strip() if _is_http_url(self.oa_url) else None)
        )
        source_entries = self._build_odkn_sources()

        biblio_meta: dict[str, Any] = {
            "id": self.id,
            "source": self.source,
            "sources": list(self.sources),
            "doi": self.doi,
            "arxiv_id": self.arxiv_id,
            "openalex_id": self.openalex_id,
            "pmid": self.pmid,
            "pmcid": self.pmcid or None,
            "year": self.year,
            "publication_date": self.publication_date,
            "venue": self.venue,
            "publisher": self.publisher or None,
            "authors": list(self.authors),
            "institutions": list(self.institutions),
            "primary_institution_id": self.primary_institution_id or None,
            "primary_ror_id": self.primary_ror_id or None,
            "codigo_ine_dep": self.codigo_ine_dep or None,
            "countries": list(self.countries),
            "field_id": self.field_id or None,
            "field_name": self.field_name or None,
            "is_open_access": self.is_open_access,
            "oa_status": self.oa_status or None,
            "oa_url": self.oa_url if _is_http_url(self.oa_url) else None,
            "license": self.license or None,
            "is_scielo_bolivia": True if self.is_scielo_bolivia else None,
            "funder_names": list(self.funder_names),
            "orcid_count": self.orcid_count if self.orcid_count > 0 else None,
            "cited_by_count": self.cited_by_count,
            "influential_citations": self.influential_citations if self.influential_citations > 0 else None,
            "reference_count": self.reference_count if self.reference_count > 0 else None,
            "topics": list(self.topics),
            "language": self.language,
            "work_type": self.work_type,
        }
        cleaned_biblio = {k: v for k, v in biblio_meta.items() if v is not None and v != []}

        frontmatter: dict[str, Any] = {
            "type": "Reference",
            "title": clean_title,
            "description": raw_desc,
            "resource": resource_uri,
            "tags": self._build_odkn_tags(),
            "status": "stable",
            "generated": {
                "by": "biblio-okf/0.1.0",
                "at": utc_now_iso(),
            },
            "sources": source_entries if source_entries else None,
            "x-odkn": {
                "labels": {
                    "pref_label": clean_title,
                },
                "relations": self._build_odkn_relations(),
            },
            "x-biblio": cleaned_biblio,
        }
        cleaned_fm = {k: v for k, v in frontmatter.items() if v is not None and v != []}
        yaml_text = yaml.safe_dump(cleaned_fm, allow_unicode=True, sort_keys=False).strip()

        authors_line = _sanitize_markdown_text(", ".join(self.authors)) if self.authors else "Unknown"
        abstract_text = (
            _sanitize_markdown_text(self.abstract).strip()
            if self.abstract
            else "No abstract available."
        )
        footnotes = " ".join(f"[^{entry['id']}]" for entry in source_entries)
        sources_line = ", ".join(self.sources or [self.source])
        if footnotes:
            sources_line = f"{sources_line} {footnotes}"

        doc = (
            f"---\n{yaml_text}\n---\n\n"
            f"# {clean_title}\n\n"
            f"**Authors:** {authors_line}\n\n"
            f"**Sources:** {sources_line}\n\n"
            f"## Abstract\n\n{abstract_text}\n\n"
            f"## BibTeX\n\n```bibtex\n{self.to_bibtex()}\n```\n"
        )
        return _sanitize_markdown_text(doc)

    to_odkn_markdown = to_okf_markdown


@dataclass
class Researcher:
    """Normalized researcher profile (primarily from ORCID)."""

    id: str
    source: str = "orcid"
    orcid: str | None = None
    name: str = ""
    affiliations: list[str] = field(default_factory=list)
    countries: list[str] = field(default_factory=list)
    works_count: int = 0
    cited_by_count: int = 0
    topics: list[str] = field(default_factory=list)
    url: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize researcher to a JSON-compatible dictionary."""
        return asdict(self)


@dataclass
class SearchResponse:
    """Aggregated federated or single-source search response."""

    query: str
    sources_queried: list[str] = field(default_factory=list)
    total_raw: int = 0
    total_deduped: int = 0
    works: list[Work] = field(default_factory=list)
    researchers: list[Researcher] = field(default_factory=list)
    errors: dict[str, str] = field(default_factory=dict)
    cached: bool = False
    generated_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        """Serialize search response and nested records to dictionaries."""
        return {
            "query": self.query,
            "sources_queried": list(self.sources_queried),
            "total_raw": self.total_raw,
            "total_deduped": self.total_deduped,
            "works": [w.to_dict() for w in self.works],
            "researchers": [r.to_dict() for r in self.researchers],
            "errors": dict(self.errors),
            "cached": self.cached,
            "generated_at": self.generated_at,
        }
