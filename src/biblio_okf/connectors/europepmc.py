"""Europe PMC RESTful Web Services connector."""

from __future__ import annotations

from typing import Any

from biblio_okf.connectors.base import (
    BibliographicConnector,
    normalize_doi,
    strip_html_tags,
)
from biblio_okf.models import Work


def _parse_europepmc_result(item: dict[str, Any]) -> Work:
    pmid = str(item.get("pmid")).strip() if item.get("pmid") else None
    pmcid = str(item.get("pmcid")).strip() if item.get("pmcid") else None
    doi = normalize_doi(item.get("doi"))
    ext_id = str(item.get("id") or pmid or pmcid or doi or "unknown").strip()

    authors: list[str] = []
    institutions: list[str] = []
    author_list = (item.get("authorList") or {}).get("author") or []
    for author in author_list:
        if not isinstance(author, dict):
            continue
        name = author.get("fullName") or (
            f"{author.get('firstName', '')} {author.get('lastName', '')}".strip()
        )
        if name:
            authors.append(str(name).strip())
        aff = author.get("affiliation")
        if aff and str(aff).strip() and str(aff).strip() not in institutions:
            institutions.append(str(aff).strip())

    if not authors and item.get("authorString"):
        authors = [a.strip() for a in str(item["authorString"]).split(",") if a.strip()]

    journal_info = item.get("journalInfo") or {}
    journal = journal_info.get("journal") or {}
    venue = (
        journal.get("title")
        or journal.get("medlineAbbreviation")
        or item.get("journalTitle")
        or None
    )

    is_oa = str(item.get("isOpenAccess", "")).upper() == "Y"
    oa_url: str | None = None
    landing_url: str | None = None
    ft_urls = (item.get("fullTextUrlList") or {}).get("fullTextUrl") or []
    for entry in ft_urls:
        if not isinstance(entry, dict) or not entry.get("url"):
            continue
        url_val = str(entry["url"])
        availability = str(entry.get("availabilityCode", "")).upper()
        doc_style = str(entry.get("documentStyle", "")).lower()
        if not landing_url:
            landing_url = url_val
        if (availability == "OA" or doc_style == "pdf") and not oa_url:
            oa_url = url_val

    if not landing_url and pmid:
        landing_url = f"https://europepmc.org/article/MED/{pmid}"
    elif not landing_url and pmcid:
        landing_url = f"https://europepmc.org/article/PMC/{pmcid}"

    pub_year_raw = item.get("pubYear")
    year = int(pub_year_raw) if str(pub_year_raw or "").isdigit() else None

    topics: list[str] = []
    mesh_list = (item.get("meshHeadingList") or {}).get("meshHeading") or []
    for mesh in mesh_list:
        if isinstance(mesh, dict) and mesh.get("descriptorName"):
            topics.append(str(mesh["descriptorName"]))

    raw_ids: dict[str, str] = {"europepmc": ext_id}
    if pmid:
        raw_ids["pmid"] = pmid
    if pmcid:
        raw_ids["pmcid"] = pmcid
    if doi:
        raw_ids["doi"] = doi

    return Work(
        id=f"europepmc:{ext_id}",
        source="europepmc",
        sources=["europepmc"],
        doi=doi,
        pmid=pmid,
        title=strip_html_tags(item.get("title")) or "",
        abstract=strip_html_tags(item.get("abstractText")),
        authors=authors,
        institutions=institutions,
        countries=[],
        year=year,
        publication_date=item.get("firstPublicationDate"),
        venue=venue,
        is_open_access=is_oa,
        oa_url=oa_url,
        url=landing_url,
        cited_by_count=int(item.get("citedByCount") or 0),
        topics=topics[:10],
        language=item.get("language"),
        work_type=item.get("pubType") or "article",
        raw_ids=raw_ids,
    )


class EuropePMCConnector(BibliographicConnector):
    """Connector for the Europe PMC REST API."""

    name = "europepmc"
    base_url = "https://www.ebi.ac.uk/europepmc/webservices/rest"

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
        clauses = [f"({query})"]
        if country:
            country_term = "Bolivia" if country.strip().upper() == "BO" else country.strip()
            clauses.append(f'AFF:"{country_term}"')
        if year_from is not None or year_to is not None:
            start = year_from if year_from is not None else 1900
            end = year_to if year_to is not None else 2100
            clauses.append(f"PUB_YEAR:[{start} TO {end}]")
        if open_access:
            clauses.append("OPEN_ACCESS:Y")

        params: dict[str, Any] = {
            "query": " AND ".join(clauses),
            "format": "json",
            "resultType": "core",
            "pageSize": max(1, min(limit, 100)),
        }
        data = self._get_json(f"{self.base_url}/search", params=params)
        results = (data.get("resultList") or {}).get("result") or []
        return [_parse_europepmc_result(item) for item in results[:limit]]

    def get_work(self, identifier: str) -> Work | None:
        cleaned = identifier.strip()
        if not cleaned:
            return None
        cleaned = cleaned.removeprefix("europepmc:")
        doi = normalize_doi(cleaned) if "10." in cleaned else None
        q = f'DOI:"{doi}"' if doi else f"EXT_ID:{cleaned}"
        data = self._get_json(
            f"{self.base_url}/search",
            params={"query": q, "format": "json", "resultType": "core", "pageSize": 1},
        )
        results = (data.get("resultList") or {}).get("result") or []
        return _parse_europepmc_result(results[0]) if results else None
