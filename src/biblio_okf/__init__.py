"""biblio-okf: Federated bibliographic connectors and ODKN v0.4 / OKF v0.3 integration."""

from biblio_okf.models import Researcher, SearchResponse, Work

__version__ = "0.1.0"

__all__ = [
    "Researcher",
    "SearchResponse",
    "Work",
    "__version__",
]
