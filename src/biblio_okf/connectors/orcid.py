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

    other_names = item.get("other-name") or []
    topics = [str(t).strip() for t in other_names if str(t).strip()][:5]

    return Researcher(
        id=f"orcid:{orcid}",
        source="orcid",
        orcid=orcid or None,
        name=name,
        affiliations=affiliations,
        countries=countries,
        works_count=0,
        cited_by_count=0,
        topics=topics,
        url=f"https://orcid.org/{orcid}" if orcid else None,
    )


class ORCIDConnector(BibliographicConnector):
    """Connector for the ORCID Public v3.0 expanded-search API."""

    name = "orcid"
    base_url = "https://pub.orcid.org/v3.0/expanded-search/"

    def search(
        self,
        query: str,
        *,
        limit: int = 10,
        country: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        open_access: bool = False,
    ) -> list[Researcher]:
        q_parts: list[str] = []
        cleaned_query = query.strip()
        if cleaned_query and cleaned_query != "*":
            q_parts.append(f"({cleaned_query})")
        if country:
            cc = country.strip().upper()
            if cc == "BO":
                q_parts.append('(country:BO OR affiliation-org-name:"Bolivia")')
            else:
                q_parts.append(f"country:{cc}")

        solr_query = " AND ".join(q_parts) if q_parts else "country:BO"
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
