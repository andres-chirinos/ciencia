"""Sync static data and ODKN v0.4 / OKF v0.3 catalog assets into dashboard/public/ for GitHub Pages."""

from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PUBLIC_DIR = REPO_ROOT / "dashboard" / "public"
DEFAULT_SITE = "https://andres-chirinos.github.io"
DEFAULT_BASE = "/ciencia/"
DEFAULT_PREFIXES: dict[str, str] = {
    "wd": "https://www.wikidata.org/wiki/",
    "dct": "http://purl.org/dc/terms/",
    "dcat": "http://www.w3.org/ns/dcat#",
    "skos": "http://www.w3.org/2004/02/skos/core#",
    "prov": "http://www.w3.org/ns/prov#",
    "ror": "https://ror.org/",
}


def normalize_public_url(site: str | None = None, base: str | None = None) -> str:
    """Build canonical trailing-slash public URL from site and base."""
    raw_site = (site or os.environ.get("ASTRO_SITE") or DEFAULT_SITE).strip().rstrip("/")
    raw_base = (base or os.environ.get("ASTRO_BASE") or DEFAULT_BASE).strip()
    if not raw_base or raw_base == "/":
        return f"{raw_site}/"
    clean_base = "/" + raw_base.strip("/") + "/"
    return f"{raw_site}{clean_base}"


def parse_markdown_frontmatter(path: Path) -> dict[str, Any]:
    """Parse YAML frontmatter from an OKF v0.3 / ODKN v0.4 markdown file."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {"slug": path.stem, "title": path.stem}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {"slug": path.stem, "title": path.stem}
    try:
        meta = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError:
        meta = {}
    if not isinstance(meta, dict):
        meta = {}
    meta.setdefault("slug", path.stem)
    meta.setdefault("title", path.stem)
    return meta


def _as_dict_list(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, dict):
        return [value]
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    return []


def _load_json_dict(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _expand_curie(ref: str, prefixes: dict[str, str]) -> str:
    cleaned = ref.strip()
    if cleaned.startswith(("http://", "https://")):
        return cleaned
    if ":" in cleaned:
        prefix, rest = cleaned.split(":", 1)
        base = prefixes.get(prefix)
        if base:
            return f"{base}{rest}"
    return cleaned


def _extract_skos_uris(
    relations: list[dict[str, Any]],
    legacy_skos: Any,
    prefixes: dict[str, str],
) -> list[str]:
    uris: list[str] = []
    seen: set[str] = set()

    def _add(uri: str) -> None:
        if uri and uri not in seen:
            seen.add(uri)
            uris.append(uri)

    for rel in relations:
        ref = rel.get("ref")
        if not isinstance(ref, str) or not ref.strip():
            continue
        cleaned = ref.strip()
        if cleaned.startswith("wd:") or "wikidata.org/wiki/" in cleaned:
            _add(_expand_curie(cleaned, prefixes))

    if not uris and legacy_skos:
        if isinstance(legacy_skos, str):
            _add(_expand_curie(legacy_skos, prefixes))
        elif isinstance(legacy_skos, list):
            for item in legacy_skos:
                if isinstance(item, str) and item.strip():
                    _add(_expand_curie(item, prefixes))

    return uris


def _extract_tlp(tags: list[str], default_tlp: str) -> str:
    for tag in tags:
        if tag.upper().startswith("TLP:"):
            return tag.upper()
    return default_tlp


def collect_okf_nodes(
    directory: Path,
    *,
    repo_root: Path | None = None,
    root_meta: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Collect ODKN v0.4 / OKF v0.3 node summaries enriched with .odkn Layer 2/3/drift sidecars."""
    if not directory.is_dir():
        return []

    root = Path(repo_root) if repo_root else directory.parent
    odkn_dir = root / ".odkn"
    root_x_odkn = (
        root_meta.get("x-odkn")
        if isinstance(root_meta, dict) and isinstance(root_meta.get("x-odkn"), dict)
        else {}
    )
    prefixes = dict(DEFAULT_PREFIXES)
    if isinstance(root_x_odkn.get("prefixes"), dict):
        for k, v in root_x_odkn["prefixes"].items():
            if isinstance(k, str) and isinstance(v, str):
                prefixes[k] = v
    default_tlp = str(root_x_odkn.get("tlp_ceiling") or "TLP:CLEAR")
    default_license = str((root_meta or {}).get("license") or "")

    nodes: list[dict[str, Any]] = []
    for md_path in sorted(directory.glob("*.md")):
        if md_path.name in {"index.md", "log.md", "README.md"}:
            continue

        concept_id = f"{directory.name}/{md_path.stem}"
        meta = parse_markdown_frontmatter(md_path)
        x_odkn = meta.get("x-odkn") if isinstance(meta.get("x-odkn"), dict) else {}

        raw_tags = meta.get("tags")
        tags = (
            [str(t).strip() for t in raw_tags if str(t).strip()]
            if isinstance(raw_tags, list)
            else []
        )
        tlp = _extract_tlp(tags, default_tlp)

        odkn_contracts = _as_dict_list(x_odkn.get("contracts"))
        legacy_contracts = _as_dict_list(meta.get("contracts"))
        contract_types: list[str] = []
        for entry in odkn_contracts or legacy_contracts:
            label = entry.get("standard") or entry.get("type")
            if label and str(label) not in contract_types:
                contract_types.append(str(label))

        metadata_entries = _as_dict_list(x_odkn.get("metadata"))
        distributions = _as_dict_list(x_odkn.get("distributions"))
        lineage = _as_dict_list(x_odkn.get("lineage"))
        relations = _as_dict_list(x_odkn.get("relations"))
        labels = x_odkn.get("labels") if isinstance(x_odkn.get("labels"), dict) else {}
        coverage = x_odkn.get("coverage") if isinstance(x_odkn.get("coverage"), dict) else None

        license_val = str(meta.get("license") or "")
        if not license_val:
            for m_entry in metadata_entries:
                if m_entry.get("license"):
                    license_val = str(m_entry["license"])
                    break
        if not license_val:
            license_val = default_license

        skos_uris = _extract_skos_uris(relations, meta.get("skos"), prefixes)

        # Layer 2: .odkn/access/<concept_id>.access.json
        access_doc = _load_json_dict(odkn_dir / "access" / f"{concept_id}.access.json")
        access_kinds: list[str] = []
        if access_doc and isinstance(access_doc.get("resources"), list):
            for res in access_doc["resources"]:
                if isinstance(res, dict) and res.get("access_kind"):
                    kind = str(res["access_kind"])
                    if kind not in access_kinds:
                        access_kinds.append(kind)

        # Layer 3: .odkn/policy/<concept_id>.policy.json
        policy_doc = _load_json_dict(odkn_dir / "policy" / f"{concept_id}.policy.json")
        access_tier = (
            str(policy_doc["access_tier_hint"])
            if policy_doc and policy_doc.get("access_tier_hint")
            else None
        )

        # Drift / Observed profile: .odkn/drift/<concept_id>.json
        drift_doc = _load_json_dict(odkn_dir / "drift" / f"{concept_id}.json")
        drift_summary: dict[str, Any] | None = None
        if drift_doc:
            drift_summary = {
                "status": drift_doc.get("status"),
                "observed_profile": drift_doc.get("observed_profile"),
            }

        nodes.append(
            {
                "id": concept_id,
                "slug": md_path.stem,
                "path": f"{directory.name}/{md_path.name}",
                "type": str(meta.get("type") or "Concept"),
                "title": str(meta.get("title") or md_path.stem),
                "description": str(meta.get("description") or ""),
                "license": license_val,
                "tlp": tlp,
                "tags": tags,
                "contracts": contract_types,
                "metadata": metadata_entries,
                "distributions": distributions,
                "coverage": coverage,
                "lineage": lineage,
                "labels": labels,
                "relations": relations,
                "access_tier": access_tier,
                "access_kinds": access_kinds,
                "drift": drift_summary,
                "skos": skos_uris,
            }
        )
    return nodes


def sync_pages_assets(
    repo_root: Path | None = None,
    public_dir: Path | None = None,
    site: str | None = None,
    base: str | None = None,
) -> dict[str, Any]:
    """Copy static datasets, ODKN/OKF catalog JSONs, .well-known manifests, viz.html, llms.txt, and .nojekyll."""
    root = Path(repo_root) if repo_root else REPO_ROOT
    pub = Path(public_dir) if public_dir else root / "dashboard" / "public"
    public_base_url = normalize_public_url(site=site, base=base)
    data_src = root / "data"
    data_dst = pub / "data"
    well_known_dst = pub / ".well-known"

    pub.mkdir(parents=True, exist_ok=True)
    data_dst.mkdir(parents=True, exist_ok=True)
    well_known_dst.mkdir(parents=True, exist_ok=True)

    copied: list[str] = []

    summary_src = data_src / "dashboard_summary.json"
    if summary_src.is_file():
        shutil.copy2(summary_src, data_dst / "dashboard_summary.json")
        copied.append("data/dashboard_summary.json")

    for csv_path in sorted(data_src.glob("bolivia_*.csv")):
        shutil.copy2(csv_path, data_dst / csv_path.name)
        copied.append(f"data/{csv_path.name}")

    viz_src = root / "viz.html"
    if viz_src.is_file():
        shutil.copy2(viz_src, pub / "viz.html")
        copied.append("viz.html")

    llms_src = root / "llms.txt"
    llms_txt = llms_src.read_text(encoding="utf-8") if llms_src.is_file() else ""
    if llms_src.is_file():
        shutil.copy2(llms_src, pub / "llms.txt")
        copied.append("llms.txt")

    mcp_config = _load_json_dict(root / "mcp_config.example.json")
    root_index_path = root / "index.md"
    root_meta = parse_markdown_frontmatter(root_index_path) if root_index_path.is_file() else {}
    root_x_odkn = root_meta.get("x-odkn") if isinstance(root_meta.get("x-odkn"), dict) else {}
    okf_version = str(root_meta.get("okf_version") or "0.3")

    manifest_data = _load_json_dict(root / ".odkn" / "manifest.json")
    manifest_concepts = (
        manifest_data["concepts"]
        if manifest_data and isinstance(manifest_data.get("concepts"), list)
        else []
    )

    connectors = collect_okf_nodes(root / "connectors", repo_root=root, root_meta=root_meta)
    datasets = collect_okf_nodes(root / "datasets", repo_root=root, root_meta=root_meta)
    concepts = collect_okf_nodes(root / "concepts", repo_root=root, root_meta=root_meta)
    computations = collect_okf_nodes(root / "computations", repo_root=root, root_meta=root_meta)
    metrics = collect_okf_nodes(root / "metrics", repo_root=root, root_meta=root_meta)

    total_nodes = len(connectors) + len(datasets) + len(concepts) + len(computations) + len(metrics)
    manifest_concepts_count = len(manifest_concepts) if manifest_data is not None else total_nodes

    access_dir = root / ".odkn" / "access"
    policy_dir = root / ".odkn" / "policy"
    drift_dir = root / ".odkn" / "drift"
    access_count = len(list(access_dir.rglob("*.access.json"))) if access_dir.is_dir() else 0
    policy_count = len(list(policy_dir.rglob("*.policy.json"))) if policy_dir.is_dir() else 0
    drift_count = (
        len([p for p in drift_dir.rglob("*.json") if p.name != "_run.json"])
        if drift_dir.is_dir()
        else 0
    )

    catalog_payload = {
        "odkn_version": "0.4",
        "okf_version": okf_version,
        "bundle": {
            "title": str(root_meta.get("title") or "Ciencia Abierta Bolivia"),
            "description": str(root_meta.get("description") or ""),
            "license": str(root_meta.get("license") or "CC-BY-4.0"),
            "base_uri": str(root_x_odkn.get("base_uri") or public_base_url),
            "tlp_ceiling": str(root_x_odkn.get("tlp_ceiling") or "TLP:CLEAR"),
            "trust_policy": str(root_x_odkn.get("trust_policy") or "gradual"),
        },
        "viz_available": viz_src.is_file(),
        "manifest_available": manifest_data is not None,
        "manifest_concepts_count": manifest_concepts_count,
        "llms_txt": llms_txt,
        "mcp_config": mcp_config,
        "layers": {
            "layer1_knowledge": total_nodes,
            "layer2_access": access_count,
            "layer3_policy": policy_count,
            "drift_profiles": drift_count,
        },
        "connectors": connectors,
        "datasets": datasets,
        "concepts": concepts,
        "computations": computations,
        "metrics": metrics,
    }
    catalog_json = json.dumps(catalog_payload, ensure_ascii=False, indent=2) + "\n"
    (data_dst / "odkn_catalog.json").write_text(catalog_json, encoding="utf-8", newline="\n")
    copied.append("data/odkn_catalog.json")
    (data_dst / "okf_catalog.json").write_text(catalog_json, encoding="utf-8", newline="\n")
    copied.append("data/okf_catalog.json")

    well_known_payload: dict[str, Any] = {
        "schema_version": str((manifest_data or {}).get("schema_version") or "0.3"),
        "odkn_version": "0.4",
        "okf_version": okf_version,
        "protocol": "ODKN v0.4 / OKF v0.3",
    }
    if manifest_data and manifest_data.get("generated_at"):
        well_known_payload["generated_at"] = manifest_data["generated_at"]
    well_known_payload["concepts"] = manifest_concepts
    well_known_payload["catalog"] = {
        "name": "bolivia-open-science",
        "title": str(root_meta.get("title") or "Observatorio de Ciencia Abierta — Bolivia"),
        "type": "odkn",
        "site_url": public_base_url,
        "manifest_json": f"{public_base_url}.well-known/odkn.json",
        "llms_txt": f"{public_base_url}llms.txt",
        "summary_json": f"{public_base_url}data/dashboard_summary.json",
        "catalog_json": f"{public_base_url}data/odkn_catalog.json",
        "okf_catalog_json": f"{public_base_url}data/okf_catalog.json",
        "viz_html": f"{public_base_url}viz.html",
    }
    well_known_payload["auth"] = {"type": "none", "required": False}
    well_known_payload["capabilities"] = {
        "static_pages": True,
        "odkn_bundle": True,
        "okf_bundle": True,
        "ojs_explorer": True,
    }

    well_known_json = json.dumps(well_known_payload, ensure_ascii=False, indent=2) + "\n"
    (well_known_dst / "odkn.json").write_text(well_known_json, encoding="utf-8", newline="\n")
    copied.append(".well-known/odkn.json")
    (well_known_dst / "okf.json").write_text(well_known_json, encoding="utf-8", newline="\n")
    copied.append(".well-known/okf.json")

    (pub / ".nojekyll").write_text("", encoding="utf-8", newline="\n")
    copied.append(".nojekyll")

    return {
        "public_dir": str(pub),
        "copied": copied,
        "connectors_count": len(connectors),
        "datasets_count": len(datasets),
        "concepts_count": len(concepts),
        "computations_count": len(computations),
        "metrics_count": len(metrics),
        "manifest_concepts_count": manifest_concepts_count,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sync static data and ODKN v0.4 / OKF v0.3 assets into dashboard/public/"
    )
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--public-dir", type=Path, default=None)
    args = parser.parse_args()
    report = sync_pages_assets(repo_root=args.repo_root, public_dir=args.public_dir)
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
