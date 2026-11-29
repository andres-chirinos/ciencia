"""Bibliographic connectors package."""

from biblio_okf.connectors.arxiv import ArxivConnector
from biblio_okf.connectors.base import (
    USER_AGENT,
    BibliographicConnector,
    normalize_arxiv_id,
    normalize_doi,
    parse_xml_safe,
    validate_http_url,
)
from biblio_okf.connectors.crossref import CrossrefConnector
from biblio_okf.connectors.europepmc import EuropePMCConnector
from biblio_okf.connectors.openalex import OpenAlexConnector
from biblio_okf.connectors.orcid import ORCIDConnector
from biblio_okf.connectors.scielo import SciELOConnector
from biblio_okf.connectors.semantic_scholar import SemanticScholarConnector

__all__ = [
    "USER_AGENT",
    "ArxivConnector",
    "BibliographicConnector",
    "CrossrefConnector",
    "EuropePMCConnector",
    "ORCIDConnector",
    "OpenAlexConnector",
    "SciELOConnector",
    "SemanticScholarConnector",
    "normalize_arxiv_id",
    "normalize_doi",
    "parse_xml_safe",
    "validate_http_url",
]
