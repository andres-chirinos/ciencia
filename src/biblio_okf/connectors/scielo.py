"""SciELO bibliographic connector with OpenAlex SciELO fallback."""

from __future__ import annotations

from typing import Any

import httpx

from biblio_okf.connectors.base import (
    BibliographicConnector,
    normalize_doi,
    strip_html_tags,
)
from biblio_okf.connectors.openalex import parse_openalex_work
from biblio_okf.models import Work


def _normalize_scielo_country(country: str | None) -> tuple[str | None, str | None]:
    """Return (scielo_collection_code, iso2_country_code) for a country filter."""
    if not country:
        return None, None
    c = country.strip().lower()
    if c in {"bo", "bol", "bolivia"}:
        return "bol", "BO"
    if len(c) == 2:
        return c, c.upper()
    return c, c[:2].upper()


def _parse_scielo_doc(doc: dict[str, Any]) -> Work:
    pid = str(doc.get("id") or doc.get("pid") or "").strip()
    doi = normalize_doi(doc.get("doi"))
    titles = doc.get("ti") or doc.get("title") or []
    if isinstance(titles, list):
        title = str(titles[0]) if titles else ""
    else:
        title = str(titles or "")

    abstracts = doc.get("ab") or doc.get("abstract") or []
    if isinstance(abstracts, list):
        abstract = str(abstracts[0]) if abstracts else None
    else:
        abstract = str(abstracts) if abstracts else None

    authors = [str(a).strip() for a in (doc.get("au") or doc.get("authors") or []) if str(a).strip()]
    institutions = [
        str(aff).strip() for aff in (doc.get("aff") or doc.get("institutions") or []) if str(aff).strip()
    ]
    countries = [
        str(c).strip().upper() for c in (doc.get("in") or doc.get("countries") or []) if str(c).strip()
    ]

    year_raw = doc.get("da") or doc.get("publication_year") or doc.get("year")
    year: int | None = None
    pub_date: str | None = None
    if year_raw is not None:
        s = str(year_raw).strip()
        if len(s) >= 4 and s[:4].isdigit():
            year = int(s[:4])
            pub_date = s
    venue = doc.get("ta") or doc.get("journal") or doc.get("venue")
    if isinstance(venue, list):
        venue = str(venue[0]) if venue else None

    landing_url = doc.get("fulltext_html") or doc.get("url")
    if not landing_url and pid:
        landing_url = f"https://www.scielo.org/article/{pid}"
    oa_url = doc.get("fulltext_pdf") or doc.get("oa_url") or landing_url

    topics = [str(t).strip() for t in (doc.get("subject_area") or doc.get("topics") or []) if str(t).strip()]
    raw_ids: dict[str, str] = {}
    if pid:
        raw_ids["scielo_pid"] = pid
    if doi:
        raw_ids["doi"] = doi

    return Work(
        id=f"scielo:{pid or doi or 'unknown'}",
        source="scielo",
        sources=["scielo"],
        doi=doi,
        title=strip_html_tags(title) or "",
        abstract=strip_html_tags(abstract),
        authors=authors,
        institutions=institutions,
        countries=countries,
        year=year,
        publication_date=pub_date,
        venue=str(venue) if venue else None,
        is_open_access=True,
        oa_url=oa_url,
        url=landing_url,
        cited_by_count=int(doc.get("cited_by_count") or 0),
        topics=topics,
        language=str(doc.get("la")[0]) if isinstance(doc.get("la"), list) and doc.get("la") else doc.get("la"),
        work_type="article",
        raw_ids=raw_ids,
    )


class SciELOConnector(BibliographicConnector):
    """Connector for SciELO Search/ArticleMeta with OpenAlex SciELO fallback."""

    name = "scielo"
    base_url = "https://search.scielo.org/"
    articlemeta_url = "https://articlemeta.scielo.org/api/v1/article/"
    openalex_url = "https://api.openalex.org/works"

    def _search_openalex_scielo(
        self,
        query: str,
        *,
        limit: int,
        iso2_country: str | None,
        year_from: int | None,
        year_to: int | None,
        open_access: bool,
    ) -> list[Work]:
        filters = ["primary_location.source.display_name.search:SciELO"]
        if iso2_country:
            filters.append(f"authorships.institutions.country_code:{iso2_country}")
        if year_from is not None and year_to is not None:
            filters.append(f"publication_year:{year_from}-{year_to}")
        elif year_from is not None:
            filters.append(f"publication_year:>{year_from - 1}")
        elif year_to is not None:
            filters.append(f"publication_year:<{year_to + 1}")
        if open_access:
            filters.append("is_oa:true")

        params: dict[str, Any] = {
            "search": query,
            "per-page": max(1, min(limit, 100)),
            "filter": ",".join(filters),
        }
        data = self._get_json(self.openalex_url, params=params)
        results = data.get("results") or []
        works = []
        for item in results[:limit]:
            w = parse_openalex_work(item, source_override="scielo")
            w.raw_ids["fallback"] = "openalex_scielo"
            works.append(w)
        return works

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
        scielo_code, iso2_country = _normalize_scielo_country(country)
        params: dict[str, Any] = {
            "q": query,
            "lang": "es",
            "count": max(1, min(limit, 100)),
            "output": "json",
        }
        if scielo_code:
            params["filter[in][]"] = scielo_code
        if year_from is not None or year_to is not None:
            params["filter[year_cluster][]"] = f"{year_from or ''}-{year_to or ''}"

        try:
            response = self._request("GET", self.base_url, params=params)
            if response.status_code == 200:
                payload = response.json()
                docs = (
                    payload.get("response", {}).get("docs")
                    or payload.get("docs")
                    or payload.get("objects")
                    or []
                )
                if isinstance(docs, list):
                    works = [_parse_scielo_doc(doc) for doc in docs]
                    filtered: list[Work] = []
                    for w in works:
                        if year_from is not None and w.year is not None and w.year < year_from:
                            continue
                        if year_to is not None and w.year is not None and w.year > year_to:
                            continue
                        if open_access and not w.is_open_access:
                            continue
                        filtered.append(w)
                    return filtered[:limit]
        except (httpx.HTTPError, ValueError):
            pass

        return self._search_openalex_scielo(
            query,
            limit=limit,
            iso2_country=iso2_country,
            year_from=year_from,
            year_to=year_to,
            open_access=open_access,
        )

    def get_work(self, identifier: str) -> Work | None:
        cleaned = identifier.strip()
        if not cleaned:
            return None
        cleaned = cleaned.removeprefix("scielo:")
        try:
            response = self._request(
                "GET",
                self.articlemeta_url,
                params={"code": cleaned, "format": "json"},
            )
            if response.status_code == 200:
                payload = response.json()
                if isinstance(payload, dict) and (payload.get("title") or payload.get("code")):
                    return _parse_scielo_doc(payload)
        except (httpx.HTTPError, ValueError):
            return None
        return None
