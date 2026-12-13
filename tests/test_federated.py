"""Deterministic offline tests for caching, federated deduplication, fallback, and CLI wrappers."""

from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import httpx

from biblio_okf.cache import DiskCache, offline_search_works
from biblio_okf.connectors.base import BibliographicConnector
from biblio_okf.federated import FederatedSearcher, deduplicate_works
from biblio_okf.models import Researcher, Work

REPO_ROOT = Path(__file__).resolve().parent.parent


class _StubConnector(BibliographicConnector):
    def __init__(self, name: str, items: list[Work] | list[Researcher] | None = None, exc: Exception | None = None) -> None:
        super().__init__(client=httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200))))
        self.name = name
        self._items = items or []
        self._exc = exc

    def search(self, query: str, **kwargs):  # type: ignore[override]
        if self._exc is not None:
            raise self._exc
        return list(self._items)

    def get_work(self, identifier: str) -> Work | None:
        if self._exc is not None:
            raise self._exc
        for item in self._items:
            if isinstance(item, Work) and (item.doi == identifier or item.id == identifier):
                return item
        return None


def test_disk_cache_hit_and_ttl_expiry(tmp_path: Path) -> None:
    cache = DiskCache(cache_dir=tmp_path / "biblio_cache", ttl_seconds=60)
    key = {"query": "lithium", "sources": ["openalex"]}
    assert cache.get(key) is None
    cache.set(key, {"query": "lithium", "works": []})
    assert cache.get(key) == {"query": "lithium", "works": []}
    assert cache.clear() == 1
    assert cache.get(key) is None

    expired_cache = DiskCache(cache_dir=tmp_path / "expired", ttl_seconds=-1)
    expired_cache.set(key, {"query": "old"})
    assert expired_cache.get(key) is None


def test_deduplication_and_metadata_merge() -> None:
    w1 = Work(
        id="openalex:W1",
        source="openalex",
        doi="https://doi.org/10.1016/J.HYDROMET.2023.106112",
        openalex_id="W1",
        title="Lithium extraction in Salar de Uyuni",
        abstract="Short abstract.",
        authors=["Carlos Mamani"],
        institutions=["UMSA"],
        countries=["BO"],
        year=2023,
        is_open_access=False,
        cited_by_count=20,
        topics=["Lithium"],
        raw_ids={"openalex": "W1"},
    )
    w2 = Work(
        id="crossref:10.1016/j.hydromet.2023.106112",
        source="crossref",
        doi="10.1016/j.hydromet.2023.106112",
        title="Lithium extraction in Salar de Uyuni",
        abstract="Much longer and more detailed abstract describing hydrogeochemistry in Bolivia.",
        authors=["Carlos Mamani", "Elena Quispe"],
        institutions=["UMSA", "UTF"],
        countries=["BO", "DE"],
        year=2023,
        venue="Hydrometallurgy",
        is_open_access=True,
        oa_url="https://oa.example/uyuni.pdf",
        cited_by_count=64,
        topics=["Hydrogeochemistry"],
        raw_ids={"doi": "10.1016/j.hydromet.2023.106112"},
    )
    w3 = Work(
        id="arxiv:2402.09145",
        source="arxiv",
        arxiv_id="2402.09145v1",
        title="Cosmic rays at Chacaltaya",
        year=2024,
        cited_by_count=3,
    )
    w4 = Work(
        id="semantic_scholar:s2-1",
        source="semantic_scholar",
        arxiv_id="arXiv:2402.09145v2",
        title="Cosmic rays at Chacaltaya",
        year=2024,
        cited_by_count=18,
    )
    w5 = Work(
        id="scielo:S1",
        source="scielo",
        title="Ciencia Abierta en Bolivia!",
        year=2023,
        cited_by_count=5,
    )
    w6 = Work(
        id="openalex:W2",
        source="openalex",
        title="Ciencia abierta en Bolivia",
        year=2023,
        cited_by_count=12,
    )

    deduped = deduplicate_works([w1, w2, w3, w4, w5, w6])
    assert len(deduped) == 3

    uyuni = deduped[0]
    assert uyuni.sources == ["openalex", "crossref"]
    assert uyuni.cited_by_count == 64
    assert "detailed abstract" in (uyuni.abstract or "")
    assert uyuni.is_open_access is True
    assert uyuni.oa_url == "https://oa.example/uyuni.pdf"
    assert set(uyuni.authors) == {"Carlos Mamani", "Elena Quispe"}
    assert set(uyuni.topics) == {"Lithium", "Hydrogeochemistry"}

    chacaltaya = deduped[1]
    assert chacaltaya.sources == ["arxiv", "semantic_scholar"]
    assert chacaltaya.cited_by_count == 18

    ciencia = deduped[2]
    assert ciencia.sources == ["scielo", "openalex"]
    assert ciencia.cited_by_count == 12


def test_federated_search_parallel_and_partial_errors(tmp_path: Path) -> None:
    connectors = {
        "openalex": _StubConnector(
            "openalex",
            items=[Work(id="oa:1", source="openalex", doi="10.1/abc", title="Uyuni Lithium", year=2024, cited_by_count=10)],
        ),
        "crossref": _StubConnector(
            "crossref",
            items=[Work(id="cr:1", source="crossref", doi="10.1/abc", title="Uyuni Lithium", year=2024, cited_by_count=25)],
        ),
        "arxiv": _StubConnector("arxiv", exc=httpx.ConnectError("offline")),
        "orcid": _StubConnector("orcid", items=[Researcher(id="orcid:1", orcid="0000-0001", name="Dr. Bolivia")]),
    }
    searcher = FederatedSearcher(
        connectors=connectors,
        cache=DiskCache(tmp_path / "cache"),
    )
    resp = searcher.search("Uyuni", sources=["openalex", "crossref", "arxiv", "orcid"], limit=10)
    assert resp.cached is False
    assert resp.total_raw == 3
    assert resp.total_deduped == 2
    assert len(resp.works) == 1
    assert resp.works[0].cited_by_count == 25
    assert resp.works[0].sources == ["openalex", "crossref"]
    assert len(resp.researchers) == 1
    assert "arxiv" in resp.errors

    # Second identical call without errors caches; let's test cache hit with non-failing subset
    resp2 = searcher.search("Uyuni", sources=["openalex", "crossref"], limit=10)
    assert resp2.cached is False
    resp3 = searcher.search("Uyuni", sources=["openalex", "crossref"], limit=10)
    assert resp3.cached is True

    # Single source search and get_work
    single_resp = searcher.search_source("openalex", "Uyuni")
    assert single_resp.sources_queried == ["openalex"]
    assert searcher.get_work("10.1/abc", source="crossref") is not None


def test_offline_fallback_and_csv_loading(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    csv_file = data_dir / "bolivia_works.csv"
    with csv_file.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["id", "source", "doi", "title", "authors", "institutions", "countries", "year", "is_open_access", "cited_by_count", "topics"],
        )
        writer.writeheader()
        writer.writerow(
            {
                "id": "local:custom-bo-1",
                "source": "openalex",
                "doi": "10.9999/bolivia.csv.1",
                "title": "Geothermal energy potential in Laguna Colorada, Bolivia",
                "authors": "Ana Quispe; Jorge Arce",
                "institutions": "UMSA",
                "countries": "BO",
                "year": "2024",
                "is_open_access": "true",
                "cited_by_count": "88",
                "topics": "Geothermal;Energy",
            }
        )

    local_works = offline_search_works("Geothermal", data_dir=data_dir)
    assert any(w.id == "local:custom-bo-1" for w in local_works)

    # All connectors fail -> graceful fallback with cached=True
    failing = {
        "openalex": _StubConnector("openalex", exc=httpx.ConnectError("no network")),
        "scielo": _StubConnector("scielo", exc=httpx.ConnectError("no network")),
    }
    searcher = FederatedSearcher(connectors=failing, cache=DiskCache(tmp_path / "c"), data_dir=data_dir)
    resp = searcher.search("Geothermal", sources=["openalex", "scielo"], limit=5)
    assert resp.cached is True
    assert len(resp.works) >= 1
    assert len(resp.errors) == 2

    # Explicit offline mode with ORCID + ensure SEED_WORKS emits zero fabricated DOIs/URLs
    offline_resp = searcher.search("Moraes", sources=["openalex", "orcid"], offline=True, country="BO")
    assert offline_resp.cached is True
    assert len(offline_resp.works) >= 1
    assert len(offline_resp.researchers) >= 1
    assert searcher.get_work("10.9999/bolivia.csv.1", offline=True) is not None

    from biblio_okf.cache import SEED_WORKS

    for seed in SEED_WORKS:
        assert seed.doi is None
        assert seed.openalex_id is None
        assert seed.arxiv_id is None
        assert seed.oa_url is None
        assert seed.url is None


def test_cli_wrappers_subprocess_and_provenance(tmp_path: Path) -> None:
    prov_file = tmp_path / "provenance.jsonl"
    stripped_env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": str(tmp_path),
        "OKF_PROVENANCE_OUT": str(prov_file),
    }

    # Test federated wrapper in JSON mode with stripped PYTHONPATH
    res_fed = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/run_federated.py"),
            "--query",
            "lithium",
            "--sources",
            "openalex,arxiv,scielo",
            "--country",
            "BO",
            "--limit",
            "3",
            "--offline",
        ],
        env=stripped_env,
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(res_fed.stdout)
    assert payload["cached"] is True
    assert payload["total_deduped"] >= 1
    assert payload["works"]

    # Test BibTeX output
    res_bib = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/run_openalex.py"),
            "--query",
            "Uyuni",
            "--format",
            "bibtex",
            "--offline",
        ],
        env=stripped_env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "@article{" in res_bib.stdout

    # Test OKF markdown output (--format okf alias)
    res_okf = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/run_scielo.py"),
            "--query",
            "Bolivia",
            "--format",
            "okf",
            "--offline",
        ],
        env=stripped_env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "type: Reference" in res_okf.stdout
    assert "TLP:CLEAR" in res_okf.stdout
    assert "x-odkn:" in res_okf.stdout

    # Test ODKN markdown output (--format odkn)
    res_odkn = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/run_openalex.py"),
            "--query",
            "Uyuni",
            "--format",
            "odkn",
            "--offline",
        ],
        env=stripped_env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "type: Reference" in res_odkn.stdout
    assert "TLP:CLEAR" in res_odkn.stdout
    assert "x-odkn:" in res_odkn.stdout

    # Test ORCID wrapper with boolean value form (JSON) and --format odkn
    res_orcid = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/run_orcid.py"),
            "--query",
            "Moraes",
            "--country",
            "BO",
            "--offline",
            "true",
        ],
        env=stripped_env,
        capture_output=True,
        text=True,
        check=True,
    )
    orcid_json = json.loads(res_orcid.stdout)
    assert len(orcid_json["researchers"]) >= 1

    res_orcid_odkn = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/run_orcid.py"),
            "--query",
            "Moraes",
            "--country",
            "BO",
            "--format",
            "odkn",
            "--offline",
            "true",
        ],
        env=stripped_env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "type: Reference" in res_orcid_odkn.stdout
    assert "TLP:CLEAR" in res_orcid_odkn.stdout
    assert "[^orcid]" in res_orcid_odkn.stdout

    # Verify JSONL provenance events were appended cleanly
    lines = prov_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 6
    events = [json.loads(line) for line in lines]
    assert events[0]["tool"] == "run_federated"
    assert events[1]["tool"] == "run_openalex"
    assert events[2]["tool"] == "run_scielo"
    assert events[3]["tool"] == "run_openalex"
    assert events[4]["tool"] == "run_orcid"
    assert events[5]["tool"] == "run_orcid"
