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
    countries: list[str] = []

    def _add_aff(raw_aff: Any) -> None:
        if not raw_aff:
            return
        val = str(raw_aff).strip()
        if val and val not in institutions:
            institutions.append(val)
        if val and "bolivia" in val.lower() and "BO" not in countries:
            countries.append("BO")

    author_list = (item.get("authorList") or {}).get("author") or []
    for author in author_list:
        if not isinstance(author, dict):
            continue
        name = author.get("fullName") or (
            f"{author.get('firstName', '')} {author.get('lastName', '')}".strip()
        )
        if name:
            authors.append(str(name).strip())
        _add_aff(author.get("affiliation"))
        aff_details = (author.get("authorAffiliationDetailsList") or {}).get("authorAffiliation") or []
        for entry in aff_details:
            if isinstance(entry, dict):
                _add_aff(entry.get("affiliation"))

    _add_aff(item.get("affiliation"))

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
    seen_topics: set[str] = set()
    mesh_list = (item.get("meshHeadingList") or {}).get("meshHeading") or []
    for mesh in mesh_list:
        if isinstance(mesh, dict) and mesh.get("descriptorName"):
            desc = str(mesh["descriptorName"]).strip()
            if desc and desc.lower() not in seen_topics:
                seen_topics.add(desc.lower())
                topics.append(desc)

    funder_names: list[str] = []
    seen_funders: set[str] = set()
    grants = (item.get("grantsList") or {}).get("grant") or []
    for grant in grants:
        if isinstance(grant, dict) and grant.get("agency"):
            agency = str(grant["agency"]).strip()
            if agency and agency.lower() not in seen_funders:
                seen_funders.add(agency.lower())
                funder_names.append(agency)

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
        countries=countries,
        year=year,
        publication_date=item.get("firstPublicationDate"),
        venue=venue,
        is_open_access=is_oa,
        oa_url=oa_url,
        url=landing_url,
        cited_by_count=int(item.get("citedByCount") or 0),
        topics=topics[:15],
        language=item.get("language"),
        work_type=item.get("pubType") or "article",
        raw_ids=raw_ids,
        pmcid=pmcid or "",
        funder_names=funder_names,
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
        clauses: list[str] = []
        cleaned_query = query.strip()
        if cleaned_query and cleaned_query != "*":
            clauses.append(f"({cleaned_query})")
        if country:
            country_term = "Bolivia" if country.strip().upper() == "BO" else country.strip()
            clauses.append(f'AFF:"{country_term}"')
        if not clauses:
            clauses.append('AFF:"Bolivia"')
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

    def batch_lookup_dois(
        self,
        dois: list[str],
        *,
        batch_size: int = 18,
    ) -> dict[str, Work]:
        """Enrich multiple DOIs in compact OR-clause batches (15-20 DOIs per request)."""
        norm_dois: list[str] = []
        seen: set[str] = set()
        for raw in dois:
            norm = normalize_doi(raw)
            if norm and norm not in seen:
                seen.add(norm)
                norm_dois.append(norm)

        safe_batch = max(1, min(int(batch_size), 25))
        matched: dict[str, Work] = {}
        for idx in range(0, len(norm_dois), safe_batch):
            chunk = norm_dois[idx : idx + safe_batch]
            query = " OR ".join(f'DOI:"{d}"' for d in chunk)
            data = self._get_json(
                f"{self.base_url}/search",
                params={
                    "query": query,
                    "format": "json",
                    "resultType": "core",
                    "pageSize": max(len(chunk) + 5, 25),
                },
            )
            results = (data.get("resultList") or {}).get("result") or []
            for item in results:
                work = _parse_europepmc_result(item)
                if work.doi and work.doi in seen:
                    matched[work.doi] = work
        return matched
