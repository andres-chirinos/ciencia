"""OpenAlex bibliographic API connector."""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import quote

from biblio_okf.connectors.base import (
    BibliographicConnector,
    normalize_doi,
    strip_html_tags,
)
from biblio_okf.models import Work


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str | None:
    """Reconstruct plain-text abstract from an OpenAlex inverted index."""
    if not inverted_index or not isinstance(inverted_index, dict):
        return None
    positions: dict[int, str] = {}
    for token, idxs in inverted_index.items():
        if not isinstance(idxs, list):
            continue
        for pos in idxs:
            if isinstance(pos, int) and pos >= 0:
                positions[pos] = token
    if not positions:
        return None
    max_pos = max(positions)
    words = [positions[i] for i in range(max_pos + 1) if i in positions]
    text = " ".join(words).strip()
    return text or None


def _short_openalex_id(raw_id: str | None) -> str | None:
    if not raw_id:
        return None
    cleaned = raw_id.strip().rstrip("/")
    if "/" in cleaned:
        cleaned = cleaned.rsplit("/", 1)[-1]
    return cleaned or None


def _canonical_openalex_url(oa_id: str | None) -> str | None:
    short = _short_openalex_id(oa_id)
    if not short:
        return None
    return f"https://openalex.org/{short}"


def _dedupe_preserve(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        val = item.strip()
        if val and val not in seen:
            seen.add(val)
            out.append(val)
    return out


def parse_openalex_work(item: dict[str, Any], *, source_override: str = "openalex") -> Work:
    """Convert a raw OpenAlex work JSON object into a normalized Work."""
    oa_id = _short_openalex_id(item.get("id"))
    ids_dict = item.get("ids") or {}
    doi = normalize_doi(item.get("doi") or ids_dict.get("doi"))
    pmid_raw = ids_dict.get("pmid")
    pmid = pmid_raw.rstrip("/").rsplit("/", 1)[-1] if isinstance(pmid_raw, str) and pmid_raw else None

    authors: list[str] = []
    institutions: list[str] = []
    countries: list[str] = []
    for authorship in item.get("authorships") or []:
        if not isinstance(authorship, dict):
            continue
        author_obj = authorship.get("author") or {}
        author_name = author_obj.get("display_name") or authorship.get("raw_author_name")
        if author_name:
            authors.append(author_name)
        for inst in authorship.get("institutions") or []:
            if not isinstance(inst, dict):
                continue
            inst_name = inst.get("display_name")
            if inst_name:
                institutions.append(inst_name)
            cc = inst.get("country_code")
            if cc:
                countries.append(str(cc).upper())
        for cc in authorship.get("countries") or []:
            if cc:
                countries.append(str(cc).upper())

    primary_loc = item.get("primary_location") or {}
    primary_source = (primary_loc.get("source") or {}) if isinstance(primary_loc, dict) else {}
    venue = primary_source.get("display_name")
    if not venue:
        host_venue = item.get("host_venue") or {}
        if isinstance(host_venue, dict):
            venue = host_venue.get("display_name")

    oa_info = item.get("open_access") or {}
    best_oa = item.get("best_oa_location") or {}
    is_oa = bool(oa_info.get("is_oa"))
    oa_url = (
        oa_info.get("oa_url")
        or (best_oa.get("pdf_url") if isinstance(best_oa, dict) else None)
        or (best_oa.get("landing_page_url") if isinstance(best_oa, dict) else None)
    )
    if isinstance(oa_url, str) and "openalex.org/works/" in oa_url.lower():
        oa_url = None

    canonical_oa_url = _canonical_openalex_url(oa_id)
    primary_landing = primary_loc.get("landing_page_url") if isinstance(primary_loc, dict) else None
    if isinstance(primary_landing, str) and "openalex.org/works/" in primary_landing.lower():
        primary_landing = canonical_oa_url
    landing_url = primary_landing or canonical_oa_url or (f"https://doi.org/{doi}" if doi else None)

    topics: list[str] = []
    for topic in item.get("topics") or []:
        if isinstance(topic, dict) and topic.get("display_name"):
            topics.append(topic["display_name"])
    if not topics:
        for concept in item.get("concepts") or []:
            if isinstance(concept, dict) and concept.get("display_name"):
                topics.append(concept["display_name"])

    abstract = reconstruct_abstract(item.get("abstract_inverted_index"))
    if not abstract and item.get("abstract"):
        abstract = strip_html_tags(item.get("abstract"))

    raw_ids: dict[str, str] = {}
    if oa_id:
        raw_ids["openalex"] = oa_id
    if doi:
        raw_ids["doi"] = doi
    if pmid:
        raw_ids["pmid"] = pmid

    year = item.get("publication_year")
    work_id = f"{source_override}:{oa_id}" if oa_id else f"{source_override}:{doi or 'unknown'}"

    return Work(
        id=work_id,
        source=source_override,
        sources=[source_override],
        doi=doi,
        openalex_id=oa_id,
        pmid=pmid,
        title=str(item.get("title") or item.get("display_name") or "").strip(),
        abstract=abstract,
        authors=_dedupe_preserve(authors),
        institutions=_dedupe_preserve(institutions),
        countries=_dedupe_preserve(countries),
        year=int(year) if isinstance(year, int) else None,
        publication_date=item.get("publication_date"),
        venue=venue,
        is_open_access=is_oa,
        oa_url=oa_url,
        url=landing_url,
        cited_by_count=int(item.get("cited_by_count") or 0),
        topics=_dedupe_preserve(topics)[:10],
        language=item.get("language"),
        work_type=item.get("type"),
        raw_ids=raw_ids,
    )


class OpenAlexConnector(BibliographicConnector):
    """Connector for the OpenAlex Works REST API."""

    name = "openalex"
    base_url = "https://api.openalex.org"

    def _mailto(self) -> str | None:
        return os.environ.get("OPENALEX_MAILTO") or None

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
        params: dict[str, Any] = {
            "search": query,
            "per-page": max(1, min(limit, 200)),
        }
        mailto = self._mailto()
        if mailto:
            params["mailto"] = mailto

        filters: list[str] = []
        if country:
            filters.append(f"authorships.institutions.country_code:{country.strip().upper()}")
        if year_from is not None and year_to is not None:
            filters.append(f"publication_year:{year_from}-{year_to}")
        elif year_from is not None:
            filters.append(f"publication_year:>{year_from - 1}")
        elif year_to is not None:
            filters.append(f"publication_year:<{year_to + 1}")
        if open_access:
            filters.append("is_oa:true")
        if filters:
            params["filter"] = ",".join(filters)

        data = self._get_json(f"{self.base_url}/works", params=params)
        results = data.get("results") or []
        return [parse_openalex_work(item) for item in results[:limit]]

    def get_work(self, identifier: str) -> Work | None:
        cleaned = identifier.strip()
        if not cleaned:
            return None
        cleaned = cleaned.removeprefix("openalex:")

        doi = normalize_doi(cleaned) if ("10." in cleaned or cleaned.lower().startswith("doi:")) else None
        if doi:
            target = f"{self.base_url}/works/https://doi.org/{quote(doi, safe='/:')}"
        elif cleaned.startswith(("http://", "https://")):
            oa_short = _short_openalex_id(cleaned)
            target = f"{self.base_url}/works/{oa_short}"
        else:
            target = f"{self.base_url}/works/{quote(cleaned, safe='')}"

        params: dict[str, Any] = {}
        mailto = self._mailto()
        if mailto:
            params["mailto"] = mailto

        response = self._request("GET", target, params=params or None)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return parse_openalex_work(response.json())
