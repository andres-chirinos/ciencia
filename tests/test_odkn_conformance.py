"""Repository-wide ODKN v0.4 / OKF v0.3 conformance tests for `knowledge/`."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = REPO_ROOT / "knowledge"

CONCEPT_SUBDIRS = (
    "concepts",
    "datasets",
    "services",
    "classifications",
    "crosswalks",
    "variables",
    "rules",
    "computations",
    "metrics",
    "skills",
)
RESERVED_SUBDIR_INDEXES = (*CONCEPT_SUBDIRS, "attesters")

EXPECTED_CONCEPT_IDS = {
    # concepts (4)
    "concepts/bolivia",
    "concepts/open-access",
    "concepts/research-institution",
    "concepts/scientific-publication",
    # datasets (10)
    "datasets/bolivia-annual",
    "datasets/bolivia-collaborations",
    "datasets/bolivia-dept-disciplines",
    "datasets/bolivia-inst-collaborations",
    "datasets/bolivia-inst-disciplines",
    "datasets/bolivia-institution-audit",
    "datasets/bolivia-institutions",
    "datasets/bolivia-science-works",
    "datasets/bolivia-source-coverage",
    "datasets/bolivia-topics",
    # services (8)
    "services/arxiv",
    "services/crossref",
    "services/europepmc",
    "services/federated-search",
    "services/openalex",
    "services/orcid",
    "services/scielo",
    "services/semantic-scholar",
    # classifications (7)
    "classifications/bibliographic-sources",
    "classifications/bolivia-departments",
    "classifications/institution-type",
    "classifications/oa-status",
    "classifications/partner-regions",
    "classifications/scientific-fields",
    "classifications/work-type",
    # crosswalks (3)
    "crosswalks/ciencia-departamentos-a-ine-dpa",
    "crosswalks/ciencia-disciplinas-a-openalex",
    "crosswalks/ciencia-instituciones-a-ror",
    # variables (14)
    "variables/bibliographic-source",
    "variables/cited-by-count",
    "variables/codigo-ine-dep",
    "variables/corroboration-count",
    "variables/department",
    "variables/h-index-est",
    "variables/institution-type",
    "variables/intl-collab-rate",
    "variables/oa-rate",
    "variables/oa-status",
    "variables/rca-specialization",
    "variables/ror-id",
    "variables/scientific-field",
    "variables/work-type",
    # rules (7)
    "rules/afiliacion-institucional-no-mapeada",
    "rules/clasificacion-disciplinar-abierta",
    "rules/cobertura-territorial-nacional",
    "rules/corroboracion-multifuente",
    "rules/cuarentena-homonimo-unandes",
    "rules/cuarentena-homonimos-institucionales",
    "rules/deduplicacion-federada",
    # computations (7)
    "computations/annual-production-bo",
    "computations/dept-discipline-matrix-bo",
    "computations/institution-profile-bo",
    "computations/institution-ranking-bo",
    "computations/international-collab-bo",
    "computations/source-corroboration-bo",
    "computations/works-territorial-coverage-bo",
    # metrics (1)
    "metrics/bolivia-science-kpis",
    # skills (1)
    "skills/run-duckdb",
}

EXPECTED_SIDECAR_IDS = {
    cid
    for cid in EXPECTED_CONCEPT_IDS
    if cid.startswith(("datasets/", "services/", "classifications/", "crosswalks/"))
}
EXPECTED_TABULAR_IDS = {
    cid
    for cid in EXPECTED_CONCEPT_IDS
    if cid.startswith(("datasets/", "classifications/", "crosswalks/"))
}
TIER2_DRAFT_PREFIXES = ("classifications/", "crosswalks/", "variables/", "rules/", "skills/")


def _split_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path} missing opening YAML frontmatter delimiter"
    parts = text.split("---", 2)
    assert len(parts) == 3, f"{path} missing closing YAML frontmatter delimiter"
    fm = yaml.safe_load(parts[1])
    assert isinstance(fm, dict), f"{path} frontmatter must be a mapping"
    return fm, parts[2]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _find_odkn_cli() -> str | None:
    env_bin = os.environ.get("ODKN_BIN", "").strip()
    if env_bin and Path(env_bin).is_file():
        return env_bin
    return shutil.which("odkn")


def test_knowledge_root_layout_and_legacy_cleanup() -> None:
    # Legacy root bundle artifacts must be cleaned up
    for legacy in (
        "okf.yaml",
        "index.md",
        "log.md",
        "viz.html",
        "llms.txt",
        "concepts",
        "datasets",
        "connectors",
        "computations",
        "metrics",
        "attesters",
        ".odkn",
    ):
        assert not (REPO_ROOT / legacy).exists(), f"Legacy root path must not exist: {legacy}"

    # Root .gitattributes enforces LF line endings
    gitattributes = REPO_ROOT / ".gitattributes"
    assert gitattributes.is_file()
    assert "eol=lf" in gitattributes.read_text(encoding="utf-8")

    # knowledge/index.md carries OKF v0.3 + ODKN v0.4 bundle metadata
    root_fm, root_body = _split_frontmatter(KNOWLEDGE_DIR / "index.md")
    assert root_fm["okf_version"] == "0.3"
    assert root_fm["license"] == "CC-BY-4.0"

    x_odkn = root_fm["x-odkn"]
    assert x_odkn["base_uri"] == "https://andres-chirinos.github.io/ciencia/knowledge/"
    assert x_odkn["tlp_ceiling"] == "TLP:CLEAR"
    assert x_odkn["trust_policy"] == "gradual"
    assert x_odkn["type_map"] == {"Classification": "data", "Crosswalk": "data"}
    for prefix in (
        "ciencia",
        "ine-dpa",
        "dct",
        "dcat",
        "skos",
        "prov",
        "wd",
        "ror",
        "orcid",
        "doi",
        "openalex",
        "scielo",
    ):
        assert prefix in x_odkn["prefixes"]
    assert x_odkn["prefixes"]["ine-dpa"] == "https://datos.bo/bundles/ine-dpa/"
    assert "<!--" not in root_body

    # knowledge/log.md must have NO frontmatter (E006) and newest-first ## YYYY-MM-DD (E005)
    log_text = (KNOWLEDGE_DIR / "log.md").read_text(encoding="utf-8")
    assert not log_text.lstrip().startswith("---")
    dates = re.findall(r"^## (\d{4}-\d{2}-\d{2})\s*$", log_text, flags=re.MULTILINE)
    assert len(dates) >= 3
    assert dates == sorted(dates, reverse=True)

    # All 11 subdirectory index.md files must exist with NO frontmatter (E004)
    for subdir in RESERVED_SUBDIR_INDEXES:
        idx_path = KNOWLEDGE_DIR / subdir / "index.md"
        assert idx_path.is_file(), f"Missing knowledge/{subdir}/index.md"
        idx_text = idx_path.read_text(encoding="utf-8")
        assert not idx_text.lstrip().startswith("---"), f"knowledge/{subdir}/index.md has frontmatter"


def test_layer1_concepts_self_containment_and_trust_boundary() -> None:
    discovered_ids: set[str] = set()

    for subdir in CONCEPT_SUBDIRS:
        for md_path in sorted((KNOWLEDGE_DIR / subdir).glob("*.md")):
            if md_path.name == "index.md":
                continue
            concept_id = f"{subdir}/{md_path.stem}"
            discovered_ids.add(concept_id)

            raw_bytes = md_path.read_bytes()
            assert b"\r\n" not in raw_bytes, f"CRLF in {concept_id}"
            raw_text = raw_bytes.decode("utf-8")
            assert "<!--" not in raw_text, f"HTML comment in {concept_id}"

            fm, body = _split_frontmatter(md_path)
            assert not re.search(r"\[\[[^\]]+\]\]", body), f"Wikilink in {concept_id}"
            assert isinstance(fm.get("type"), str) and fm["type"].strip()
            assert isinstance(fm.get("tags"), list) and "TLP:CLEAR" in fm["tags"]
            assert "verified" not in fm, f"Agent must never write verified[] on {concept_id}"

            if concept_id.startswith(TIER2_DRAFT_PREFIXES):
                assert fm.get("status") == "draft", f"Tier 2 artifact {concept_id} must be draft"

            # Verify structured sources[] + matching [^id] footnotes
            for src in fm.get("sources") or []:
                assert isinstance(src, dict) and src.get("id") and src.get("resource")
                res = str(src["resource"])
                if not res.startswith(("http://", "https://")):
                    assert res.startswith("/")
                    assert ".." not in Path(res.lstrip("/")).parts
                    assert (KNOWLEDGE_DIR / res.lstrip("/")).is_file(), (
                        f"Missing in-bundle source {res} in {concept_id}"
                    )
                assert f"[^{src['id']}]" in body, f"Uncited [^{src['id']}] in {concept_id}"

            # Verify every x-odkn local path resolves inside knowledge/ with exact sha256/byte_size
            x_odkn = fm.get("x-odkn")
            assert isinstance(x_odkn, dict), f"{concept_id} missing x-odkn"
            for section in ("metadata", "contracts", "distributions", "lineage"):
                for entry in x_odkn.get(section) or []:
                    if "path" in entry:
                        rel = str(entry["path"])
                        assert rel.startswith("/") and ".." not in Path(rel.lstrip("/")).parts
                        target = KNOWLEDGE_DIR / rel.lstrip("/")
                        assert target.is_file(), f"Missing {rel} in {concept_id}"
                        if "sha256" in entry:
                            assert entry["sha256"] == _sha256(target), f"SHA mismatch {rel}"
                        if "byte_size" in entry:
                            assert entry["byte_size"] == target.stat().st_size

    assert len(EXPECTED_CONCEPT_IDS) == 62
    assert discovered_ids == EXPECTED_CONCEPT_IDS


def test_layer2_layer3_drift_manifest_and_reconciliation() -> None:
    import csv

    odkn_dir = KNOWLEDGE_DIR / ".odkn"

    access_files = sorted((odkn_dir / "access").rglob("*.access.json"))
    policy_files = sorted((odkn_dir / "policy").rglob("*.policy.json"))
    assert len(access_files) == 28
    assert len(policy_files) == 28

    access_ids: set[str] = set()
    for path in access_files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        assert doc["schema_version"] == "0.4"
        access_ids.add(doc["concept_id"])
    assert access_ids == EXPECTED_SIDECAR_IDS

    policy_ids: set[str] = set()
    for path in policy_files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        assert doc["schema_version"] == "0.3"
        assert doc["authoritative"] is False
        assert doc["access_tier_hint"] == "L0"
        policy_ids.add(doc["concept_id"])
    assert policy_ids == EXPECTED_SIDECAR_IDS

    drift_run = json.loads((odkn_dir / "drift" / "_run.json").read_text(encoding="utf-8"))
    assert len(EXPECTED_TABULAR_IDS) == 20
    assert drift_run["concepts_checked"] == 20
    assert drift_run["drifted_count"] == 0
    assert drift_run["error_count"] == 0

    manifest = json.loads((odkn_dir / "manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["concepts"]) == 62

    # Verify reconciliation report, CSV/Parquet parity, and zero-silent-drop quarantine
    rec = json.loads(
        (REPO_ROOT / "data" / "processed" / "reconciliation_report.json").read_text(encoding="utf-8")
    )
    checks = rec["reconciliation_checks"]
    assert checks["rows_dropped"] == 0
    assert checks["all_csv_parquet_parity"] is True
    assert checks["institutions_departments_zero_count"] == []
    assert len(checks["institutions_departments_present"]) == 9
    assert checks["works_department_attributed_count"] == 341
    assert checks["works_national_aggregate_quarantine_1_0"]["row_count"] == 164

    homonyms = checks["quarantined_homonyms"]
    assert len(homonyms) == 2
    by_scope = {entry["scope"]: entry for entry in homonyms}

    inst_hom = by_scope["institutional_homonyms"]
    assert inst_hom["institutions_quarantined"] == 8
    assert inst_hom["works_quarantined"] == 16
    assert len(inst_hom["institution_ids"]) == 8
    assert "I4210143738" in inst_hom["institution_ids"]
    for q_rel in inst_hom["quarantine_files"]:
        assert (REPO_ROOT / q_rel).is_file()

    arxiv_fp = by_scope["arxiv_author_name_false_positives"]
    assert arxiv_fp["works_quarantined"] == 8
    for q_rel in arxiv_fp["quarantine_files"]:
        assert (REPO_ROOT / q_rel).is_file()

    q_dir = REPO_ROOT / "data" / "processed" / "quarantine"
    with (q_dir / "homonym_institutions.csv").open("r", encoding="utf-8", newline="") as fh:
        assert len(list(csv.DictReader(fh))) == 8
    with (q_dir / "homonym_works.csv").open("r", encoding="utf-8", newline="") as fh:
        assert len(list(csv.DictReader(fh))) == 16
    with (q_dir / "false_positive_arxiv_works.csv").open("r", encoding="utf-8", newline="") as fh:
        arxiv_fp_rows = list(csv.DictReader(fh))
        assert len(arxiv_fp_rows) == 8
        assert all("cuevas-otahola" in str(r.get("authors", "")).lower() for r in arxiv_fp_rows)
        assert all(
            "bolivia cuevas-otahola" in str(r.get("quarantine_reason", "")).lower()
            for r in arxiv_fp_rows
        )


def test_odkn_cli_strict_validation_and_schema_index() -> None:
    odkn_bin = _find_odkn_cli()
    if odkn_bin is None:
        return

    val = subprocess.run(
        [odkn_bin, "validate", str(KNOWLEDGE_DIR), "--strict", "--check-crosswalk", "--json"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert val.returncode == 0, f"odkn validate failed: {val.stdout}\n{val.stderr}"
    assert json.loads(val.stdout) == []

    idx = subprocess.run(
        [odkn_bin, "schema-index", "--check", str(KNOWLEDGE_DIR)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert idx.returncode == 0, f"odkn schema-index --check failed: {idx.stdout}\n{idx.stderr}"
