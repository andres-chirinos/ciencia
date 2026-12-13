"""Repository-wide ODKN v0.4 / OKF v0.3 conformance tests."""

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

CONCEPT_SUBDIRS = ("concepts", "datasets", "connectors", "computations", "metrics")
RESERVED_SUBDIR_INDEXES = ("concepts", "datasets", "connectors", "computations", "metrics", "attesters")

EXPECTED_CONCEPT_IDS = {
    # concepts (4)
    "concepts/bolivia",
    "concepts/open-access",
    "concepts/research-institution",
    "concepts/scientific-publication",
    # datasets (5)
    "datasets/bolivia-annual",
    "datasets/bolivia-collaborations",
    "datasets/bolivia-institutions",
    "datasets/bolivia-science-works",
    "datasets/bolivia-topics",
    # connectors (8)
    "connectors/arxiv",
    "connectors/crossref",
    "connectors/europepmc",
    "connectors/federated-search",
    "connectors/openalex",
    "connectors/orcid",
    "connectors/scielo",
    "connectors/semantic-scholar",
    # computations (3)
    "computations/annual-production-bo",
    "computations/institution-ranking-bo",
    "computations/international-collab-bo",
    # metrics (1)
    "metrics/bolivia-science-kpis",
}

EXPECTED_SIDECAR_IDS = {cid for cid in EXPECTED_CONCEPT_IDS if cid.startswith(("datasets/", "connectors/"))}
EXPECTED_DATASET_IDS = {cid for cid in EXPECTED_CONCEPT_IDS if cid.startswith("datasets/")}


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


def test_root_manifest_gitattributes_and_reserved_files() -> None:
    # Legacy okf.yaml must be removed
    assert not (REPO_ROOT / "okf.yaml").exists(), "Legacy okf.yaml must not exist"
    # Legacy owl-cli.yaml files must be removed
    assert list((REPO_ROOT / "connectors").rglob("owl-cli.yaml")) == []

    # .gitattributes enforces LF line endings
    gitattributes = REPO_ROOT / ".gitattributes"
    assert gitattributes.is_file()
    ga_text = gitattributes.read_text(encoding="utf-8")
    assert "eol=lf" in ga_text

    # Root index.md carries OKF v0.3 + ODKN v0.4 bundle metadata
    root_fm, root_body = _split_frontmatter(REPO_ROOT / "index.md")
    assert root_fm["okf_version"] == "0.3"
    assert root_fm["license"] == "CC-BY-4.0"
    assert "conformsTo" not in root_fm
    assert "generated" not in root_fm

    x_odkn = root_fm["x-odkn"]
    assert isinstance(x_odkn, dict)
    assert str(x_odkn["base_uri"]).startswith(("http://", "https://"))
    assert x_odkn["tlp_ceiling"] == "TLP:CLEAR"
    assert isinstance(x_odkn["prefixes"], dict)
    for prefix in ("dct", "dcat", "skos", "prov", "wd"):
        assert prefix in x_odkn["prefixes"]
    for forbidden_key in ("class", "metadata", "contracts", "lineage", "relations", "distributions", "coverage"):
        assert forbidden_key not in x_odkn
    assert "<!--" not in root_body

    # log.md must have NO frontmatter (OKF v0.3 E006) and newest-first ## YYYY-MM-DD headings (E005)
    log_text = (REPO_ROOT / "log.md").read_text(encoding="utf-8")
    assert not log_text.lstrip().startswith("---"), "log.md must not have YAML frontmatter"
    assert "<!--" not in log_text
    dates = re.findall(r"^## (\d{4}-\d{2}-\d{2})\s*$", log_text, flags=re.MULTILINE)
    assert len(dates) >= 2
    assert dates == sorted(dates, reverse=True), f"log.md date headings must be newest-first: {dates}"

    # All 6 subdirectory index.md files must exist and have NO frontmatter (E004)
    for subdir in RESERVED_SUBDIR_INDEXES:
        idx_path = REPO_ROOT / subdir / "index.md"
        assert idx_path.is_file(), f"Missing {subdir}/index.md"
        idx_text = idx_path.read_text(encoding="utf-8")
        assert not idx_text.lstrip().startswith("---"), f"{subdir}/index.md must not have frontmatter"
        assert "<!--" not in idx_text


def test_layer1_concepts_frontmatter_footnotes_and_hashes() -> None:
    discovered_ids: set[str] = set()

    for subdir in CONCEPT_SUBDIRS:
        for md_path in sorted((REPO_ROOT / subdir).glob("*.md")):
            if md_path.name == "index.md":
                continue
            concept_id = f"{subdir}/{md_path.stem}"
            discovered_ids.add(concept_id)

            raw_bytes = md_path.read_bytes()
            assert b"\r\n" not in raw_bytes, f"CRLF line ending in {concept_id}"
            raw_text = raw_bytes.decode("utf-8")
            assert "<!--" not in raw_text, f"HTML comment found in {concept_id}"

            fm, body = _split_frontmatter(md_path)
            assert not re.search(r"\[\[[^\]]+\]\]", body), f"Wikilink found in {concept_id}"
            assert isinstance(fm.get("type"), str) and fm["type"].strip()
            assert isinstance(fm.get("tags"), list) and "TLP:CLEAR" in fm["tags"]

            # Check structured sources[] + matching [^id] footnotes in body
            sources = fm.get("sources") or []
            if sources:
                assert isinstance(sources, list)
                for src in sources:
                    assert isinstance(src, dict), f"Bare string source in {concept_id}: {src!r}"
                    assert src.get("id") and src.get("resource")
                    res = str(src["resource"])
                    if not res.startswith(("http://", "https://")):
                        assert res.startswith("/"), f"Non-root path in {concept_id} sources: {res}"
                        assert ".." not in Path(res.lstrip("/")).parts
                        assert (REPO_ROOT / res.lstrip("/")).is_file(), f"Missing source file {res} in {concept_id}"
                    assert f"[^{src['id']}]" in body, f"Uncited source [^{src['id']}] in {concept_id}"

            # Check x-odkn local paths, sha256 digests, and byte_size
            x_odkn = fm.get("x-odkn")
            assert isinstance(x_odkn, dict), f"{concept_id} missing x-odkn block"
            for section in ("metadata", "contracts", "distributions", "lineage"):
                entries = x_odkn.get(section) or []
                for entry in entries:
                    assert isinstance(entry, dict)
                    local_path = entry.get("path")
                    if local_path:
                        assert isinstance(local_path, str) and local_path.startswith("/"), (
                            f"Path must start with '/' in {concept_id} x-odkn.{section}: {local_path}"
                        )
                        rel = local_path.lstrip("/")
                        assert ".." not in Path(rel).parts
                        target = REPO_ROOT / rel
                        assert target.is_file(), f"Missing local target {local_path} in {concept_id}"
                        if "sha256" in entry:
                            assert entry["sha256"] == _sha256(target), (
                                f"SHA-256 mismatch for {local_path} in {concept_id}"
                            )
                        if "byte_size" in entry:
                            assert entry["byte_size"] == target.stat().st_size, (
                                f"byte_size mismatch for {local_path} in {concept_id}"
                            )

    assert discovered_ids == EXPECTED_CONCEPT_IDS

    # README.md carries valid OKF Reference frontmatter without HTML comments
    readme_fm, readme_body = _split_frontmatter(REPO_ROOT / "README.md")
    assert readme_fm["type"] == "Reference"
    assert "TLP:CLEAR" in readme_fm["tags"]
    assert "<!--" not in readme_body


def test_odkn_sidecars_access_policy_drift_and_manifest() -> None:
    odkn_dir = REPO_ROOT / ".odkn"
    assert odkn_dir.is_dir()

    # Layer 2: .odkn/access (13 files: 5 datasets + 8 connectors)
    access_files = sorted((odkn_dir / "access").rglob("*.access.json"))
    assert len(access_files) == 13
    access_ids: set[str] = set()
    for path in access_files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        cid = doc["concept_id"]
        access_ids.add(cid)
        assert doc["schema_version"] == "0.4"
        assert (REPO_ROOT / f"{cid}.md").is_file()
        assert isinstance(doc["resources"], list) and len(doc["resources"]) >= 1
    assert access_ids == EXPECTED_SIDECAR_IDS

    # Layer 3: .odkn/policy (13 non-authoritative files)
    policy_files = sorted((odkn_dir / "policy").rglob("*.policy.json"))
    assert len(policy_files) == 13
    policy_ids: set[str] = set()
    for path in policy_files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        cid = doc["concept_id"]
        policy_ids.add(cid)
        assert doc["schema_version"] == "0.3"
        assert doc["authoritative"] is False
        assert doc["access_tier_hint"] == "L0"
        assert (REPO_ROOT / f"{cid}.md").is_file()
    assert policy_ids == EXPECTED_SIDECAR_IDS

    # Drift profiles: 5 dataset profiles + _run.json
    drift_dir = odkn_dir / "drift"
    run_file = drift_dir / "_run.json"
    assert run_file.is_file()
    run_doc = json.loads(run_file.read_text(encoding="utf-8"))
    assert run_doc["concepts_checked"] == 5
    assert run_doc["error_count"] == 0

    drift_files = sorted(p for p in drift_dir.rglob("*.json") if p.name != "_run.json")
    assert len(drift_files) == 5
    drift_ids: set[str] = set()
    for path in drift_files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        cid = doc["concept_id"]
        drift_ids.add(cid)
        assert doc["status"] == "ok"
        assert doc["evidence_class"] == "observed_attestation"
        assert isinstance(doc["distributions"], list) and len(doc["distributions"]) == 1
        dist_prof = doc["distributions"][0]
        target = REPO_ROOT / dist_prof["target_ref"]
        assert target.is_file()
        assert dist_prof["target_sha256"] == _sha256(target)
        assert dist_prof["observed_profile"]["row_count"] > 0
        assert dist_prof["observed_profile"]["byte_size"] == target.stat().st_size
        assert (REPO_ROOT / f"{cid}.md").is_file()
    assert drift_ids == EXPECTED_DATASET_IDS

    # Manifest: .odkn/manifest.json indexing all 21 concepts and matching sidecar hashes
    manifest_path = odkn_dir / "manifest.json"
    assert manifest_path.is_file()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["schema_version"] == "0.3"
    concepts = manifest["concepts"]
    assert len(concepts) == 21
    manifest_ids = {entry["concept_id"] for entry in concepts}
    assert manifest_ids == EXPECTED_CONCEPT_IDS

    for entry in concepts:
        for sidecar_key in ("access", "policy"):
            ref = entry.get(sidecar_key)
            if ref is not None:
                target = REPO_ROOT / ref["path"]
                assert target.is_file(), f"Missing manifest sidecar {ref['path']}"
                assert ref["sha256"] == _sha256(target), f"Manifest sha256 mismatch for {ref['path']}"


def test_odkn_cli_strict_validation() -> None:
    odkn_bin = _find_odkn_cli()
    if odkn_bin is None:
        return

    proc = subprocess.run(
        [odkn_bin, "validate", str(REPO_ROOT), "--strict", "--check-crosswalk", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"odkn validate failed:\nSTDOUT: {proc.stdout}\nSTDERR: {proc.stderr}"
    findings = json.loads(proc.stdout)
    assert findings == [], f"Expected zero ODKN findings, got: {findings}"
