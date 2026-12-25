"""Crossref REST API connector."""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import quote

from biblio_okf.connectors.base import (
    BibliographicConnector,
    normalize_doi,
    normalize_license,
    strip_html_tags,
)
from biblio_okf.models import Work


def _extract_date_parts(item: dict[str, Any]) -> tuple[int | None, str | None]:
    for key in ("published-print", "published-online", "published", "issued", "created"):
        node = item.get(key)
        if not isinstance(node, dict):
            continue
        date_parts = node.get("date-parts")
        if isinstance(date_parts, list) and date_parts and isinstance(date_parts[0], list):
            parts = [p for p in date_parts[0] if isinstance(p, int)]
            if not parts:
                continue
            year = parts[0]
            if len(parts) >= 3:
                pub_date = f"{parts[0]:04d}-{parts[1]:02d}-{parts[2]:02d}"
            elif len(parts) == 2:
                pub_date = f"{parts[0]:04d}-{parts[1]:02d}"
            else:
                pub_date = f"{parts[0]:04d}"
            return year, pub_date
    return None, None


def _parse_crossref_item(item: dict[str, Any]) -> Work:
    doi = normalize_doi(item.get("DOI"))
    titles = item.get("title") or []
    title = str(titles[0]).strip() if isinstance(titles, list) and titles else str(titles or "").strip()

    authors: list[str] = []
    institutions: list[str] = []
    countries: list[str] = []
    orcids_seen: set[str] = set()
    for author in item.get("author") or []:
        if not isinstance(author, dict):
            continue
        given = (author.get("given") or "").strip()
        family = (author.get("family") or "").strip()
        full = " ".join(part for part in (given, family) if part) or (author.get("name") or "").strip()
        if full:
            authors.append(full)
        raw_orcid = str(author.get("ORCID") or "").strip()
        if raw_orcid:
            orcids_seen.add(raw_orcid.lower())
        for aff in author.get("affiliation") or []:
            if isinstance(aff, dict) and aff.get("name"):
                name = str(aff["name"]).strip()
                if name and name not in institutions:
                    institutions.append(name)
                if "bolivia" in name.lower() and "BO" not in countries:
                    countries.append("BO")

    containers = item.get("container-title") or []
    venue = str(containers[0]).strip() if isinstance(containers, list) and containers else None

    licenses = item.get("license") or []
    oa_url: str | None = None
    is_oa = False
    norm_license = ""
    for lic in licenses:
        if isinstance(lic, dict) and lic.get("URL"):
            lic_url = str(lic["URL"])
            if not norm_license:
                norm_license = normalize_license(lic_url)
            if "creativecommons.org" in lic_url.lower() or "open" in lic_url.lower():
                is_oa = True

    for link in item.get("link") or []:
        if isinstance(link, dict) and link.get("URL"):
            link_url = str(link["URL"]).strip()
            content_type = str(link.get("content-type", "")).lower()
            intended = str(link.get("intended-application", "")).lower()
            if (
                "pdf" in content_type
                or link_url.lower().endswith(".pdf")
                or intended == "text-mining"
            ):
                oa_url = link_url
                break

    funder_names: list[str] = []
    seen_funders: set[str] = set()
    for funder in item.get("funder") or []:
        if isinstance(funder, dict) and funder.get("name"):
            fname = str(funder["name"]).strip()
            if fname and fname.lower() not in seen_funders:
                seen_funders.add(fname.lower())
                funder_names.append(fname)

    publisher = str(item.get("publisher") or "").strip()
    reference_count = int(item.get("reference-count") or 0)

    year, pub_date = _extract_date_parts(item)
    subjects = [str(s).strip() for s in (item.get("subject") or []) if str(s).strip()]
    abstract = strip_html_tags(item.get("abstract"))
    landing_url = item.get("URL") or (f"https://doi.org/{doi}" if doi else None)

    raw_ids = {"doi": doi} if doi else {}
    return Work(
        id=f"crossref:{doi or 'unknown'}",
        source="crossref",
        sources=["crossref"],
        doi=doi,
        title=title,
        abstract=abstract,
        authors=authors,
        institutions=institutions,
        countries=countries,
        year=year,
        publication_date=pub_date,
        venue=venue,
        is_open_access=is_oa,
        oa_url=oa_url if is_oa else None,
        url=landing_url,
        cited_by_count=int(item.get("is-referenced-by-count") or 0),
        topics=subjects[:10],
        language=item.get("language"),
        work_type=item.get("type"),
        raw_ids=raw_ids,
        funder_names=funder_names,
        license=norm_license,
        orcid_count=len(orcids_seen),
        publisher=publisher,
        reference_count=reference_count,
    )


class CrossrefConnector(BibliographicConnector):
    """Connector for the Crossref Works REST API."""

    name = "crossref"
    base_url = "https://api.crossref.org/works"

    def _mailto(self) -> str | None:
        return os.environ.get("CROSSREF_MAILTO") or None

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
            "query": query,
            "rows": max(1, min(limit, 100)),
        }
        if country:
            country_term = "Bolivia" if country.strip().upper() == "BO" else country.strip()
            params["query.affiliation"] = country_term

        mailto = self._mailto()
        if mailto:
            params["mailto"] = mailto

        filters: list[str] = []
        if year_from is not None:
            filters.append(f"from-pub-date:{year_from}-01-01")
        if year_to is not None:
            filters.append(f"until-pub-date:{year_to}-12-31")
        if open_access:
            filters.append("has-full-text:true")
        if filters:
            params["filter"] = ",".join(filters)

        data = self._get_json(self.base_url, params=params)
        message = data.get("message") or {}
        items = message.get("items") or []
        works = [_parse_crossref_item(item) for item in items]
        if open_access:
            for w in works:
                if not w.is_open_access and w.oa_url:
                    w.is_open_access = True
        return works[:limit]

    def get_work(self, identifier: str) -> Work | None:
        doi = normalize_doi(identifier)
        if not doi:
            return None
        params: dict[str, Any] = {}
        mailto = self._mailto()
        if mailto:
            params["mailto"] = mailto

        url = f"{self.base_url}/{quote(doi, safe='/')}"
        response = self._request("GET", url, params=params or None)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        message = response.json().get("message") or {}
        return _parse_crossref_item(message)
