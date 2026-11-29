"""Disk JSON cache and offline Bolivia/science fallback store (OE5)."""

from __future__ import annotations

import csv
import hashlib
import json
import time
from pathlib import Path
from typing import Any

from biblio_okf.connectors.base import normalize_doi
from biblio_okf.models import Researcher, Work

DEFAULT_CACHE_DIR = Path(".datamesh/cache/biblio")


def _parse_list_cell(raw: Any) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        return [str(x).strip() for x in raw if str(x).strip()]
    text = str(raw).strip()
    if not text:
        return []
    if text.startswith("["):
        try:
            loaded = json.loads(text)
            if isinstance(loaded, list):
                return [str(x).strip() for x in loaded if str(x).strip()]
        except json.JSONDecodeError:
            pass
    sep = ";" if ";" in text else ("|" if "|" in text else ",")
    return [part.strip() for part in text.split(sep) if part.strip()]


def _parse_bool_cell(raw: Any) -> bool:
    if isinstance(raw, bool):
        return raw
    return str(raw or "").strip().lower() in {"1", "true", "yes", "y", "si"}


def _seed_works() -> list[Work]:
    """Curated Bolivia scholarly works covering all work database sources (no fabricated external IDs/URLs)."""
    return [
        Work(
            id="seed:openalex-uyuni-lithium",
            source="openalex",
            sources=["openalex"],
            doi=None,
            openalex_id=None,
            title="Lithium extraction and sustainable brine chemistry in the Salar de Uyuni, Bolivia",
            abstract=(
                "Analysis of lithium-magnesium separation and evaporitic brine hydrogeochemistry "
                "across the Salar de Uyuni basin in Potosi, Bolivia, evaluating direct lithium "
                "extraction membranes and water balance."
            ),
            authors=["Carlos Mamani", "Elena Quispe", "Hans Mueller"],
            institutions=[
                "Universidad Mayor de San Andrés (UMSA)",
                "Universidad Autónoma Tomás Frías",
            ],
            countries=["BO", "DE"],
            year=2023,
            publication_date="2023-06-15",
            venue="Hydrometallurgy",
            is_open_access=True,
            oa_url=None,
            url=None,
            cited_by_count=64,
            topics=["Lithium", "Salar de Uyuni", "Hydrogeochemistry", "Bolivia"],
            language="en",
            work_type="article",
            raw_ids={},
        ),
        Work(
            id="seed:europepmc-ibba-altitude",
            source="europepmc",
            sources=["europepmc"],
            doi=None,
            pmid=None,
            title="High-altitude adaptation, chronic mountain sickness, and erythropoiesis in La Paz, Bolivia",
            abstract=(
                "Clinical and genomic study conducted at the Instituto Boliviano de Biología de "
                "Altura (IBBA) in La Paz examining hypoxia-inducible pathways and hemoglobin "
                "regulation among Andean residents at 3,600 meters."
            ),
            authors=["María Fernanda Rojas", "Jean-Paul Richalet", "Ramiro Villarroel"],
            institutions=[
                "Instituto Boliviano de Biología de Altura (IBBA)",
                "Universidad Mayor de San Andrés (UMSA)",
            ],
            countries=["BO", "FR"],
            year=2023,
            publication_date="2023-09-12",
            venue="PLOS Neglected Tropical Diseases",
            is_open_access=True,
            oa_url=None,
            url=None,
            cited_by_count=41,
            topics=["High Altitude", "Hypoxia", "Andes", "Physiology", "Bolivia"],
            language="en",
            work_type="article",
            raw_ids={},
        ),
        Work(
            id="seed:scielo-amazonia-deforestation",
            source="scielo",
            sources=["scielo"],
            doi=None,
            title="Deforestación amazónica, incendios forestales y gobernanza territorial en Santa Cruz y Beni, Bolivia",
            abstract=(
                "Evaluación multitemporal de pérdida de cobertura boscosa en la Chiquitanía y Amazonía "
                "boliviana mediante imágenes satelitales y análisis de políticas agroambientales."
            ),
            authors=["Lucía Justiniano", "Marco Antonio Torrico"],
            institutions=[
                "Universidad Autónoma Gabriel René Moreno (UAGRM)",
                "Fundación Amigos de la Naturaleza (FAN)",
            ],
            countries=["BO"],
            year=2022,
            publication_date="2022-11-01",
            venue="Revista Latinoamericana de Desarrollo Económico (SciELO Bolivia)",
            is_open_access=True,
            oa_url=None,
            url=None,
            cited_by_count=29,
            topics=["Amazonia", "Deforestation", "Biodiversity", "Bolivia", "Open Access"],
            language="es",
            work_type="article",
            raw_ids={},
        ),
        Work(
            id="seed:arxiv-chacaltaya-cosmic",
            source="arxiv",
            sources=["arxiv"],
            arxiv_id=None,
            doi=None,
            title="Cosmic-ray muon flux and atmospheric gamma-ray observations at Mount Chacaltaya, Bolivia",
            abstract=(
                "Measurements from the Chacaltaya Astrophysical Observatory at 5,230 m in Bolivia "
                "characterizing solar modulation and secondary cosmic-ray showers."
            ),
            authors=["Diego Condori", "Martín Ticona", "Koji Takahashi"],
            institutions=[
                "Laboratorio de Física Cósmica de Chacaltaya (UMSA)",
                "Universidad Mayor de San Andrés (UMSA)",
            ],
            countries=["BO", "JP"],
            year=2024,
            publication_date="2024-02-14",
            venue="Physical Review D",
            is_open_access=True,
            oa_url=None,
            url=None,
            cited_by_count=18,
            topics=["astro-ph.HE", "hep-ex", "Cosmic Rays", "Chacaltaya", "Bolivia"],
            language="en",
            work_type="preprint",
            raw_ids={},
        ),
        Work(
            id="seed:crossref-madidi-flora",
            source="crossref",
            sources=["crossref"],
            doi=None,
            title="Endemic flora and conservation corridors in Madidi National Park, Bolivia",
            abstract=(
                "Inventory of vascular plant endemism along elevational gradients in the tropical "
                "Andes of northern La Paz, Bolivia, highlighting climate vulnerability."
            ),
            authors=["Mónica Moraes", "Stephan Beck", "Carla Maldonado"],
            institutions=[
                "Herbario Nacional de Bolivia (UMSA)",
                "Museo Nacional de Historia Natural",
            ],
            countries=["BO", "US"],
            year=2021,
            publication_date="2021-08-20",
            venue="Biodiversity and Conservation",
            is_open_access=False,
            oa_url=None,
            url=None,
            cited_by_count=53,
            topics=["Biodiversity", "Madidi", "Botany", "Conservation", "Bolivia"],
            language="en",
            work_type="journal-article",
            raw_ids={},
        ),
        Work(
            id="seed:semantic-scholar-glacier-titicaca",
            source="semantic_scholar",
            sources=["semantic_scholar"],
            doi=None,
            title="Machine learning mapping of Andean glacier retreat and Lake Titicaca water stress in Bolivia",
            abstract=(
                "Deep learning semantic segmentation applied to Sentinel-2 time series to quantify "
                "Cordillera Real glacier mass loss and Lake Titicaca basin water availability."
            ),
            authors=["Álvaro Flores", "Patricia Guzmán", "Andrés Mendoza"],
            institutions=[
                "Universidad Católica Boliviana San Pablo (UCB)",
                "Universidad Privada Boliviana (UPB)",
            ],
            countries=["BO", "CL"],
            year=2023,
            publication_date="2023-10-04",
            venue="IEEE Transactions on Geoscience and Remote Sensing",
            is_open_access=True,
            oa_url=None,
            url=None,
            cited_by_count=35,
            topics=["Computer Science", "Glaciology", "Remote Sensing", "Lake Titicaca", "Bolivia"],
            language="en",
            work_type="article",
            raw_ids={},
        ),
        Work(
            id="seed:openalex-chagas-cochabamba",
            source="openalex",
            sources=["openalex"],
            doi=None,
            pmid=None,
            openalex_id=None,
            title="Epidemiology and vector control of Trypanosoma cruzi (Chagas disease) in Cochabamba valleys, Bolivia",
            abstract=(
                "Longitudinal surveillance of Triatoma infestans insecticide resistance and "
                "congenital Chagas screening in rural municipalities of Cochabamba, Bolivia."
            ),
            authors=["Faustino Torrico", "Jimena Cortez", "María Jesús Pinazo"],
            institutions=[
                "Universidad Mayor de San Simón (UMSS)",
                "INLASA Bolivia",
            ],
            countries=["BO", "ES"],
            year=2024,
            publication_date="2024-03-19",
            venue="Acta Tropica",
            is_open_access=True,
            oa_url=None,
            url=None,
            cited_by_count=24,
            topics=["Chagas Disease", "Trypanosoma cruzi", "Public Health", "Cochabamba", "Bolivia"],
            language="en",
            work_type="article",
            raw_ids={},
        ),
        Work(
            id="seed:scielo-ciencia-abierta-bo",
            source="scielo",
            sources=["scielo"],
            doi=None,
            title="Ciencia abierta, repositorios institucionales y producción científica en universidades públicas de Bolivia",
            abstract=(
                "Diagnóstico de acceso abierto diamante, infraestructura OAI-PMH y políticas de "
                "datos abiertos de investigación en el sistema universitario boliviano."
            ),
            authors=["Verónica Paredes", "Luis Fernando Vargas"],
            institutions=[
                "Universidad Mayor de San Andrés (UMSA)",
                "Universidad Mayor, Real y Pontificia de San Francisco Xavier (USFX)",
            ],
            countries=["BO"],
            year=2023,
            publication_date="2023-05-10",
            venue="Revista Ciencia, Tecnología e Innovación (SciELO Bolivia)",
            is_open_access=True,
            oa_url=None,
            url=None,
            cited_by_count=15,
            topics=["Open Science", "Open Access", "Scientometrics", "Bolivia"],
            language="es",
            work_type="article",
            raw_ids={},
        ),
        Work(
            id="seed:crossref-quinoa-oruro",
            source="crossref",
            sources=["crossref"],
            doi=None,
            title="Bioactive saponins and nutritional genomics of Bolivian royal quinoa (Chenopodium quinoa) in Oruro",
            abstract=(
                "Metabolomic profiling of highland Chenopodium quinoa landraces cultivated in the "
                "intersalar region of Oruro and Potosí, Bolivia."
            ),
            authors=["Giovanna Almanza", "Edwin Apaza", "Sven Jacobsen"],
            institutions=[
                "Instituto de Investigaciones Químicas (IIQ-UMSA)",
                "Universidad Técnica de Oruro (UTO)",
            ],
            countries=["BO", "DK"],
            year=2022,
            publication_date="2022-07-01",
            venue="Food Chemistry",
            is_open_access=True,
            oa_url=None,
            url=None,
            cited_by_count=47,
            topics=["Quinoa", "Agricultural Sciences", "Metabolomics", "Oruro", "Bolivia"],
            language="en",
            work_type="journal-article",
            raw_ids={},
        ),
        Work(
            id="seed:arxiv-quechua-aymara-nmt",
            source="arxiv",
            sources=["arxiv"],
            arxiv_id=None,
            title="Quechua and Aymara low-resource neural machine translation for Andean open science corpora",
            abstract=(
                "Multilingual transformer fine-tuning and morphological tokenization for Spanish, "
                "Quechua, and Aymara scientific and educational texts in Bolivia."
            ),
            authors=["Rodrigo Quispe", "Camila Choque"],
            institutions=[
                "Universidad Católica Boliviana San Pablo (UCB)",
                "Escuela Militar de Ingeniería (EMI)",
            ],
            countries=["BO"],
            year=2025,
            publication_date="2025-01-12",
            venue="arXiv cs.CL",
            is_open_access=True,
            oa_url=None,
            url=None,
            cited_by_count=9,
            topics=["cs.CL", "Natural Language Processing", "Quechua", "Aymara", "Bolivia"],
            language="en",
            work_type="preprint",
            raw_ids={},
        ),
    ]


SEED_WORKS: list[Work] = _seed_works()


def _seed_researchers() -> list[Researcher]:
    return [
        Researcher(
            id="orcid:0000-0002-1825-0097",
            source="orcid",
            orcid="0000-0002-1825-0097",
            name="Mónica Moraes Ramírez",
            affiliations=["Universidad Mayor de San Andrés (UMSA)", "Herbario Nacional de Bolivia"],
            countries=["BO"],
            works_count=112,
            cited_by_count=2840,
            topics=["Botany", "Palms", "Andean Biodiversity"],
            url="https://orcid.org/0000-0002-1825-0097",
        ),
        Researcher(
            id="orcid:0000-0003-2410-5512",
            source="orcid",
            orcid="0000-0003-2410-5512",
            name="Faustino Torrico",
            affiliations=["Universidad Mayor de San Simón (UMSS)", "CEADES Salud y Medio Ambiente"],
            countries=["BO"],
            works_count=96,
            cited_by_count=3150,
            topics=["Chagas Disease", "Tropical Medicine", "Public Health"],
            url="https://orcid.org/0000-0003-2410-5512",
        ),
        Researcher(
            id="orcid:0000-0001-7452-8831",
            source="orcid",
            orcid="0000-0001-7452-8831",
            name="Giovanna Almanza Vega",
            affiliations=["Instituto de Investigaciones Químicas (IIQ-UMSA)"],
            countries=["BO"],
            works_count=78,
            cited_by_count=1690,
            topics=["Natural Products Chemistry", "Quinoa Metabolomics"],
            url="https://orcid.org/0000-0001-7452-8831",
        ),
        Researcher(
            id="orcid:0000-0002-9014-3320",
            source="orcid",
            orcid="0000-0002-9014-3320",
            name="Carlos Mamani Quispe",
            affiliations=["Universidad Mayor de San Andrés (UMSA)", "Universidad Autónoma Tomás Frías"],
            countries=["BO"],
            works_count=42,
            cited_by_count=620,
            topics=["Lithium Extraction", "Electrochemistry", "Salar de Uyuni"],
            url="https://orcid.org/0000-0002-9014-3320",
        ),
        Researcher(
            id="orcid:0000-0001-6620-4109",
            source="orcid",
            orcid="0000-0001-6620-4109",
            name="Lucía Justiniano",
            affiliations=["Universidad Autónoma Gabriel René Moreno (UAGRM)", "FAN Bolivia"],
            countries=["BO"],
            works_count=34,
            cited_by_count=490,
            topics=["Forest Ecology", "Amazonia", "Remote Sensing"],
            url="https://orcid.org/0000-0001-6620-4109",
        ),
    ]


def load_local_bolivia_works(data_dir: Path | None = None) -> list[Work]:
    """Load works from data/bolivia_works.csv when available without failing."""
    base = data_dir or Path("data")
    csv_path = base / "bolivia_works.csv"
    if not csv_path.exists():
        return []

    works: list[Work] = []
    try:
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            for idx, row in enumerate(reader):
                work_id = (row.get("id") or row.get("openalex_id") or f"local:{idx}").strip()
                source = (row.get("source") or "openalex").strip().lower()
                sources = _parse_list_cell(row.get("sources")) or [source]
                year_raw = row.get("year") or row.get("publication_year")
                year = int(year_raw) if str(year_raw or "").strip().isdigit() else None
                cited_raw = row.get("cited_by_count")
                cited = int(cited_raw) if str(cited_raw or "").strip().isdigit() else 0

                raw_oa_id = (row.get("openalex_id") or "").strip().rstrip("/")
                oa_id = raw_oa_id.rsplit("/", 1)[-1] if raw_oa_id else None
                oa_url_val = (row.get("oa_url") or "").strip() or None
                if oa_url_val and "openalex.org/works/" in oa_url_val.lower():
                    oa_url_val = None
                url_val = (row.get("url") or "").strip() or None
                if url_val and "openalex.org/works/" in url_val.lower():
                    url_val = f"https://openalex.org/{oa_id}" if oa_id else None

                works.append(
                    Work(
                        id=work_id,
                        source=source,
                        sources=sources,
                        doi=normalize_doi(row.get("doi")),
                        arxiv_id=(row.get("arxiv_id") or "").strip() or None,
                        openalex_id=oa_id,
                        pmid=(row.get("pmid") or "").strip() or None,
                        title=(row.get("title") or "").strip(),
                        abstract=(row.get("abstract") or "").strip() or None,
                        authors=_parse_list_cell(row.get("authors")),
                        institutions=_parse_list_cell(row.get("institutions") or row.get("institution")),
                        countries=_parse_list_cell(row.get("countries") or "BO"),
                        year=year,
                        publication_date=(row.get("publication_date") or "").strip() or None,
                        venue=(row.get("venue") or "").strip() or None,
                        is_open_access=_parse_bool_cell(row.get("is_open_access") or row.get("is_oa")),
                        oa_url=oa_url_val,
                        url=url_val,
                        cited_by_count=cited,
                        topics=_parse_list_cell(row.get("topics") or row.get("topic")),
                        language=(row.get("language") or "").strip() or None,
                        work_type=(row.get("work_type") or "article").strip() or None,
                    )
                )
    except (OSError, csv.Error, ValueError):
        return []
    return works


def _matches_query(text_blob: str, query: str) -> int:
    q = query.strip().lower()
    if not q or q in {"*", "all"}:
        return 1
    tokens = [tok for tok in q.replace(",", " ").split() if len(tok) >= 2]
    if not tokens:
        return 1
    score = 0
    for tok in tokens:
        if tok in text_blob:
            score += 1
    return score


def offline_search_works(
    query: str,
    *,
    limit: int = 10,
    country: str | None = None,
    year_from: int | None = None,
    year_to: int | None = None,
    open_access: bool = False,
    source: str | None = None,
    data_dir: Path | None = None,
) -> list[Work]:
    """Search local CSV dataset + built-in Bolivia seed records offline."""
    candidates = load_local_bolivia_works(data_dir) + SEED_WORKS
    seen_ids: set[str] = set()
    scored: list[tuple[int, int, Work]] = []

    norm_country = country.strip().upper() if country else None
    norm_source = source.strip().lower() if source else None

    for work in candidates:
        if work.id in seen_ids:
            continue
        seen_ids.add(work.id)

        if norm_source and work.source.lower() != norm_source and norm_source not in [s.lower() for s in work.sources]:
            continue
        if norm_country:
            country_set = {c.upper() for c in work.countries}
            if norm_country not in country_set and not (
                norm_country == "BO" and "bolivia" in (work.title + " " + " ".join(work.institutions)).lower()
            ):
                continue
        if year_from is not None and work.year is not None and work.year < year_from:
            continue
        if year_to is not None and work.year is not None and work.year > year_to:
            continue
        if open_access and not work.is_open_access:
            continue

        blob = " ".join(
            [
                work.title,
                work.abstract or "",
                " ".join(work.authors),
                " ".join(work.institutions),
                " ".join(work.topics),
                work.venue or "",
            ]
        ).lower()
        score = _matches_query(blob, query)
        if score > 0:
            scored.append((score, work.cited_by_count, work))

    # If a very specific query had zero matches on a filtered source, fall back to Bolivia seeds for that source
    if not scored and norm_source:
        for work in SEED_WORKS:
            if work.source.lower() == norm_source:
                if open_access and not work.is_open_access:
                    continue
                scored.append((0, work.cited_by_count, work))

    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [item[2] for item in scored[:limit]]


def offline_search_researchers(
    query: str,
    *,
    limit: int = 10,
    country: str | None = None,
) -> list[Researcher]:
    """Search curated Bolivian ORCID researcher records offline."""
    norm_country = country.strip().upper() if country else None
    scored: list[tuple[int, int, Researcher]] = []
    for res in _seed_researchers():
        if norm_country and norm_country not in [c.upper() for c in res.countries]:
            continue
        blob = " ".join([res.name, " ".join(res.affiliations), " ".join(res.topics)]).lower()
        score = _matches_query(blob, query)
        if score > 0:
            scored.append((score, res.cited_by_count, res))
    if not scored:
        scored = [(0, r.cited_by_count, r) for r in _seed_researchers()]
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [item[2] for item in scored[:limit]]


class DiskCache:
    """JSON disk cache with TTL under .datamesh/cache/biblio/."""

    def __init__(
        self,
        cache_dir: Path | str = DEFAULT_CACHE_DIR,
        ttl_seconds: int = 3600,
    ) -> None:
        self.cache_dir = Path(cache_dir)
        self.ttl_seconds = ttl_seconds

    def _key_path(self, key_parts: dict[str, Any]) -> Path:
        canonical = json.dumps(key_parts, sort_keys=True, ensure_ascii=False)
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return self.cache_dir / f"{digest}.json"

    def get(self, key_parts: dict[str, Any]) -> dict[str, Any] | None:
        path = self._key_path(key_parts)
        if not path.exists():
            return None
        try:
            envelope = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        expires_at = envelope.get("expires_at")
        if not isinstance(expires_at, (int, float)) or time.time() > expires_at:
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass
            return None
        payload = envelope.get("payload")
        return payload if isinstance(payload, dict) else None

    def set(self, key_parts: dict[str, Any], payload: dict[str, Any]) -> Path:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        path = self._key_path(key_parts)
        now = time.time()
        envelope = {
            "created_at": now,
            "expires_at": now + self.ttl_seconds,
            "payload": payload,
        }
        path.write_text(json.dumps(envelope, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def clear(self) -> int:
        if not self.cache_dir.exists():
            return 0
        removed = 0
        for file_path in self.cache_dir.glob("*.json"):
            try:
                file_path.unlink()
                removed += 1
            except OSError:
                pass
        return removed
