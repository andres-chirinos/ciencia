"""Deterministic offline unit tests for security guards, models, and all 7 connectors."""

from __future__ import annotations

import httpx
import pytest
import yaml

from biblio_okf.connectors.arxiv import ArxivConnector
from biblio_okf.connectors.base import (
    USER_AGENT,
    normalize_arxiv_id,
    normalize_doi,
    parse_xml_safe,
    validate_http_url,
)
from biblio_okf.connectors.crossref import CrossrefConnector
from biblio_okf.connectors.europepmc import EuropePMCConnector
from biblio_okf.connectors.openalex import OpenAlexConnector, reconstruct_abstract
from biblio_okf.connectors.orcid import ORCIDConnector
from biblio_okf.connectors.scielo import SciELOConnector
from biblio_okf.connectors.semantic_scholar import SemanticScholarConnector
from biblio_okf.models import Researcher, SearchResponse, Work


def test_validate_http_url_accepts_http_and_https() -> None:
    assert validate_http_url("https://api.openalex.org/works") == "https://api.openalex.org/works"
    assert validate_http_url("  http://www.scielo.org.bo/  ") == "http://www.scielo.org.bo/"


@pytest.mark.parametrize(
    "bad_url",
    [
        "",
        "   ",
        "file:///etc/passwd",
        "ftp://example.org/data.xml",
        "javascript:alert(1)",
        "gopher://127.0.0.1:70/1",
        "https:///missing-host",
        "https://example.org/bad\nheader",
    ],
)
def test_validate_http_url_rejects_unsafe_urls(bad_url: str) -> None:
    with pytest.raises(ValueError):
        validate_http_url(bad_url)


def test_parse_xml_safe_rejects_xxe() -> None:
    xxe_doctype = '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><root>&xxe;</root>'
    with pytest.raises(ValueError, match="Unsafe XML"):
        parse_xml_safe(xxe_doctype)

    xxe_entity = "<!entity test 'val'><root/>"
    with pytest.raises(ValueError, match="Unsafe XML"):
        parse_xml_safe(xxe_entity)

    root = parse_xml_safe("<feed><title>OK</title></feed>")
    assert root.findtext("title") == "OK"


def test_id_normalization_and_reconstruct_abstract() -> None:
    assert normalize_doi("https://doi.org/10.1016/J.HYDROMET.2023.1") == "10.1016/j.hydromet.2023.1"
    assert normalize_doi("http://dx.doi.org/10.1016/J.TEST.2024") == "10.1016/j.test.2024"
    assert normalize_arxiv_id("https://arxiv.org/abs/2402.09145v2") == "2402.09145"
    assert normalize_arxiv_id("arXiv:2501.04410v1") == "2501.04410"

    inv = {"Lithium": [0], "in": [1], "Bolivia": [2, 5], "and": [3], "Andes": [4]}
    assert reconstruct_abstract(inv) == "Lithium in Bolivia and Andes Bolivia"
    assert reconstruct_abstract(None) is None
    assert reconstruct_abstract({}) is None


def test_work_model_serialization_bibtex_and_okf_markdown() -> None:
    work = Work(
        id="openalex:W1",
        source="openalex",
        doi="10.1234/bolivia.2024",
        title="Andean Open Science in Bolivia",
        abstract="Study of open access repositories.",
        authors=["Mónica Moraes", "Carlos Mamani"],
        institutions=["UMSA"],
        countries=["BO"],
        year=2024,
        venue="Revista Boliviana",
        is_open_access=True,
        oa_url="https://example.org/paper.pdf",
        cited_by_count=12,
        topics=["Open Science"],
    )
    as_dict = work.to_dict()
    assert as_dict["sources"] == ["openalex"]
    assert as_dict["cited_by_count"] == 12

    bib = work.to_bibtex()
    assert "@article{" in bib
    assert "doi = {10.1234/bolivia.2024}" in bib
    assert "Mónica Moraes and Carlos Mamani" in bib

    md = work.to_okf_markdown()
    md_odkn = work.to_odkn_markdown()
    parts = md.split("---\n", 2)
    fm = yaml.safe_load(parts[1])
    body = parts[2]
    assert fm["type"] == "Reference"
    assert "TLP:CLEAR" in fm["tags"]
    assert "scholarly-article" in fm["tags"]
    assert fm["status"] == "stable"
    assert fm["generated"]["by"] == "biblio-okf/0.1.0"
    assert fm["x-odkn"]["labels"]["pref_label"] == work.title
    relations = fm["x-odkn"]["relations"]
    assert any(r["ref"] == "wd:Q591041" for r in relations)
    assert any(r["ref"] == "wd:Q232932" for r in relations)
    assert any(r["predicate"] == "skos:exactMatch" and r["ref"] == "https://doi.org/10.1234/bolivia.2024" for r in relations)
    assert fm["x-biblio"]["doi"] == "10.1234/bolivia.2024"
    for src in fm["sources"]:
        assert f"[^{src['id']}]" in body
    assert "<!--" not in md
    assert "```bibtex" in md
    assert "type: Reference" in md_odkn
    assert "TLP:CLEAR" in md_odkn

    resp = SearchResponse(query="bolivia", sources_queried=["openalex"], works=[work], researchers=[
        Researcher(id="orcid:0000-0001-0000-0001", orcid="0000-0001-0000-0001", name="Test")
    ])
    d = resp.to_dict()
    assert len(d["works"]) == 1
    assert len(d["researchers"]) == 1


def test_retry_backoff_on_429_and_503(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENALEX_MAILTO", "test@umsa.bo")
    attempts = {"count": 0}
    sleeps: list[float] = []

    def handler(request: httpx.Request) -> httpx.Response:
        attempts["count"] += 1
        assert request.headers["User-Agent"] == USER_AGENT
        assert request.url.params.get("mailto") == "test@umsa.bo"
        if attempts["count"] == 1:
            return httpx.Response(429, headers={"Retry-After": "1"})
        if attempts["count"] == 2:
            return httpx.Response(503)
        return httpx.Response(200, json={"results": []})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    conn = OpenAlexConnector(client=client, max_retries=2, backoff_factor=0.1, sleep_fn=sleeps.append)
    works = conn.search("lithium", country="BO", year_from=2020, year_to=2025, open_access=True)
    assert works == []
    assert attempts["count"] == 3
    assert sleeps == [1.0, 0.2]


def test_openalex_connector_search_and_get_work() -> None:
    sample_work = {
        "id": "https://openalex.org/W4312001001",
        "doi": "https://doi.org/10.1016/j.hydromet.2023.106112",
        "title": "Lithium brines in Salar de Uyuni",
        "publication_year": 2023,
        "publication_date": "2023-06-15",
        "cited_by_count": 44,
        "language": "en",
        "type": "article",
        "abstract_inverted_index": {"Uyuni": [0], "lithium": [1], "brine": [2]},
        "open_access": {"is_oa": True, "oa_url": "https://oa.example/uyuni.pdf"},
        "primary_location": {"source": {"display_name": "Hydrometallurgy"}, "landing_page_url": "https://hydromet.example/1"},
        "authorships": [
            {
                "author": {"display_name": "Carlos Mamani"},
                "institutions": [{"display_name": "UMSA", "country_code": "BO"}],
                "countries": ["BO"],
            }
        ],
        "topics": [{"display_name": "Lithium"}],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/works":
            assert "authorships.institutions.country_code:BO" in request.url.params["filter"]
            assert "is_oa:true" in request.url.params["filter"]
            return httpx.Response(200, json={"results": [sample_work]})
        if request.url.path.endswith("W4312001001"):
            return httpx.Response(200, json=sample_work)
        return httpx.Response(404)

    conn = OpenAlexConnector(client=httpx.Client(transport=httpx.MockTransport(handler)))
    res = conn.search("lithium", country="BO", open_access=True)
    assert len(res) == 1
    assert res[0].openalex_id == "W4312001001"
    assert res[0].abstract == "Uyuni lithium brine"
    assert res[0].countries == ["BO"]
    assert res[0].institutions == ["UMSA"]
    assert res[0].is_open_access is True

    single = conn.get_work("W4312001001")
    assert single is not None and single.doi == "10.1016/j.hydromet.2023.106112"
    assert single.url == "https://hydromet.example/1"

    # When primary_location lacks landing_page_url, OpenAlex url must be canonical https://openalex.org/W...
    no_landing = dict(sample_work, id="https://api.openalex.org/works/W4312001001", primary_location={})
    conn_canon = OpenAlexConnector(
        client=httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, json=no_landing)))
    )
    canon_work = conn_canon.get_work("W4312001001")
    assert canon_work is not None
    assert canon_work.openalex_id == "W4312001001"
    assert canon_work.url == "https://openalex.org/W4312001001"
    assert "/works/" not in (canon_work.url or "")
    assert conn.get_work("W999999") is None


def test_arxiv_connector_atom_and_get_work() -> None:
    atom_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
      <entry>
        <id>http://arxiv.org/abs/2402.09145v1</id>
        <published>2024-02-14T12:00:00Z</published>
        <title>Cosmic rays at Mount Chacaltaya</title>
        <summary>High altitude cosmic ray measurements in Bolivia.</summary>
        <author>
          <name>Diego Condori</name>
          <arxiv:affiliation>UMSA La Paz</arxiv:affiliation>
        </author>
        <arxiv:doi>10.1103/PhysRevD.109.082004</arxiv:doi>
        <link rel="alternate" href="https://arxiv.org/abs/2402.09145v1" type="text/html"/>
        <link title="pdf" href="https://arxiv.org/pdf/2402.09145v1.pdf" rel="related" type="application/pdf"/>
        <category term="astro-ph.HE"/>
      </entry>
    </feed>"""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text=atom_xml)

    conn = ArxivConnector(client=httpx.Client(transport=httpx.MockTransport(handler)))
    works = conn.search("cosmic rays", country="BO", year_from=2023, year_to=2025)
    assert len(works) == 1
    w = works[0]
    assert w.arxiv_id == "2402.09145"
    assert w.doi == "10.1103/physrevd.109.082004"
    assert w.oa_url == "https://arxiv.org/pdf/2402.09145v1.pdf"
    assert w.institutions == ["UMSA La Paz"]
    assert w.topics == ["astro-ph.HE"]

    single = conn.get_work("2402.09145")
    assert single is not None and single.year == 2024


def test_crossref_connector(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CROSSREF_MAILTO", "cr@umsa.bo")
    item = {
        "DOI": "10.1007/s10531-021-02288-3",
        "title": ["Endemic flora in Madidi, Bolivia"],
        "abstract": "<jats:p>Vascular plant <jats:italic>endemism</jats:italic> study.</jats:p>",
        "author": [{"given": "Mónica", "family": "Moraes", "affiliation": [{"name": "Herbario Nacional de Bolivia"}]}],
        "container-title": ["Biodiversity and Conservation"],
        "license": [{"URL": "https://creativecommons.org/licenses/by/4.0/"}],
        "is-referenced-by-count": 53,
        "published-print": {"date-parts": [[2021, 8, 20]]},
        "subject": ["Ecology"],
        "type": "journal-article",
        "URL": "https://doi.org/10.1007/s10531-021-02288-3",
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params.get("mailto") == "cr@umsa.bo"
        if request.url.path == "/works":
            return httpx.Response(200, json={"message": {"items": [item]}})
        return httpx.Response(200, json={"message": item})

    conn = CrossrefConnector(client=httpx.Client(transport=httpx.MockTransport(handler)))
    works = conn.search("Madidi", country="BO", year_from=2020)
    assert len(works) == 1
    assert works[0].abstract == "Vascular plant endemism study."
    assert works[0].is_open_access is True
    assert works[0].cited_by_count == 53
    assert works[0].publication_date == "2021-08-20"
    assert conn.get_work("10.1007/s10531-021-02288-3") is not None


def test_semantic_scholar_connector(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SEMANTIC_SCHOLAR_API_KEY", "secret-s2-key")
    paper = {
        "paperId": "9a7c3d2e1b4f5001",
        "externalIds": {"DOI": "10.1109/TGRS.2023.3310492", "ArXiv": "2309.11201"},
        "url": "https://www.semanticscholar.org/paper/9a7c3d2e1b4f5001",
        "title": "Andean glacier retreat in Bolivia",
        "abstract": None,
        "tldr": {"text": "Deep learning maps Cordillera Real glacier retreat."},
        "venue": "IEEE TGRS",
        "year": 2023,
        "publicationDate": "2023-10-04",
        "citationCount": 35,
        "isOpenAccess": True,
        "openAccessPdf": {"url": "https://arxiv.org/pdf/2309.11201.pdf"},
        "fieldsOfStudy": ["Computer Science", "Environmental Science"],
        "authors": [{"name": "Álvaro Flores"}],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers.get("x-api-key") == "secret-s2-key"
        if request.url.path.endswith("/paper/search"):
            return httpx.Response(200, json={"data": [paper]})
        return httpx.Response(200, json=paper)

    conn = SemanticScholarConnector(client=httpx.Client(transport=httpx.MockTransport(handler)))
    works = conn.search("glacier", country="BO", open_access=True)
    assert len(works) == 1
    assert works[0].abstract == "Deep learning maps Cordillera Real glacier retreat."
    assert works[0].arxiv_id == "2309.11201"
    assert works[0].oa_url == "https://arxiv.org/pdf/2309.11201.pdf"
    assert conn.get_work("9a7c3d2e1b4f5001") is not None


def test_europepmc_connector() -> None:
    payload = {
        "resultList": {
            "result": [
                {
                    "id": "37890123",
                    "pmid": "37890123",
                    "pmcid": "PMC10500123",
                    "doi": "10.1371/journal.pntd.0011420",
                    "title": "High-altitude physiology in La Paz",
                    "abstractText": "Hypoxia study at IBBA.",
                    "authorList": {"author": [{"fullName": "María Rojas", "affiliation": "IBBA La Paz"}]},
                    "journalInfo": {"journal": {"title": "PLOS NTD"}},
                    "pubYear": "2023",
                    "firstPublicationDate": "2023-09-12",
                    "isOpenAccess": "Y",
                    "fullTextUrlList": {
                        "fullTextUrl": [{"url": "https://epmc.example/pdf", "availabilityCode": "OA", "documentStyle": "pdf"}]
                    },
                    "citedByCount": 41,
                }
            ]
        }
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload)

    conn = EuropePMCConnector(client=httpx.Client(transport=httpx.MockTransport(handler)))
    works = conn.search("altitude", country="BO", open_access=True)
    assert len(works) == 1
    assert works[0].pmid == "37890123"
    assert works[0].raw_ids["pmcid"] == "PMC10500123"
    assert works[0].is_open_access is True
    assert works[0].oa_url == "https://epmc.example/pdf"


def test_scielo_primary_and_openalex_fallback() -> None:
    scielo_json = {
        "response": {
            "docs": [
                {
                    "id": "S2071-081X2022000200045",
                    "doi": "10.35319/lajed.202237481",
                    "ti": ["Deforestación amazónica en Bolivia"],
                    "ab": ["Evaluación en Santa Cruz y Beni."],
                    "au": ["Lucía Justiniano"],
                    "in": ["bol"],
                    "da": "2022",
                    "ta": "Revista Lajed",
                    "fulltext_pdf": "http://www.scielo.org.bo/pdf/rlde/1.pdf",
                }
            ]
        }
    }

    def primary_handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params.get("filter[in][]") == "bol"
        return httpx.Response(200, json=scielo_json)

    conn_primary = SciELOConnector(client=httpx.Client(transport=httpx.MockTransport(primary_handler)))
    works = conn_primary.search("amazonia", country="BO")
    assert len(works) == 1
    assert works[0].source == "scielo"
    assert works[0].countries == ["BOL"]

    def fallback_handler(request: httpx.Request) -> httpx.Response:
        if "search.scielo.org" in str(request.url):
            return httpx.Response(503)
        assert "api.openalex.org" in str(request.url)
        assert "authorships.institutions.country_code:BO" in request.url.params["filter"]
        return httpx.Response(
            200,
            json={
                "results": [
                    {
                        "id": "https://openalex.org/W777",
                        "title": "Ciencia abierta en Bolivia",
                        "publication_year": 2023,
                        "open_access": {"is_oa": True},
                        "authorships": [{"author": {"display_name": "V. Paredes"}, "institutions": [{"display_name": "UMSA", "country_code": "BO"}]}],
                    }
                ]
            },
        )

    conn_fb = SciELOConnector(
        client=httpx.Client(transport=httpx.MockTransport(fallback_handler)),
        max_retries=0,
    )
    fb_works = conn_fb.search("ciencia abierta", country="bol")
    assert len(fb_works) == 1
    assert fb_works[0].source == "scielo"
    assert fb_works[0].raw_ids["fallback"] == "openalex_scielo"


def test_orcid_connector() -> None:
    orcid_json = {
        "expanded-result": [
            {
                "orcid-id": "0000-0002-1825-0097",
                "given-names": "Mónica",
                "family-names": "Moraes",
                "institution-name": ["Universidad Mayor de San Andrés"],
                "other-name": ["M. Moraes R."],
            }
        ]
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert 'affiliation-org-name:"Bolivia"' in request.url.params["q"]
        assert "country:BO" not in request.url.params["q"]
        return httpx.Response(200, json=orcid_json)

    conn = ORCIDConnector(client=httpx.Client(transport=httpx.MockTransport(handler)))
    researchers = conn.search("Moraes", country="BO")
    assert len(researchers) == 1
    assert isinstance(researchers[0], Researcher)
    assert researchers[0].orcid == "0000-0002-1825-0097"
    assert researchers[0].affiliations == ["Universidad Mayor de San Andrés"]
    assert researchers[0].countries == ["BO"]
    assert researchers[0].topics == []


def test_arxiv_bolivia_query_filters_author_false_positives() -> None:
    atom_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
      <entry>
        <id>http://arxiv.org/abs/2401.00001v1</id>
        <published>2024-01-10T00:00:00Z</published>
        <title>Star cluster dynamics in NGC 6397</title>
        <summary>N-body simulation of globular clusters in the Milky Way.</summary>
        <author><name>Bolivia Cuevas-Otahola</name></author>
        <category term="astro-ph.GA"/>
      </entry>
      <entry>
        <id>http://arxiv.org/abs/2402.09145v2</id>
        <published>2024-02-14T12:00:00Z</published>
        <title>Cosmic rays at Mount Chacaltaya, Bolivia</title>
        <summary>High altitude cosmic ray measurements in La Paz, Bolivia.</summary>
        <author><name>Diego Condori</name></author>
        <category term="astro-ph.HE"/>
      </entry>
    </feed>"""

    seen_queries: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_queries.append(request.url.params.get("search_query", ""))
        return httpx.Response(200, text=atom_xml)

    conn = ArxivConnector(client=httpx.Client(transport=httpx.MockTransport(handler)))
    works = conn.search("bolivia", country="BO")
    assert seen_queries and "ANDNOT au:Bolivia" in seen_queries[0]
    assert len(works) == 1
    assert works[0].arxiv_id == "2402.09145"
    assert "Bolivia Cuevas-Otahola" not in works[0].authors


def test_crossref_license_not_in_oa_url_and_rich_metadata() -> None:
    item = {
        "DOI": "10.1002/ecy.4100",
        "title": ["Andean cloud forest dynamics in Bolivia"],
        "author": [
            {
                "given": "Ana",
                "family": "Quispe",
                "ORCID": "https://orcid.org/0000-0001-2345-6789",
                "affiliation": [{"name": "Universidad Mayor de San Andrés, La Paz, Bolivia"}],
            },
            {
                "given": "Luis",
                "family": "Mamani",
                "ORCID": "https://orcid.org/0000-0002-3456-7890",
                "affiliation": [{"name": "Herbario Nacional de Bolivia"}],
            },
        ],
        "container-title": ["Ecology"],
        "publisher": "Wiley",
        "reference-count": 48,
        "license": [{"URL": "https://creativecommons.org/licenses/by/4.0/"}],
        "link": [
            {
                "URL": "https://onlinelibrary.wiley.com/doi/pdf/10.1002/ecy.4100",
                "content-type": "application/pdf",
                "intended-application": "text-mining",
            }
        ],
        "funder": [
            {"name": "Swiss National Science Foundation"},
            {"name": "IRD France"},
        ],
        "is-referenced-by-count": 19,
        "published-online": {"date-parts": [[2024, 5, 12]]},
        "type": "journal-article",
    }

    conn = CrossrefConnector(
        client=httpx.Client(
            transport=httpx.MockTransport(lambda req: httpx.Response(200, json={"message": item}))
        )
    )
    work = conn.get_work("10.1002/ecy.4100")
    assert work is not None
    assert work.is_open_access is True
    assert work.license == "cc-by-4.0"
    assert work.oa_url == "https://onlinelibrary.wiley.com/doi/pdf/10.1002/ecy.4100"
    assert "creativecommons.org" not in (work.oa_url or "")
    assert work.funder_names == ["Swiss National Science Foundation", "IRD France"]
    assert work.orcid_count == 2
    assert work.publisher == "Wiley"
    assert work.reference_count == 48
    assert work.countries == ["BO"]

    # Without a PDF/fulltext link, oa_url must remain None rather than holding the license URL
    no_link_item = {k: v for k, v in item.items() if k != "link"}
    conn_no_link = CrossrefConnector(
        client=httpx.Client(
            transport=httpx.MockTransport(
                lambda req: httpx.Response(200, json={"message": no_link_item})
            )
        )
    )
    work_no_link = conn_no_link.get_work("10.1002/ecy.4100")
    assert work_no_link is not None
    assert work_no_link.license == "cc-by-4.0"
    assert work_no_link.oa_url is None


def test_scielo_clean_scielo_text_strips_sgml_markup() -> None:
    from biblio_okf.connectors.scielo import clean_scielo_text

    raw = (
        'issn="1683-0789"][ign]ARTÍCULOS CIENTÍFICOS[front][ign] '
        '[titlegrp][ign] [title language="es"]Biodiversidad <i>andina</i> en Bolivia[/title][ign]'
    )
    assert clean_scielo_text(raw) == "Biodiversidad andina en Bolivia"
    assert clean_scielo_text("[ign]Resumen clínico[/ign]") == "Resumen clínico"
    assert clean_scielo_text(None) == ""

