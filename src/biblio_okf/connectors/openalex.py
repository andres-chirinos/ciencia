"""OpenAlex bibliographic API connector."""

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

# Audited OpenAlex Bolivian institutional homonym collisions (quarantined in data/processed/quarantine/).
BOLIVIA_HOMONYM_IDS: tuple[str, ...] = (
    "I4210143738",  # Universidad de Los Andes (CO/VE/CL collision)
    "I120753068",   # Universidad La Salle (CO/MX/PH collision)
    "I4210146931",  # Universidad Andina Simón Bolívar (Sede Ecuador collision)
    "I4210107451",  # Universidad Loyola (ES/CO collision)
    "I4210108197",  # Universidad Central / UNICEN (AR/CO/CL/CU collision)
    "I4210123397",  # Plan International (global HQ collision)
    "I4210149083",  # Universidad Unidad (bare word "Unidad" collision)
    "I4210133381",  # Universidad Latinoamericana / ULAT (MX/PE collision)
)
_HOMONYM_SET: frozenset[str] = frozenset(BOLIVIA_HOMONYM_IDS)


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
    pmcid_raw = ids_dict.get("pmcid")
    pmcid = pmcid_raw.rstrip("/").rsplit("/", 1)[-1] if isinstance(pmcid_raw, str) and pmcid_raw else ""

    authors: list[str] = []
    institutions: list[str] = []
    countries: list[str] = []
    orcids_seen: set[str] = set()
    primary_institution_id = ""
    primary_ror_id = ""

    for authorship in item.get("authorships") or []:
        if not isinstance(authorship, dict):
            continue
        author_obj = authorship.get("author") or {}
        author_name = author_obj.get("display_name") or authorship.get("raw_author_name")
        if author_name:
            authors.append(author_name)
        author_orcid = str(author_obj.get("orcid") or "").strip()
        if author_orcid:
            orcids_seen.add(author_orcid.lower())
        for inst in authorship.get("institutions") or []:
            if not isinstance(inst, dict):
                continue
            inst_name = inst.get("display_name")
            if inst_name:
                institutions.append(inst_name)
            cc = inst.get("country_code")
            if cc:
                countries.append(str(cc).upper())
            inst_short = _short_openalex_id(inst.get("id")) or ""
            inst_ror = str(inst.get("ror") or "").strip()
            if (
                str(cc or "").upper() == "BO"
                and inst_short
                and inst_short not in _HOMONYM_SET
                and not primary_institution_id
            ):
                primary_institution_id = inst_short
                primary_ror_id = inst_ror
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

    publisher = str(primary_source.get("host_organization_name") or "").strip()
    oa_info = item.get("open_access") or {}
    best_oa = item.get("best_oa_location") or {}
    is_oa = bool(oa_info.get("is_oa"))
    oa_status = str(oa_info.get("oa_status") or "").strip()
    oa_url = (
        oa_info.get("oa_url")
        or (best_oa.get("pdf_url") if isinstance(best_oa, dict) else None)
        or (best_oa.get("landing_page_url") if isinstance(best_oa, dict) else None)
    )
    if isinstance(oa_url, str) and "openalex.org/works/" in oa_url.lower():
        oa_url = None

    raw_license = (
        (primary_loc.get("license") if isinstance(primary_loc, dict) else None)
        or (best_oa.get("license") if isinstance(best_oa, dict) else None)
    )
    norm_license = normalize_license(raw_license)

    canonical_oa_url = _canonical_openalex_url(oa_id)
    primary_landing = primary_loc.get("landing_page_url") if isinstance(primary_loc, dict) else None
    if isinstance(primary_landing, str) and "openalex.org/works/" in primary_landing.lower():
        primary_landing = canonical_oa_url
    landing_url = primary_landing or canonical_oa_url or (f"https://doi.org/{doi}" if doi else None)

    primary_topic_obj = item.get("primary_topic") or {}
    field_obj = primary_topic_obj.get("field") if isinstance(primary_topic_obj, dict) else {}
    field_id = _short_openalex_id(field_obj.get("id")) if isinstance(field_obj, dict) else ""
    field_name = str(field_obj.get("display_name") or "").strip() if isinstance(field_obj, dict) else ""

    topics: list[str] = []
    for topic in item.get("topics") or []:
        if isinstance(topic, dict) and topic.get("display_name"):
            topics.append(topic["display_name"])
    if not topics:
        for concept in item.get("concepts") or []:
            if isinstance(concept, dict) and concept.get("display_name"):
                topics.append(concept["display_name"])

    funder_names: list[str] = []
    for grant in item.get("grants") or []:
        if isinstance(grant, dict) and grant.get("funder_display_name"):
            funder_names.append(str(grant["funder_display_name"]).strip())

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
    if pmcid:
        raw_ids["pmcid"] = pmcid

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
        oa_status=oa_status,
        primary_institution_id=primary_institution_id,
        primary_ror_id=primary_ror_id,
        field_id=field_id or "",
        field_name=field_name,
        pmcid=pmcid,
        funder_names=_dedupe_preserve(funder_names),
        license=norm_license,
        orcid_count=len(orcids_seen),
        publisher=publisher,
        reference_count=int(item.get("referenced_works_count") or 0),
    )


class OpenAlexConnector(BibliographicConnector):
    """Connector for the OpenAlex Works REST API."""

    name = "openalex"
    base_url = "https://api.openalex.org"

    def _mailto(self) -> str | None:
        return os.environ.get("OPENALEX_MAILTO") or None

    def _auth_headers(self) -> dict[str, str] | None:
        api_key = (os.environ.get("OPENALEX_API_KEY") or "").strip()
        return {"Authorization": f"Bearer {api_key}"} if api_key else None

    def search(
        self,
        query: str,
        *,
        limit: int = 10,
        country: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        open_access: bool = False,
        exclude_homonyms: bool = True,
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
            cc = country.strip().upper()
            filters.append(f"authorships.institutions.country_code:{cc}")
            if cc == "BO" and exclude_homonyms:
                for homonym_id in BOLIVIA_HOMONYM_IDS:
                    filters.append(f"authorships.institutions.id:!{homonym_id}")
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

        data = self._get_json(
            f"{self.base_url}/works",
            params=params,
            headers=self._auth_headers(),
        )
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

        response = self._request(
            "GET",
            target,
            params=params or None,
            headers=self._auth_headers(),
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return parse_openalex_work(response.json())

    def resolve_truncated_authorships(self, work: Work) -> Work:
        """Fetch full single-entity GET /works/<id> ($0 cost) when >100-author list responses omit BO affiliation."""
        if work.primary_institution_id or not work.openalex_id:
            return work
        full = self.get_work(work.openalex_id)
        return full if full is not None else work
