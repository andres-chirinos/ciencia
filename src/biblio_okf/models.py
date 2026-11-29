"""Data models for normalized bibliographic works, researchers, and search responses."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any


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
    """Build a lowercase ASCII-safe slug for BibTeX keys or OKF filenames."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return (cleaned[:max_len].strip("-") or "work")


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

    def to_okf_markdown(self) -> str:
        """Render the work as an OKF v0.4.1 ScholarlyArticle markdown document."""
        import yaml

        frontmatter: dict[str, Any] = {
            "type": "schema:ScholarlyArticle",
            "title": self.title or self.id,
            "id": self.id,
            "source": self.source,
            "sources": self.sources,
            "skos": "https://www.wikidata.org/wiki/Q591041",
            "status": "stable",
            "generated": {
                "by": "agent:biblio-okf/0.1",
                "at": utc_now_iso(),
            },
            "doi": self.doi,
            "arxiv_id": self.arxiv_id,
            "openalex_id": self.openalex_id,
            "pmid": self.pmid,
            "year": self.year,
            "publication_date": self.publication_date,
            "venue": self.venue,
            "authors": self.authors,
            "institutions": self.institutions,
            "countries": self.countries,
            "is_open_access": self.is_open_access,
            "oa_url": self.oa_url,
            "url": self.url or (f"https://doi.org/{self.doi}" if self.doi else None),
            "cited_by_count": self.cited_by_count,
            "topics": self.topics,
            "language": self.language,
            "work_type": self.work_type,
        }
        cleaned_fm = {k: v for k, v in frontmatter.items() if v is not None and v != []}
        yaml_text = yaml.safe_dump(cleaned_fm, allow_unicode=True, sort_keys=False).strip()

        authors_line = ", ".join(self.authors) if self.authors else "Unknown"
        abstract_text = self.abstract or "No abstract available."
        return (
            f"---\n{yaml_text}\n---\n\n"
            f"# {self.title or self.id}\n\n"
            f"**Authors:** {authors_line}\n\n"
            f"**Sources:** {', '.join(self.sources)}\n\n"
            f"## Abstract\n\n{abstract_text}\n\n"
            f"## BibTeX\n\n```bibtex\n{self.to_bibtex()}\n```\n"
        )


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
