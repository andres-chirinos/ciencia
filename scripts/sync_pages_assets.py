"""Sync static data and OKF v0.4.1 catalog assets into dashboard/public/ for GitHub Pages."""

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


def normalize_public_url(site: str | None = None, base: str | None = None) -> str:
    """Build canonical trailing-slash public URL from site and base."""
    raw_site = (site or os.environ.get("ASTRO_SITE") or DEFAULT_SITE).strip().rstrip("/")
    raw_base = (base or os.environ.get("ASTRO_BASE") or DEFAULT_BASE).strip()
    if not raw_base or raw_base == "/":
        return f"{raw_site}/"
    clean_base = "/" + raw_base.strip("/") + "/"
    return f"{raw_site}{clean_base}"


def parse_markdown_frontmatter(path: Path) -> dict[str, Any]:
    """Parse YAML frontmatter from an OKF markdown concept file."""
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


def collect_okf_nodes(directory: Path) -> list[dict[str, Any]]:
    """Collect OKF node summaries matching GET /api/okf/catalog (without UI tag fields)."""
    if not directory.is_dir():
        return []
    nodes: list[dict[str, Any]] = []
    for md_path in sorted(directory.glob("*.md")):
        if md_path.name in {"index.md", "log.md", "README.md"}:
            continue
        meta = parse_markdown_frontmatter(md_path)
        contracts = meta.get("contracts") or []
        contract_types: list[str] = []
        if isinstance(contracts, list):
            for c in contracts:
                if isinstance(c, dict) and c.get("type"):
                    contract_types.append(str(c["type"]))
        nodes.append(
            {
                "slug": md_path.stem,
                "path": f"{directory.name}/{md_path.name}",
                "type": meta.get("type", "Concept"),
                "title": meta.get("title", md_path.stem),
                "description": meta.get("description", ""),
                "license": meta.get("license", ""),
                "skos": meta.get("skos", ""),
                "contracts": contract_types,
            }
        )
    return nodes


def sync_pages_assets(
    repo_root: Path | None = None,
    public_dir: Path | None = None,
    site: str | None = None,
    base: str | None = None,
) -> dict[str, Any]:
    """Copy static datasets, OKF catalog JSON, viz.html, llms.txt, and .nojekyll into public_dir."""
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

    mcp_path = root / "mcp_config.example.json"
    mcp_config: dict[str, Any] | None = None
    if mcp_path.is_file():
        try:
            mcp_config = json.loads(mcp_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            mcp_config = None

    catalog_payload = {
        "viz_available": viz_src.is_file(),
        "llms_txt": llms_txt,
        "mcp_config": mcp_config,
        "connectors": collect_okf_nodes(root / "connectors"),
        "datasets": collect_okf_nodes(root / "datasets"),
    }
    (data_dst / "okf_catalog.json").write_text(
        json.dumps(catalog_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    copied.append("data/okf_catalog.json")

    well_known_payload = {
        "schema_version": "0.4.1",
        "protocol": "OKF/ODKF v0.4",
        "catalog": {
            "name": "ciencia_bolivia_okf",
            "title": "Observatorio de Ciencia Abierta — Bolivia",
            "type": "okf",
            "site_url": public_base_url,
            "llms_txt": f"{public_base_url}llms.txt",
            "summary_json": f"{public_base_url}data/dashboard_summary.json",
            "catalog_json": f"{public_base_url}data/okf_catalog.json",
            "viz_html": f"{public_base_url}viz.html",
        },
        "auth": {"type": "none", "required": False},
        "capabilities": {
            "static_pages": True,
            "okf_bundle": True,
            "ojs_explorer": True,
        },
    }
    (well_known_dst / "okf.json").write_text(
        json.dumps(well_known_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    copied.append(".well-known/okf.json")

    (pub / ".nojekyll").write_text("", encoding="utf-8")
    copied.append(".nojekyll")

    return {
        "public_dir": str(pub),
        "copied": copied,
        "connectors_count": len(catalog_payload["connectors"]),
        "datasets_count": len(catalog_payload["datasets"]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync static data and OKF assets into dashboard/public/")
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--public-dir", type=Path, default=None)
    args = parser.parse_args()
    report = sync_pages_assets(repo_root=args.repo_root, public_dir=args.public_dir)
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
