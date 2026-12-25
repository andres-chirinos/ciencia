"""arXiv Atom API connector using XXE-safe XML parsing."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any

from biblio_okf.connectors.base import (
    BibliographicConnector,
    normalize_arxiv_id,
    normalize_doi,
    parse_xml_safe,
)
from biblio_okf.models import Work

_ATOM_NS = "http://www.w3.org/2005/Atom"
_ARXIV_NS = "http://arxiv.org/schemas/atom"


def _collapse_ws(text: str | None) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def _parse_entry(entry: ET.Element) -> Work:
    id_text = _collapse_ws(entry.findtext(f"{{{_ATOM_NS}}}id"))
    raw_arxiv = id_text.rsplit("/", 1)[-1] if "/" in id_text else id_text
    norm_arxiv = normalize_arxiv_id(raw_arxiv) or raw_arxiv

    title = _collapse_ws(entry.findtext(f"{{{_ATOM_NS}}}title"))
    abstract = _collapse_ws(entry.findtext(f"{{{_ATOM_NS}}}summary")) or None
    published = _collapse_ws(entry.findtext(f"{{{_ATOM_NS}}}published"))
    pub_date = published[:10] if len(published) >= 10 else (published or None)
    year = int(pub_date[:4]) if pub_date and pub_date[:4].isdigit() else None

    authors: list[str] = []
    institutions: list[str] = []
    for author_el in entry.findall(f"{{{_ATOM_NS}}}author"):
        name = _collapse_ws(author_el.findtext(f"{{{_ATOM_NS}}}name"))
        if name:
            authors.append(name)
        for aff_el in author_el.findall(f"{{{_ARXIV_NS}}}affiliation"):
            aff_text = _collapse_ws(aff_el.text)
            if aff_text and aff_text not in institutions:
                institutions.append(aff_text)

    categories: list[str] = []
    for cat_el in entry.findall(f"{{{_ATOM_NS}}}category"):
        term = cat_el.attrib.get("term")
        if term and term not in categories:
            categories.append(term)

    pdf_url: str | None = None
    landing_url: str | None = id_text or None
    doi: str | None = normalize_doi(entry.findtext(f"{{{_ARXIV_NS}}}doi"))

    for link_el in entry.findall(f"{{{_ATOM_NS}}}link"):
        rel = link_el.attrib.get("rel", "")
        title_attr = link_el.attrib.get("title", "").lower()
        href = link_el.attrib.get("href", "").strip()
        if not href:
            continue
        if title_attr == "pdf" or link_el.attrib.get("type") == "application/pdf":
            pdf_url = href
        elif title_attr == "doi" and not doi:
            doi = normalize_doi(href)
        elif rel == "alternate" and not landing_url:
            landing_url = href

    if not pdf_url and norm_arxiv:
        pdf_url = f"https://arxiv.org/pdf/{norm_arxiv}.pdf"

    journal_ref = _collapse_ws(entry.findtext(f"{{{_ARXIV_NS}}}journal_ref")) or None

    raw_ids = {"arxiv": raw_arxiv}
    if doi:
        raw_ids["doi"] = doi

    return Work(
        id=f"arxiv:{norm_arxiv}",
        source="arxiv",
        sources=["arxiv"],
        doi=doi,
        arxiv_id=norm_arxiv,
        title=title,
        abstract=abstract,
        authors=authors,
        institutions=institutions,
        countries=[],
        year=year,
        publication_date=pub_date,
        venue=journal_ref or "arXiv",
        is_open_access=True,
        oa_url=pdf_url,
        url=landing_url,
        cited_by_count=0,
        topics=categories,
        language="en",
        work_type="preprint",
        raw_ids=raw_ids,
    )


class ArxivConnector(BibliographicConnector):
    """Connector for the arXiv Atom query API."""

    name = "arxiv"
    base_url = "https://export.arxiv.org/api/query"

    def __init__(self, *, timeout: float = 30.0, **kwargs: Any) -> None:
        super().__init__(timeout=timeout, **kwargs)

    def search(
        self,
        query: str,
        *,
        limit: int = 10,
        country: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        open_access: bool = False,
    ) -> list[Work]:
        cleaned_query = query.strip()
        is_bolivia = bool(country and country.strip().upper() in {"BO", "BOL", "BOLIVIA"})
        if is_bolivia:
            bolivia_clause = '(ti:"Bolivia" OR abs:"Bolivia") ANDNOT au:Bolivia'
            if cleaned_query and cleaned_query.lower() not in {"*", "bolivia"}:
                search_expr = f"(all:{cleaned_query}) AND {bolivia_clause}"
            else:
                search_expr = bolivia_clause
        else:
            search_expr = f"all:{cleaned_query}"
            if country:
                search_expr = f"({search_expr}) AND all:{country.strip()}"

        params: dict[str, Any] = {
            "search_query": search_expr,
            "start": 0,
            "max_results": max(1, min(limit, 100)),
        }
        response = self._request("GET", self.base_url, params=params)
        response.raise_for_status()
        root = parse_xml_safe(response.text)

        works: list[Work] = []
        for entry in root.findall(f"{{{_ATOM_NS}}}entry"):
            work = _parse_entry(entry)
            if not work.title:
                continue
            if is_bolivia:
                haystack = f"{work.title} {work.abstract or ''}".lower()
                author_has_bolivia = any("bolivia" in a.lower() for a in work.authors)
                if author_has_bolivia and "bolivia" not in haystack:
                    continue
            if year_from is not None and work.year is not None and work.year < year_from:
                continue
            if year_to is not None and work.year is not None and work.year > year_to:
                continue
            works.append(work)
            if len(works) >= limit:
                break
        return works

    def get_work(self, identifier: str) -> Work | None:
        clean_id = normalize_arxiv_id(identifier)
        if not clean_id:
            return None
        response = self._request("GET", self.base_url, params={"id_list": clean_id})
        if response.status_code == 404:
            return None
        response.raise_for_status()
        root = parse_xml_safe(response.text)
        entry = root.find(f"{{{_ATOM_NS}}}entry")
        if entry is None:
            return None
        work = _parse_entry(entry)
        return work if work.title else None
