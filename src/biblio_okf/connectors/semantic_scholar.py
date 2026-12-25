"""Semantic Scholar Academic Graph API connector."""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import quote

from biblio_okf.connectors.base import (
    BibliographicConnector,
    normalize_arxiv_id,
    normalize_doi,
)
from biblio_okf.models import Work

S2_FIELDS = (
    "paperId,externalIds,url,title,abstract,venue,year,publicationDate,"
    "citationCount,influentialCitationCount,referenceCount,"
    "isOpenAccess,openAccessPdf,fieldsOfStudy,authors,tldr"
)


def _parse_s2_paper(item: dict[str, Any]) -> Work:
    paper_id = str(item.get("paperId") or "").strip()
    ext_ids = item.get("externalIds") or {}
    doi = normalize_doi(ext_ids.get("DOI"))
    arxiv_id = normalize_arxiv_id(ext_ids.get("ArXiv"))
    pmid = str(ext_ids.get("PubMed")).strip() if ext_ids.get("PubMed") else None

    authors = [
        str(a.get("name")).strip()
        for a in (item.get("authors") or [])
        if isinstance(a, dict) and a.get("name")
    ]
    tldr = item.get("tldr") or {}
    abstract = item.get("abstract") or (tldr.get("text") if isinstance(tldr, dict) else None)
    oa_pdf = item.get("openAccessPdf") or {}
    oa_url = oa_pdf.get("url") if isinstance(oa_pdf, dict) else None
    is_oa = bool(item.get("isOpenAccess") or oa_url)

    topics = [str(t).strip() for t in (item.get("fieldsOfStudy") or []) if str(t).strip()]
    raw_ids: dict[str, str] = {}
    if paper_id:
        raw_ids["semantic_scholar"] = paper_id
    if doi:
        raw_ids["doi"] = doi
    if arxiv_id:
        raw_ids["arxiv"] = arxiv_id
    if pmid:
        raw_ids["pmid"] = pmid

    year = item.get("year")
    return Work(
        id=f"semantic_scholar:{paper_id or doi or 'unknown'}",
        source="semantic_scholar",
        sources=["semantic_scholar"],
        doi=doi,
        arxiv_id=arxiv_id,
        pmid=pmid,
        title=str(item.get("title") or "").strip(),
        abstract=str(abstract).strip() if abstract else None,
        authors=authors,
        institutions=[],
        countries=[],
        year=int(year) if isinstance(year, int) else None,
        publication_date=item.get("publicationDate"),
        venue=item.get("venue") or None,
        is_open_access=is_oa,
        oa_url=oa_url,
        url=item.get("url"),
        cited_by_count=int(item.get("citationCount") or 0),
        topics=topics,
        language=None,
        work_type="article",
        raw_ids=raw_ids,
        influential_citations=int(item.get("influentialCitationCount") or 0),
        reference_count=int(item.get("referenceCount") or 0),
    )


class SemanticScholarConnector(BibliographicConnector):
    """Connector for the Semantic Scholar Graph v1 API."""

    name = "semantic_scholar"
    base_url = "https://api.semanticscholar.org/graph/v1"

    def _auth_headers(self) -> dict[str, str] | None:
        api_key = (os.environ.get("SEMANTIC_SCHOLAR_API_KEY") or "").strip()
        return {"x-api-key": api_key} if api_key else None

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
        effective_query = query
        if country:
            country_term = "Bolivia" if country.strip().upper() == "BO" else country.strip()
            if country_term.lower() not in query.lower():
                effective_query = f"{query} {country_term}".strip()

        params: dict[str, Any] = {
            "query": effective_query,
            "limit": max(1, min(limit, 100)),
            "fields": S2_FIELDS,
        }
        if year_from is not None or year_to is not None:
            start = str(year_from) if year_from is not None else ""
            end = str(year_to) if year_to is not None else ""
            params["year"] = f"{start}-{end}"
        if open_access:
            params["openAccessPdf"] = ""

        data = self._get_json(
            f"{self.base_url}/paper/search",
            params=params,
            headers=self._auth_headers(),
        )
        items = data.get("data") or []
        return [_parse_s2_paper(item) for item in items[:limit]]

    def get_work(self, identifier: str) -> Work | None:
        cleaned = identifier.strip()
        if not cleaned:
            return None
        cleaned = cleaned.removeprefix("semantic_scholar:")
        url = f"{self.base_url}/paper/{quote(cleaned, safe=':')}"
        response = self._request(
            "GET",
            url,
            params={"fields": S2_FIELDS},
            headers=self._auth_headers(),
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return _parse_s2_paper(response.json())

    def batch_lookup_dois(
        self,
        dois: list[str],
        *,
        batch_size: int = 500,
    ) -> dict[str, Work]:
        """Enrich up to 500 DOIs per single POST /paper/batch call."""
        norm_dois: list[str] = []
        seen: set[str] = set()
        for raw in dois:
            norm = normalize_doi(raw)
            if norm and norm not in seen:
                seen.add(norm)
                norm_dois.append(norm)

        safe_batch = max(1, min(int(batch_size), 500))
        headers = {"Content-Type": "application/json"}
        auth = self._auth_headers()
        if auth:
            headers.update(auth)

        matched: dict[str, Work] = {}
        for idx in range(0, len(norm_dois), safe_batch):
            chunk = norm_dois[idx : idx + safe_batch]
            response = self._request(
                "POST",
                f"{self.base_url}/paper/batch",
                params={"fields": S2_FIELDS},
                headers=headers,
                json_body={"ids": [f"DOI:{d}" for d in chunk]},
            )
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, list):
                continue
            for req_doi, item in zip(chunk, payload):
                if isinstance(item, dict) and item.get("paperId"):
                    work = _parse_s2_paper(item)
                    key = work.doi or req_doi
                    matched[key] = work
        return matched
