"""Federated parallel bibliographic search, deduplication, and metadata merging."""

from __future__ import annotations

import logging
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from copy import deepcopy
from pathlib import Path
from typing import Any

import httpx

from biblio_okf.cache import (
    DEFAULT_CACHE_DIR,
    DiskCache,
    offline_search_researchers,
    offline_search_works,
)
from biblio_okf.connectors.arxiv import ArxivConnector
from biblio_okf.connectors.base import (
    BibliographicConnector,
    normalize_arxiv_id,
    normalize_doi,
)
from biblio_okf.connectors.crossref import CrossrefConnector
from biblio_okf.connectors.europepmc import EuropePMCConnector
from biblio_okf.connectors.openalex import OpenAlexConnector
from biblio_okf.connectors.orcid import ORCIDConnector
from biblio_okf.connectors.scielo import SciELOConnector
from biblio_okf.connectors.semantic_scholar import SemanticScholarConnector
from biblio_okf.models import Researcher, SearchResponse, Work, utc_now_iso

logger = logging.getLogger(__name__)

WORK_SOURCES: tuple[str, ...] = (
    "openalex",
    "arxiv",
    "crossref",
    "semantic_scholar",
    "europepmc",
    "scielo",
)
RESEARCHER_SOURCES: tuple[str, ...] = ("orcid",)
ALL_SOURCES: tuple[str, ...] = WORK_SOURCES + RESEARCHER_SOURCES


def normalize_title(title: str | None) -> str:
    """Normalize a work title to lowercase alphanumeric tokens for deduplication."""
    if not title:
        return ""
    cleaned = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
    return re.sub(r"\s+", " ", cleaned)


def _merge_unique_lists(existing: list[str], incoming: list[str]) -> list[str]:
    seen = {item.lower(): item for item in existing}
    merged = list(existing)
    for item in incoming:
        val = item.strip()
        if val and val.lower() not in seen:
            seen[val.lower()] = val
            merged.append(val)
    return merged


def merge_works(existing: Work, incoming: Work) -> Work:
    """Merge metadata from an incoming duplicate Work into the canonical Work."""
    existing.sources = _merge_unique_lists(existing.sources, incoming.sources or [incoming.source])

    if not existing.doi and incoming.doi:
        existing.doi = normalize_doi(incoming.doi)
    if not existing.arxiv_id and incoming.arxiv_id:
        existing.arxiv_id = normalize_arxiv_id(incoming.arxiv_id)
    if not existing.openalex_id and incoming.openalex_id:
        existing.openalex_id = incoming.openalex_id
    if not existing.pmid and incoming.pmid:
        existing.pmid = incoming.pmid

    if len(incoming.title or "") > len(existing.title or ""):
        existing.title = incoming.title

    if incoming.abstract and (
        not existing.abstract or len(incoming.abstract) > len(existing.abstract)
    ):
        existing.abstract = incoming.abstract

    existing.authors = _merge_unique_lists(existing.authors, incoming.authors)
    existing.institutions = _merge_unique_lists(existing.institutions, incoming.institutions)
    existing.countries = _merge_unique_lists(
        [c.upper() for c in existing.countries],
        [c.upper() for c in incoming.countries],
    )
    existing.topics = _merge_unique_lists(existing.topics, incoming.topics)

    if not existing.year and incoming.year:
        existing.year = incoming.year
    if not existing.publication_date and incoming.publication_date:
        existing.publication_date = incoming.publication_date
    if not existing.venue and incoming.venue:
        existing.venue = incoming.venue
    if not existing.language and incoming.language:
        existing.language = incoming.language
    if not existing.work_type and incoming.work_type:
        existing.work_type = incoming.work_type

    existing.is_open_access = existing.is_open_access or incoming.is_open_access
    if not existing.oa_url and incoming.oa_url:
        existing.oa_url = incoming.oa_url
    if not existing.url and incoming.url:
        existing.url = incoming.url

    if (not existing.oa_status or existing.oa_status == "closed") and incoming.oa_status:
        existing.oa_status = incoming.oa_status
    if not existing.primary_institution_id and incoming.primary_institution_id:
        existing.primary_institution_id = incoming.primary_institution_id
    if not existing.primary_ror_id and incoming.primary_ror_id:
        existing.primary_ror_id = incoming.primary_ror_id
    if not existing.codigo_ine_dep and incoming.codigo_ine_dep:
        existing.codigo_ine_dep = incoming.codigo_ine_dep
    if not existing.field_id and incoming.field_id:
        existing.field_id = incoming.field_id
    if not existing.field_name and incoming.field_name:
        existing.field_name = incoming.field_name
    existing.is_scielo_bolivia = existing.is_scielo_bolivia or incoming.is_scielo_bolivia
    if not existing.pmcid and incoming.pmcid:
        existing.pmcid = incoming.pmcid
    existing.funder_names = _merge_unique_lists(existing.funder_names, incoming.funder_names)
    if not existing.license and incoming.license:
        existing.license = incoming.license
    if not existing.publisher and incoming.publisher:
        existing.publisher = incoming.publisher
    existing.orcid_count = max(existing.orcid_count, incoming.orcid_count)
    existing.influential_citations = max(
        existing.influential_citations,
        incoming.influential_citations,
    )
    existing.reference_count = max(existing.reference_count, incoming.reference_count)

    existing.cited_by_count = max(existing.cited_by_count, incoming.cited_by_count)
    existing.raw_ids.update(incoming.raw_ids)
    return existing


def deduplicate_works(works: list[Work]) -> list[Work]:
    """Deduplicate works deterministically by DOI -> arXiv ID -> PMID -> normalized title+year."""
    canonical_list: list[Work] = []
    doi_index: dict[str, Work] = {}
    arxiv_index: dict[str, Work] = {}
    pmid_index: dict[str, Work] = {}
    title_year_index: dict[str, Work] = {}

    for raw_work in works:
        work = deepcopy(raw_work)
        work.doi = normalize_doi(work.doi)
        work.arxiv_id = normalize_arxiv_id(work.arxiv_id)

        norm_title = normalize_title(work.title)
        ty_key = f"{norm_title}|{work.year or ''}" if norm_title else ""

        match: Work | None = None
        if work.doi and work.doi in doi_index:
            match = doi_index[work.doi]
        elif work.arxiv_id and work.arxiv_id in arxiv_index:
            match = arxiv_index[work.arxiv_id]
        elif work.pmid and work.pmid in pmid_index:
            match = pmid_index[work.pmid]
        elif ty_key and ty_key in title_year_index:
            match = title_year_index[ty_key]

        if match is not None:
            merged = merge_works(match, work)
        else:
            merged = work
            canonical_list.append(merged)

        if merged.doi:
            doi_index[merged.doi] = merged
        if merged.arxiv_id:
            arxiv_index[merged.arxiv_id] = merged
        if merged.pmid:
            pmid_index[merged.pmid] = merged
        merged_title = normalize_title(merged.title)
        if merged_title:
            title_year_index[f"{merged_title}|{merged.year or ''}"] = merged

    return canonical_list


def _relevance_score(work: Work, query: str) -> tuple[int, int, int]:
    q = query.strip().lower()
    tokens = [tok for tok in re.split(r"\W+", q) if len(tok) >= 2]
    title_lower = (work.title or "").lower()
    abstract_lower = (work.abstract or "").lower()
    title_hits = sum(1 for t in tokens if t in title_lower)
    body_hits = sum(1 for t in tokens if t in abstract_lower)
    return (title_hits * 3 + body_hits, len(work.sources), work.cited_by_count)


def _deserialize_response(payload: dict[str, Any], *, cached: bool = True) -> SearchResponse:
    works = [Work(**w) for w in payload.get("works", [])]
    researchers = [Researcher(**r) for r in payload.get("researchers", [])]
    return SearchResponse(
        query=payload.get("query", ""),
        sources_queried=list(payload.get("sources_queried", [])),
        total_raw=int(payload.get("total_raw", len(works))),
        total_deduped=int(payload.get("total_deduped", len(works))),
        works=works,
        researchers=researchers,
        errors=dict(payload.get("errors", {})),
        cached=cached,
        generated_at=payload.get("generated_at", utc_now_iso()),
    )


class FederatedSearcher:
    """Parallel federated searcher across all 7 bibliographic connectors."""

    def __init__(
        self,
        *,
        connectors: dict[str, BibliographicConnector] | None = None,
        cache: DiskCache | None = None,
        data_dir: Path | None = None,
        max_workers: int = 7,
    ) -> None:
        self.cache = cache or DiskCache(DEFAULT_CACHE_DIR)
        self.data_dir = data_dir
        self.max_workers = max_workers
        if connectors is not None:
            self.connectors = dict(connectors)
        else:
            self.connectors = {
                "openalex": OpenAlexConnector(),
                "arxiv": ArxivConnector(),
                "crossref": CrossrefConnector(),
                "semantic_scholar": SemanticScholarConnector(),
                "europepmc": EuropePMCConnector(),
                "scielo": SciELOConnector(),
                "orcid": ORCIDConnector(),
            }

    def close(self) -> None:
        for conn in self.connectors.values():
            conn.close()

    def _normalize_sources(self, sources: list[str] | None) -> list[str]:
        if not sources:
            return list(WORK_SOURCES)
        cleaned: list[str] = []
        for s in sources:
            key = s.strip().lower().replace("-", "_")
            if key and key not in cleaned:
                cleaned.append(key)
        return cleaned

    def search(
        self,
        query: str,
        *,
        sources: list[str] | None = None,
        limit: int = 10,
        country: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        open_access: bool = False,
        offline: bool = False,
        use_cache: bool = True,
    ) -> SearchResponse:
        target_sources = self._normalize_sources(sources)

        if offline:
            return self._offline_response(
                query,
                target_sources=target_sources,
                limit=limit,
                country=country,
                year_from=year_from,
                year_to=year_to,
                open_access=open_access,
            )

        cache_key = {
            "query": query.strip().lower(),
            "sources": target_sources,
            "limit": limit,
            "country": country.strip().upper() if country else None,
            "year_from": year_from,
            "year_to": year_to,
            "open_access": open_access,
        }
        if use_cache:
            cached_payload = self.cache.get(cache_key)
            if cached_payload is not None:
                return _deserialize_response(cached_payload, cached=True)

        raw_works: list[Work] = []
        researchers: list[Researcher] = []
        errors: dict[str, str] = {}

        valid_sources = []
        for src in target_sources:
            if src not in self.connectors:
                errors[src] = f"Unknown source '{src}'"
            else:
                valid_sources.append(src)

        if valid_sources:
            works_by_src: dict[str, list[Work]] = {}
            researchers_by_src: dict[str, list[Researcher]] = {}
            with ThreadPoolExecutor(max_workers=min(self.max_workers, len(valid_sources))) as pool:
                futures = {
                    pool.submit(
                        self.connectors[src].search,
                        query,
                        limit=limit,
                        country=country,
                        year_from=year_from,
                        year_to=year_to,
                        open_access=open_access,
                    ): src
                    for src in valid_sources
                }
                for future in as_completed(futures):
                    src = futures[future]
                    try:
                        items = future.result()
                        src_works: list[Work] = []
                        src_researchers: list[Researcher] = []
                        for item in items:
                            if isinstance(item, Researcher):
                                src_researchers.append(item)
                            elif isinstance(item, Work):
                                src_works.append(item)
                        works_by_src[src] = src_works
                        researchers_by_src[src] = src_researchers
                    except (httpx.HTTPError, ValueError, RuntimeError, OSError, KeyError, TypeError) as exc:
                        errors[src] = str(exc)

            # Flatten in deterministic source order so deduplication and work.sources are reproducible.
            for src in valid_sources:
                raw_works.extend(works_by_src.get(src, ()))
                researchers.extend(researchers_by_src.get(src, ()))

        # Graceful offline fallback if all queried live connectors failed (OE5)
        if not raw_works and not researchers and errors and len(errors) >= len(valid_sources):
            fallback = self._offline_response(
                query,
                target_sources=target_sources,
                limit=limit,
                country=country,
                year_from=year_from,
                year_to=year_to,
                open_access=open_access,
            )
            fallback.errors = errors
            return fallback

        deduped = deduplicate_works(raw_works)
        deduped.sort(key=lambda w: _relevance_score(w, query), reverse=True)
        sliced_works = deduped[:limit]
        sliced_researchers = researchers[:limit]

        response = SearchResponse(
            query=query,
            sources_queried=target_sources,
            total_raw=len(raw_works) + len(researchers),
            total_deduped=len(deduped) + len(researchers),
            works=sliced_works,
            researchers=sliced_researchers,
            errors=errors,
            cached=False,
        )
        if use_cache and not errors:
            self.cache.set(cache_key, response.to_dict())
        return response

    def _offline_response(
        self,
        query: str,
        *,
        target_sources: list[str],
        limit: int,
        country: str | None,
        year_from: int | None,
        year_to: int | None,
        open_access: bool,
    ) -> SearchResponse:
        work_srcs = [s for s in target_sources if s != "orcid"]
        want_orcid = "orcid" in target_sources

        raw_works: list[Work] = []
        if work_srcs:
            if len(work_srcs) == 1:
                raw_works = offline_search_works(
                    query,
                    limit=limit,
                    country=country,
                    year_from=year_from,
                    year_to=year_to,
                    open_access=open_access,
                    source=work_srcs[0],
                    data_dir=self.data_dir,
                )
            else:
                all_local = offline_search_works(
                    query,
                    limit=limit * 3,
                    country=country,
                    year_from=year_from,
                    year_to=year_to,
                    open_access=open_access,
                    data_dir=self.data_dir,
                )
                src_set = set(work_srcs)
                filtered = [w for w in all_local if w.source in src_set or any(s in src_set for s in w.sources)]
                raw_works = filtered if filtered else all_local

        researchers = (
            offline_search_researchers(query, limit=limit, country=country) if want_orcid else []
        )
        deduped = deduplicate_works(raw_works)
        deduped.sort(key=lambda w: _relevance_score(w, query), reverse=True)
        return SearchResponse(
            query=query,
            sources_queried=target_sources,
            total_raw=len(raw_works) + len(researchers),
            total_deduped=len(deduped) + len(researchers),
            works=deduped[:limit],
            researchers=researchers[:limit],
            errors={},
            cached=True,
        )

    def search_source(
        self,
        source: str,
        query: str,
        *,
        limit: int = 10,
        country: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        open_access: bool = False,
        offline: bool = False,
        use_cache: bool = True,
    ) -> SearchResponse:
        """Search a single named bibliographic source."""
        return self.search(
            query,
            sources=[source],
            limit=limit,
            country=country,
            year_from=year_from,
            year_to=year_to,
            open_access=open_access,
            offline=offline,
            use_cache=use_cache,
        )

    def get_work(
        self,
        identifier: str,
        *,
        source: str | None = None,
        offline: bool = False,
    ) -> Work | None:
        """Fetch a single work by DOI, arXiv ID, OpenAlex ID, or PMID."""
        cleaned = identifier.strip()
        if not cleaned:
            return None

        if offline:
            norm_doi = normalize_doi(cleaned)
            norm_arxiv = normalize_arxiv_id(cleaned)
            for work in offline_search_works("*", limit=200, data_dir=self.data_dir):
                if work.id == cleaned:
                    return work
                if norm_doi and work.doi and normalize_doi(work.doi) == norm_doi:
                    return work
                if norm_arxiv and work.arxiv_id and normalize_arxiv_id(work.arxiv_id) == norm_arxiv:
                    return work
                if work.openalex_id and work.openalex_id == cleaned:
                    return work
                if work.pmid and work.pmid == cleaned:
                    return work
            return None

        candidates: list[str]
        if source:
            candidates = [source.strip().lower().replace("-", "_")]
        elif re.match(r"^(arXiv:)?\d{4}\.\d{4,5}(v\d+)?$", cleaned, re.IGNORECASE) or "arxiv.org/" in cleaned:
            candidates = ["arxiv", "semantic_scholar", "openalex"]
        elif cleaned.upper().startswith("W") and cleaned[1:].isdigit():
            candidates = ["openalex"]
        elif "10." in cleaned or cleaned.lower().startswith("doi:"):
            candidates = ["crossref", "openalex", "semantic_scholar", "europepmc"]
        elif cleaned.isdigit() or cleaned.upper().startswith("PMC"):
            candidates = ["europepmc", "openalex"]
        else:
            candidates = ["openalex", "crossref", "semantic_scholar"]

        for src in candidates:
            conn = self.connectors.get(src)
            if conn is None:
                continue
            try:
                work = conn.get_work(cleaned)
                if work is not None:
                    return work
            except (httpx.HTTPError, ValueError, RuntimeError, OSError, KeyError, TypeError) as exc:
                logger.debug("get_work failed on %s for %s: %s", src, cleaned, exc)
        return None


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for biblio-okf console script."""
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Federated bibliographic search (biblio-okf)")
    parser.add_argument("--query", "-q", required=True, help="Search query")
    parser.add_argument("--sources", default=",".join(WORK_SOURCES), help="Comma-separated sources")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--country", default=None)
    parser.add_argument("--year-from", type=int, default=None)
    parser.add_argument("--year-to", type=int, default=None)
    parser.add_argument("--open-access", action="store_true")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument(
        "--format",
        choices=["json", "bibtex", "okf", "odkn"],
        default="json",
    )
    args = parser.parse_args(argv)

    searcher = FederatedSearcher()
    try:
        src_list = [s.strip() for s in args.sources.split(",") if s.strip()]
        resp = searcher.search(
            args.query,
            sources=src_list,
            limit=args.limit,
            country=args.country,
            year_from=args.year_from,
            year_to=args.year_to,
            open_access=args.open_access,
            offline=args.offline,
        )
    finally:
        searcher.close()

    if args.format == "bibtex":
        print("\n\n".join(w.to_bibtex() for w in resp.works))
    elif args.format in {"okf", "odkn"}:
        print("\n\n".join(w.to_okf_markdown() for w in resp.works))
    else:
        print(json.dumps(resp.to_dict(), ensure_ascii=False, indent=2))
    return 0
