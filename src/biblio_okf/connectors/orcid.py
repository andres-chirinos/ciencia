"""ORCID Public v3.0 expanded-search API connector."""

from __future__ import annotations

from typing import Any

from biblio_okf.connectors.base import BibliographicConnector
from biblio_okf.models import Researcher


def _parse_orcid_item(item: dict[str, Any], *, default_country: str | None = None) -> Researcher:
    orcid = str(item.get("orcid-id") or "").strip()
    credit_name = (item.get("credit-name") or "").strip()
    given = (item.get("given-names") or "").strip()
    family = (item.get("family-names") or "").strip()
    name = credit_name or " ".join(p for p in (given, family) if p) or orcid

    raw_insts = item.get("institution-name") or []
    if isinstance(raw_insts, str):
        affiliations = [raw_insts.strip()] if raw_insts.strip() else []
    else:
        affiliations = [str(inst).strip() for inst in raw_insts if str(inst).strip()]

    countries: list[str] = []
    if default_country:
        countries.append(default_country.strip().upper())

    return Researcher(
        id=f"orcid:{orcid}",
        source="orcid",
        orcid=orcid or None,
        name=name,
        affiliations=affiliations,
        countries=countries,
        works_count=0,
        cited_by_count=0,
        topics=[],
        url=f"https://orcid.org/{orcid}" if orcid else None,
    )


class ORCIDConnector(BibliographicConnector):
    """Connector for the ORCID Public v3.0 expanded-search API."""

    name = "orcid"
    base_url = "https://pub.orcid.org/v3.0/expanded-search/"

    def _build_solr_query(
        self,
        query: str,
        *,
        country: str | None = None,
        ror_id: str | None = None,
        affiliation: str | None = None,
    ) -> str:
        q_parts: list[str] = []
        cleaned_query = query.strip()
        if cleaned_query and cleaned_query != "*":
            q_parts.append(f"({cleaned_query})")
        if ror_id and ror_id.strip():
            clean_ror = ror_id.strip()
            if not clean_ror.startswith(("http://", "https://")):
                clean_ror = f"https://ror.org/{clean_ror}"
            q_parts.append(f'ror-org-id:"{clean_ror}"')
        elif affiliation and affiliation.strip():
            q_parts.append(f'affiliation-org-name:"{affiliation.strip()}"')
        elif country:
            cc = country.strip().upper()
            if cc in {"BO", "BOL", "BOLIVIA"}:
                q_parts.append('affiliation-org-name:"Bolivia"')
            else:
                q_parts.append(f'affiliation-org-name:"{country.strip()}"')

        return " AND ".join(q_parts) if q_parts else 'affiliation-org-name:"Bolivia"'

    def search(
        self,
        query: str,
        *,
        limit: int = 10,
        country: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        open_access: bool = False,
        ror_id: str | None = None,
        affiliation: str | None = None,
    ) -> list[Researcher]:
        solr_query = self._build_solr_query(
            query,
            country=country,
            ror_id=ror_id,
            affiliation=affiliation,
        )
        params: dict[str, Any] = {
            "q": solr_query,
            "rows": max(1, min(limit, 100)),
        }
        data = self._get_json(
            self.base_url,
            params=params,
            headers={"Accept": "application/json"},
        )
        results = data.get("expanded-result") or []
        return [
            _parse_orcid_item(item, default_country=country)
            for item in results[:limit]
            if isinstance(item, dict)
        ]

    def search_by_ror(
        self,
        ror_id: str,
        *,
        limit: int = 10,
        query: str = "",
        country: str | None = "BO",
    ) -> list[Researcher]:
        """Search ORCID profiles unambiguously affiliated with a ROR organization ID."""
        return self.search(query, limit=limit, country=country, ror_id=ror_id)

    def count_by_ror(self, ror_id: str) -> int:
        """Return total ORCID profile count (`num-found`) affiliated with a ROR ID."""
        solr_query = self._build_solr_query("", ror_id=ror_id)
        data = self._get_json(
            self.base_url,
            params={"q": solr_query, "rows": 1},
            headers={"Accept": "application/json"},
        )
        return int(data.get("num-found") or 0)
