"""SciELO bibliographic connector with SciELO Bolivia OAI-PMH, ArticleMeta, and OpenAlex fallback."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any

import httpx

from biblio_okf.connectors.base import (
    BibliographicConnector,
    normalize_doi,
    parse_xml_safe,
    strip_html_tags,
)
from biblio_okf.connectors.openalex import parse_openalex_work
from biblio_okf.models import Work

_OAI_NS = "http://www.openarchives.org/OAI/2.0/"
_DC_NS = "http://purl.org/dc/elements/1.1/"

# Authoritative 44 SciELO Bolivia journal ISSNs (verified via www.scielo.org.bo OAI-PMH ListSets).
SCIELO_BOLIVIA_ISSNS: frozenset[str] = frozenset(
    {
        "1683-0789", "2077-2161", "2664-0902", "1652-6776", "1605-2528",
        "2415-0622", "2518-8283", "2071-081X", "1012-2966", "2616-7964",
        "2518-4431", "2070-8157", "2075-8936", "2412-5733", "2311-2581",
        "2308-3859", "2072-9294", "2415-2250", "1815-0276", "2306-8671",
        "1562-3823", "0250-5460", "2077-3323", "2225-8787", "1817-7433",
        "2520-9825", "2310-0265", "2075-6194", "2409-1618", "2223-3032",
        "1024-0675", "2519-5352", "2959-9040", "1997-4043", "2521-2737",
        "2413-2810", "2074-4706", "1726-8958", "1994-3733", "3006-1385",
        "2959-6513", "0040-2915", "1990-7451", "2664-3243",
    }
)

_SGML_PREFIX_RE = re.compile(
    r'^(?:issn="[^"]*"\s*\]\s*)?(?:\[(?:ign|front|titlegrp|title[^\]]*|/[^\]]+)\]\s*)+',
    re.IGNORECASE,
)
_SGML_TAG_RE = re.compile(r"\[/?(?:ign|front|titlegrp|title(?:\s+[^\]]*)?|subtit|sec|p)\]", re.IGNORECASE)


def clean_scielo_text(text: str | None) -> str:
    """Strip legacy SciELO ISIS/SGML markup (e.g. `[ign]`, `[title language="es"]`) and HTML."""
    if not text:
        return ""
    cleaned = str(text).strip()
    cleaned = re.sub(r'^issn="[^"]*"\]\s*', "", cleaned, flags=re.IGNORECASE)
    # Remove leading SGML header blocks like `[ign]ARTÍCULOS CIENTÍFICOS[front][ign] [titlegrp][ign] [title language="es"]`
    if "[title" in cleaned.lower():
        cleaned = re.split(r"\[title[^\]]*\]", cleaned, maxsplit=1, flags=re.IGNORECASE)[-1]
    cleaned = _SGML_PREFIX_RE.sub("", cleaned)
    cleaned = _SGML_TAG_RE.sub(" ", cleaned)
    stripped = strip_html_tags(cleaned) or ""
    return re.sub(r"\s+", " ", stripped).strip()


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

    is_bo = "BOL" in countries or "BO" in countries or (
        isinstance(landing_url, str) and "scielo.org.bo" in landing_url.lower()
    )

    return Work(
        id=f"scielo:{pid or doi or 'unknown'}",
        source="scielo",
        sources=["scielo"],
        doi=doi,
        title=clean_scielo_text(title),
        abstract=clean_scielo_text(abstract) or None,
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
        oa_status="diamond",
        is_scielo_bolivia=is_bo,
    )


def parse_articlemeta_article(payload: dict[str, Any]) -> Work:
    """Parse a SciELO ArticleMeta v1 ISIS JSON article into a normalized Work."""
    article = payload.get("article") if isinstance(payload.get("article"), dict) else payload
    pid = str(payload.get("code") or article.get("v880", [{}])[0].get("_", "")).strip()
    collection = str(payload.get("collection") or "").strip().lower()
    issn = str(payload.get("code_title") or "").strip()

    raw_titles = article.get("v12") or []
    title = ""
    if isinstance(raw_titles, list) and raw_titles:
        # Prefer Spanish title when multiple languages exist
        es_titles = [t for t in raw_titles if isinstance(t, dict) and str(t.get("l", "")).lower() == "es"]
        chosen = es_titles[0] if es_titles else raw_titles[0]
        title = clean_scielo_text(chosen.get("_") if isinstance(chosen, dict) else str(chosen))

    authors: list[str] = []
    for au in article.get("v10") or []:
        if not isinstance(au, dict):
            continue
        full = " ".join(p for p in (str(au.get("n") or "").strip(), str(au.get("s") or "").strip()) if p)
        if not full:
            full = str(au.get("_") or "").strip()
        if full and full not in authors:
            authors.append(full)

    institutions: list[str] = []
    for aff in article.get("v70") or []:
        if not isinstance(aff, dict):
            continue
        inst = clean_scielo_text(aff.get("_") or aff.get("1") or "")
        if inst and inst not in institutions:
            institutions.append(inst)

    raw_doi_list = article.get("v237") or []
    doi_val = raw_doi_list[0].get("_") if isinstance(raw_doi_list, list) and raw_doi_list and isinstance(raw_doi_list[0], dict) else payload.get("doi")
    doi = normalize_doi(doi_val)

    raw_date = str(payload.get("publication_date") or "").strip()
    if not raw_date:
        v65 = article.get("v65") or []
        if isinstance(v65, list) and v65 and isinstance(v65[0], dict):
            d_str = str(v65[0].get("_") or "").strip()
            if len(d_str) >= 4 and d_str[:4].isdigit():
                raw_date = f"{d_str[:4]}-{d_str[4:6]}-{d_str[6:8]}" if len(d_str) >= 8 and d_str[4:6] != "00" else d_str[:4]
    year = int(raw_date[:4]) if len(raw_date) >= 4 and raw_date[:4].isdigit() else None

    abstracts = article.get("v83") or []
    abstract = None
    if isinstance(abstracts, list) and abstracts:
        first_ab = abstracts[0]
        ab_text = clean_scielo_text(first_ab.get("_") if isinstance(first_ab, dict) else str(first_ab))
        abstract = ab_text or None

    keywords: list[str] = []
    for kw in article.get("v85") or []:
        if isinstance(kw, dict) and kw.get("_"):
            val = clean_scielo_text(kw["_"])
            if val and val not in keywords:
                keywords.append(val)

    v40 = article.get("v40") or []
    lang = str(v40[0].get("_")).strip() if isinstance(v40, list) and v40 and isinstance(v40[0], dict) and v40[0].get("_") else "es"

    is_bo = collection == "bol" or issn in SCIELO_BOLIVIA_ISSNS
    landing = (
        f"http://www.scielo.org.bo/scielo.php?script=sci_arttext&pid={pid}"
        if (is_bo and pid)
        else (f"https://www.scielo.org/article/{pid}" if pid else None)
    )
    raw_ids: dict[str, str] = {}
    if pid:
        raw_ids["scielo_pid"] = pid
    if doi:
        raw_ids["doi"] = doi
    if issn:
        raw_ids["issn"] = issn

    return Work(
        id=f"scielo:{pid or doi or 'unknown'}",
        source="scielo",
        sources=["scielo"],
        doi=doi,
        title=title,
        abstract=abstract,
        authors=authors,
        institutions=institutions,
        countries=["BO"] if is_bo else [],
        year=year,
        publication_date=raw_date or None,
        venue=clean_scielo_text(payload.get("title")) or None,
        is_open_access=True,
        oa_url=landing,
        url=landing,
        cited_by_count=0,
        topics=keywords[:10],
        language=lang,
        work_type=str(payload.get("document_type") or "article").lower(),
        raw_ids=raw_ids,
        oa_status="diamond",
        is_scielo_bolivia=is_bo,
    )


def _parse_oai_dc_record(record: ET.Element, journal_map: dict[str, str] | None = None) -> Work | None:
    """Parse a SciELO Bolivia OAI-PMH `oai_dc` record element into a normalized Work."""
    header = record.find(f"{{{_OAI_NS}}}header")
    if header is not None and header.attrib.get("status") == "deleted":
        return None
    metadata = record.find(f"{{{_OAI_NS}}}metadata")
    if metadata is None:
        return None

    titles = [clean_scielo_text(el.text) for el in metadata.findall(f".//{{{_DC_NS}}}title") if el.text]
    title = next((t for t in titles if t), "")
    if not title:
        return None

    authors = [
        clean_scielo_text(el.text)
        for el in metadata.findall(f".//{{{_DC_NS}}}creator")
        if el.text and clean_scielo_text(el.text)
    ]
    subjects = [
        clean_scielo_text(el.text)
        for el in metadata.findall(f".//{{{_DC_NS}}}subject")
        if el.text and clean_scielo_text(el.text)
    ]
    descs = [clean_scielo_text(el.text) for el in metadata.findall(f".//{{{_DC_NS}}}description") if el.text]
    abstract = next((d for d in descs if d), None)

    pub_date = clean_scielo_text(metadata.findtext(f".//{{{_DC_NS}}}date")) or None
    year = int(pub_date[:4]) if pub_date and len(pub_date) >= 4 and pub_date[:4].isdigit() else None
    lang = clean_scielo_text(metadata.findtext(f".//{{{_DC_NS}}}language")) or "es"
    publisher = clean_scielo_text(metadata.findtext(f".//{{{_DC_NS}}}publisher"))
    source_venue = clean_scielo_text(metadata.findtext(f".//{{{_DC_NS}}}source"))

    identifiers = [
        el.text.strip()
        for el in metadata.findall(f".//{{{_DC_NS}}}identifier")
        if el.text and el.text.strip()
    ]
    landing_url = next((i for i in identifiers if i.startswith(("http://", "https://"))), None)
    doi = next((normalize_doi(i) for i in identifiers if "10." in i), None)

    pid = ""
    if landing_url and "pid=" in landing_url:
        pid = landing_url.split("pid=", 1)[-1].split("&", 1)[0].strip()
    elif header is not None:
        oai_id = (header.findtext(f"{{{_OAI_NS}}}identifier") or "").strip()
        pid = oai_id.rsplit(":", 1)[-1] if ":" in oai_id else oai_id

    set_specs = [
        (el.text or "").strip()
        for el in (header.findall(f"{{{_OAI_NS}}}setSpec") if header is not None else [])
        if (el.text or "").strip() and (el.text or "").strip() != "openaire"
    ]
    issn = set_specs[0] if set_specs else ""
    venue = (journal_map or {}).get(issn) or source_venue or publisher or None

    raw_ids: dict[str, str] = {}
    if pid:
        raw_ids["scielo_pid"] = pid
    if doi:
        raw_ids["doi"] = doi
    if issn:
        raw_ids["issn"] = issn

    return Work(
        id=f"scielo:{pid or doi or 'unknown'}",
        source="scielo",
        sources=["scielo"],
        doi=doi,
        title=title,
        abstract=abstract,
        authors=authors,
        institutions=[publisher] if publisher else [],
        countries=["BO"],
        year=year,
        publication_date=pub_date,
        venue=venue,
        is_open_access=True,
        oa_url=landing_url,
        url=landing_url,
        cited_by_count=0,
        topics=subjects[:10],
        language=lang,
        work_type="article",
        raw_ids=raw_ids,
        oa_status="diamond",
        is_scielo_bolivia=True,
        publisher=publisher,
    )


class SciELOConnector(BibliographicConnector):
    """Connector for SciELO Search, SciELO Bolivia OAI-PMH, ArticleMeta, and OpenAlex fallback."""

    name = "scielo"
    base_url = "https://search.scielo.org/"
    oai_bolivia_url = "http://www.scielo.org.bo/oai/scielo-oai.php"
    articlemeta_url = "https://articlemeta.scielo.org/api/v1/article/"
    articlemeta_journal_url = "https://articlemeta.scielo.org/api/v1/journal/"
    openalex_url = "https://api.openalex.org/works"

    def list_bolivia_journals(self) -> list[dict[str, str]]:
        """List all SciELO Bolivia journals from the official OAI-PMH `ListSets` endpoint."""
        response = self._request(
            "GET",
            self.oai_bolivia_url,
            params={"verb": "ListSets"},
            headers={"Accept": "application/xml"},
        )
        response.raise_for_status()
        root = parse_xml_safe(response.text)
        journals: list[dict[str, str]] = []
        for set_el in root.findall(f".//{{{_OAI_NS}}}set"):
            spec = (set_el.findtext(f"{{{_OAI_NS}}}setSpec") or "").strip()
            name = clean_scielo_text(set_el.findtext(f"{{{_OAI_NS}}}setName"))
            if spec and spec != "openaire":
                journals.append({"issn": spec, "title": name})
        return journals

    def search_oai_pmh(
        self,
        query: str = "",
        *,
        limit: int = 30,
        year_from: int | None = None,
        year_to: int | None = None,
        set_spec: str | None = None,
    ) -> list[Work]:
        """Harvest SciELO Bolivia records directly from the official OAI-PMH 2.0 endpoint."""
        q_tokens = [
            tok
            for tok in re.split(r"\W+", query.strip().lower())
            if len(tok) >= 3 and tok != "bolivia"
        ]

        chosen_set = set_spec.strip() if set_spec else None
        journal_map: dict[str, str] = {}
        if not chosen_set and q_tokens:
            try:
                journals = self.list_bolivia_journals()
                journal_map = {j["issn"]: j["title"] for j in journals}
                for j in journals:
                    if any(tok in j["title"].lower() for tok in q_tokens):
                        chosen_set = j["issn"]
                        break
            except (httpx.HTTPError, ValueError, ET.ParseError):
                pass

        params: dict[str, Any] = {
            "verb": "ListRecords",
            "metadataPrefix": "oai_dc",
        }
        if year_from is not None:
            params["from"] = f"{year_from:04d}-01-01"
        elif not chosen_set:
            # Default to recent records instead of 1991 archive tail when scanning all journals.
            params["from"] = "2023-01-01"
        if year_to is not None:
            params["until"] = f"{year_to:04d}-12-31"
        if chosen_set:
            params["set"] = chosen_set

        works: list[Work] = []
        resumption_token: str | None = None
        max_pages = 3
        for _ in range(max_pages):
            req_params = (
                {"verb": "ListRecords", "resumptionToken": resumption_token}
                if resumption_token
                else params
            )
            response = self._request(
                "GET",
                self.oai_bolivia_url,
                params=req_params,
                headers={"Accept": "application/xml"},
            )
            response.raise_for_status()
            root = parse_xml_safe(response.text)
            for rec in root.findall(f".//{{{_OAI_NS}}}record"):
                work = _parse_oai_dc_record(rec, journal_map=journal_map)
                if work is None:
                    continue
                if year_from is not None and work.year is not None and work.year < year_from:
                    continue
                if year_to is not None and work.year is not None and work.year > year_to:
                    continue
                if q_tokens:
                    haystack = f"{work.title} {work.abstract or ''} {work.venue or ''} {' '.join(work.topics)}".lower()
                    if not any(tok in haystack for tok in q_tokens):
                        continue
                works.append(work)
                if len(works) >= limit:
                    return works

            rt_el = root.find(f".//{{{_OAI_NS}}}resumptionToken")
            resumption_token = (rt_el.text or "").strip() if rt_el is not None else None
            if not resumption_token:
                break
        return works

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
        if iso2_country == "BO":
            filters = ["primary_location.source.country_code:BO", "authorships.institutions.country_code:BO"]
        else:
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
            if iso2_country == "BO":
                w.is_scielo_bolivia = True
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

        hit_cdn_block = False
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
            elif response.status_code == 403:
                hit_cdn_block = True
        except (httpx.HTTPError, ValueError):
            pass

        # When search.scielo.org blocks live requests (HTTP 403 BunnyCDN), pivot directly to SciELO Bolivia OAI-PMH.
        if hit_cdn_block and scielo_code == "bol":
            try:
                oai_works = self.search_oai_pmh(
                    query,
                    limit=limit,
                    year_from=year_from,
                    year_to=year_to,
                )
                if oai_works:
                    return oai_works[:limit]
            except (httpx.HTTPError, ValueError, ET.ParseError):
                pass

        return self._search_openalex_scielo(
            query,
            limit=limit,
            iso2_country=iso2_country,
            year_from=year_from,
            year_to=year_to,
            open_access=open_access,
        )

    def get_work(self, identifier: str, *, collection: str = "bol") -> Work | None:
        cleaned = identifier.strip()
        if not cleaned:
            return None
        cleaned = cleaned.removeprefix("scielo:")
        try:
            response = self._request(
                "GET",
                self.articlemeta_url,
                params={"collection": collection, "code": cleaned, "format": "json"},
            )
            if response.status_code == 200:
                payload = response.json()
                if isinstance(payload, dict):
                    if isinstance(payload.get("article"), dict) or payload.get("v12"):
                        return parse_articlemeta_article(payload)
                    if payload.get("title") or payload.get("code"):
                        return _parse_scielo_doc(payload)
        except (httpx.HTTPError, ValueError):
            return None
        return None
