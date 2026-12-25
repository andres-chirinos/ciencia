"""Tests for Biblio-OKF pure-Python MCP JSON-RPC 2.0 server and OKF exporter."""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from biblio_okf.mcp_server import (
    PROTOCOL_VERSION,
    BiblioMCPServer,
    create_http_app,
    run_stdio,
)
from biblio_okf.models import SearchResponse, Work
from biblio_okf.okf_exporter import (
    export_to_odkn_bundle,
    export_to_okf_bundle,
    work_to_odkn_document,
    work_to_okf_document,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def _find_odkn_bin() -> str | None:
    env_bin = os.environ.get("ODKN_BIN", "").strip()
    if env_bin and Path(env_bin).is_file():
        return env_bin
    return shutil.which("odkn")

EXPECTED_TOOLS = {
    "biblio_federated_search",
    "biblio_search_openalex",
    "biblio_search_arxiv",
    "biblio_search_crossref",
    "biblio_search_semantic_scholar",
    "biblio_search_europepmc",
    "biblio_search_scielo",
    "biblio_search_orcid",
    "biblio_get_work",
    "bolivia_science_query",
    "okf_export_bundle",
}


def _parse_tool_payload(rpc_response: dict) -> dict:
    assert "result" in rpc_response
    result = rpc_response["result"]
    assert result.get("isError") is False
    text = result["content"][0]["text"]
    return json.loads(text)


@pytest.fixture()
def mcp_server() -> BiblioMCPServer:
    srv = BiblioMCPServer(repo_root=REPO_ROOT)
    yield srv
    srv.close()


def test_initialize_ping_and_notification(mcp_server: BiblioMCPServer) -> None:
    init_resp = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {"protocolVersion": PROTOCOL_VERSION, "clientInfo": {"name": "pytest"}},
    })
    assert init_resp is not None
    assert init_resp["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert init_resp["result"]["serverInfo"]["name"] == "biblio-okf-mcp"
    assert "tools" in init_resp["result"]["capabilities"]
    assert "resources" in init_resp["result"]["capabilities"]
    assert "prompts" in init_resp["result"]["capabilities"]

    notif_resp = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "method": "notifications/initialized",
    })
    assert notif_resp is None

    ping_resp = mcp_server.handle_message({"jsonrpc": "2.0", "id": 2, "method": "ping"})
    assert ping_resp == {"jsonrpc": "2.0", "id": 2, "result": {}}


def test_tools_list_contains_all_11_tools(mcp_server: BiblioMCPServer) -> None:
    resp = mcp_server.handle_message({"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
    assert resp is not None
    tools = resp["result"]["tools"]
    names = {t["name"] for t in tools}
    assert len(tools) == 11
    assert names == EXPECTED_TOOLS
    for tool in tools:
        assert "description" in tool
        assert tool["inputSchema"]["type"] == "object"


def test_tools_call_offline_search_and_get_work(mcp_server: BiblioMCPServer) -> None:
    fed_resp = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 10,
        "method": "tools/call",
        "params": {
            "name": "biblio_federated_search",
            "arguments": {"query": "bolivia", "limit": 5, "offline": True},
        },
    })
    payload = _parse_tool_payload(fed_resp)
    assert payload["cached"] is True
    assert len(payload["works"]) >= 1

    oa_resp = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 11,
        "method": "tools/call",
        "params": {
            "name": "biblio_search_openalex",
            "arguments": {"query": "litio", "limit": 3, "offline": True},
        },
    })
    oa_payload = _parse_tool_payload(oa_resp)
    assert oa_payload["sources_queried"] == ["openalex"]

    orcid_resp = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 12,
        "method": "tools/call",
        "params": {
            "name": "biblio_search_orcid",
            "arguments": {"query": "UMSA", "country": "BO", "limit": 3, "offline": True},
        },
    })
    orcid_payload = _parse_tool_payload(orcid_resp)
    assert orcid_payload["sources_queried"] == ["orcid"]
    assert len(orcid_payload["researchers"]) >= 1

    first_work = payload["works"][0]
    lookup_id = first_work.get("doi") or first_work["id"]
    get_resp = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 13,
        "method": "tools/call",
        "params": {
            "name": "biblio_get_work",
            "arguments": {"identifier": lookup_id, "offline": True},
        },
    })
    get_payload = _parse_tool_payload(get_resp)
    assert get_payload["found"] is True
    assert get_payload["work"]["title"]


def test_bolivia_science_query_presets_and_sql_safety(mcp_server: BiblioMCPServer) -> None:
    for preset in [
        "summary",
        "annual_trends",
        "institutions",
        "collaborations",
        "topics",
        "search_works",
        "dept_disciplines",
        "inst_disciplines",
        "inst_collaborations",
        "source_coverage",
        "institution_audit",
    ]:
        resp = mcp_server.handle_message({
            "jsonrpc": "2.0",
            "id": 20,
            "method": "tools/call",
            "params": {
                "name": "bolivia_science_query",
                "arguments": {"preset": preset, "limit": 5},
            },
        })
        payload = _parse_tool_payload(resp)
        assert payload["mode"] == "preset"
        assert payload["preset"] == preset

    sql_ok = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 21,
        "method": "tools/call",
        "params": {
            "name": "bolivia_science_query",
            "arguments": {
                "sql": "SELECT year, works_count, oa_rate FROM annual ORDER BY year DESC",
                "limit": 3,
            },
        },
    })
    sql_payload = _parse_tool_payload(sql_ok)
    assert sql_payload["mode"] == "sql"
    assert sql_payload["row_count"] == 3
    assert "year" in sql_payload["columns"]

    malicious_queries = [
        "DROP TABLE works",
        "SELECT * FROM works; DELETE FROM works",
        "SELECT * FROM works -- bypass",
        "SELECT * FROM read_csv('data/bolivia_works.csv')",
        "SELECT * FROM read_parquet('https://evil.example.com/x.parquet')",
        "ATTACH 'evil.db' AS e",
        "SELECT nonexistent_column FROM annual",
        "SELECT FROM annual",
    ]
    for idx, bad_sql in enumerate(malicious_queries):
        bad_resp = mcp_server.handle_message({
            "jsonrpc": "2.0",
            "id": 30 + idx,
            "method": "tools/call",
            "params": {
                "name": "bolivia_science_query",
                "arguments": {"sql": bad_sql},
            },
        })
        assert bad_resp["result"]["isError"] is True
        err_obj = json.loads(bad_resp["result"]["content"][0]["text"])
        assert "error" in err_obj


def test_okf_export_bundle_tool_and_validation(mcp_server: BiblioMCPServer, tmp_path: Path) -> None:
    export_dir = tmp_path / "bolivia_export"
    resp = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 40,
        "method": "tools/call",
        "params": {
            "name": "okf_export_bundle",
            "arguments": {
                "query": "bolivia",
                "limit": 3,
                "offline": True,
                "output_dir": str(export_dir),
            },
        },
    })
    payload = _parse_tool_payload(resp)
    assert payload["works_exported"] >= 1
    assert payload["okf_version"] == "0.3"
    assert payload["odkn_version"] == "0.4"
    assert (export_dir / "index.md").is_file()
    assert (export_dir / "works" / "index.md").is_file()
    assert (export_dir / "log.md").is_file()
    assert (export_dir / ".gitattributes").is_file()
    assert "eol=lf" in (export_dir / ".gitattributes").read_text(encoding="utf-8")

    # Root index.md carries OKF v0.3 + x-odkn frontmatter (no conformsTo)
    root_text = (export_dir / "index.md").read_text(encoding="utf-8")
    _, root_fm_raw, _ = root_text.split("---", 2)
    root_fm = yaml.safe_load(root_fm_raw)
    assert root_fm["okf_version"] == "0.3"
    assert root_fm["license"] == "CC-BY-4.0"
    assert "conformsTo" not in root_fm
    assert root_fm["x-odkn"]["tlp_ceiling"] == "TLP:CLEAR"
    assert "wd" in root_fm["x-odkn"]["prefixes"]

    # works/index.md and log.md must have NO frontmatter
    assert not (export_dir / "works" / "index.md").read_text(encoding="utf-8").lstrip().startswith("---")
    log_text = (export_dir / "log.md").read_text(encoding="utf-8")
    assert not log_text.lstrip().startswith("---")
    assert "## " in log_text

    work_files = [p for p in (export_dir / "works").glob("*.md") if p.name != "index.md"]
    assert len(work_files) == payload["works_exported"]

    raw_doc = work_files[0].read_text(encoding="utf-8")
    assert "## BibTeX" in raw_doc
    assert "```bibtex" in raw_doc
    assert "<!--" not in raw_doc
    _, fm_raw, body = raw_doc.split("---", 2)
    fm = yaml.safe_load(fm_raw)
    assert fm["type"] == "Reference"
    assert fm["generated"]["by"] == "biblio-okf/0.1.0"
    assert "TLP:CLEAR" in fm["tags"]
    assert fm["sources"]
    for src in fm["sources"]:
        assert f"[^{src['id']}]" in body
    assert fm["x-odkn"]["labels"]["pref_label"]
    assert any(r["ref"] == "wd:Q591041" for r in fm["x-odkn"]["relations"])
    assert "x-biblio" in fm

    odkn_bin = _find_odkn_bin()
    if odkn_bin is not None:
        val_proc = subprocess.run(
            [odkn_bin, "validate", str(export_dir), "--strict", "--check-crosswalk", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert val_proc.returncode == 0, f"odkn validate failed: {val_proc.stdout}\n{val_proc.stderr}"
        assert json.loads(val_proc.stdout) == []


def test_export_to_okf_bundle_direct_list(tmp_path: Path) -> None:
    works = [
        Work(
            id="w1",
            source="openalex",
            doi="10.1234/bolivia.1",
            title="Glaciares Tropicales en los Andes de Bolivia",
            abstract="Estudio sobre retroceso glaciar en la Cordillera Real.",
            authors=["Ana Quispe", "Luis Mamani"],
            institutions=["UMSA"],
            countries=["BO"],
            year=2024,
            venue="Andean Earth Sciences",
            is_open_access=True,
            oa_url="https://example.org/glaciares.pdf",
            url="https://doi.org/10.1234/bolivia.1",
            topics=["Glaciology", "Climate Change"],
        )
    ]
    doc = work_to_okf_document(works[0])
    assert doc == work_to_odkn_document(works[0], generated_at=yaml.safe_load(doc.split("---", 2)[1])["generated"]["at"])
    out_dir = tmp_path / "direct_bundle"
    manifest = export_to_okf_bundle(SearchResponse(query="glaciares", sources_queried=["openalex"], works=works), out_dir)
    assert manifest["works_exported"] == 1
    assert (out_dir / "works").is_dir()
    assert (out_dir / ".gitattributes").is_file()

    out_dir_alias = tmp_path / "direct_odkn_bundle"
    manifest_alias = export_to_odkn_bundle(works, out_dir_alias, query="glaciares")
    assert manifest_alias["works_exported"] == 1
    assert (out_dir_alias / "works" / "index.md").is_file()


def test_resources_and_prompts(mcp_server: BiblioMCPServer) -> None:
    res_list = mcp_server.handle_message({"jsonrpc": "2.0", "id": 50, "method": "resources/list"})
    uris = {r["uri"] for r in res_list["result"]["resources"]}
    assert len(uris) == 66
    assert "odkn://bolivia-science/.odkn/manifest.json" in uris
    assert "odkn://bolivia-science/index.md" in uris
    assert "odkn://bolivia-science/concepts/bolivia.md" in uris
    assert "odkn://bolivia-science/services/openalex.md" in uris
    assert "odkn://bolivia-science/datasets/bolivia-science-works.md" in uris
    assert "odkn://bolivia-science/datasets/bolivia-annual.md" in uris
    assert "odkn://bolivia-science/datasets/bolivia-dept-disciplines.md" in uris
    assert "odkn://bolivia-science/datasets/bolivia-source-coverage.md" in uris
    assert "odkn://bolivia-science/classifications/bolivia-departments.md" in uris
    assert "odkn://bolivia-science/classifications/bibliographic-sources.md" in uris
    assert "odkn://bolivia-science/crosswalks/ciencia-departamentos-a-ine-dpa.md" in uris
    assert "odkn://bolivia-science/crosswalks/ciencia-instituciones-a-ror.md" in uris
    assert "odkn://bolivia-science/variables/department.md" in uris
    assert "odkn://bolivia-science/rules/cobertura-territorial-nacional.md" in uris
    assert "odkn://bolivia-science/rules/cuarentena-homonimos-institucionales.md" in uris
    assert "odkn://bolivia-science/computations/annual-production-bo.md" in uris
    assert "odkn://bolivia-science/computations/dept-discipline-matrix-bo.md" in uris
    assert "odkn://bolivia-science/metrics/bolivia-science-kpis.md" in uris
    assert "odkn://bolivia-science/skills/run-duckdb.md" in uris
    assert "odkn://bolivia-science/attesters/index.md" in uris

    # Canonical odkn:// reads
    read_manifest = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 51,
        "method": "resources/read",
        "params": {"uri": "odkn://bolivia-science/.odkn/manifest.json"},
    })
    manifest_data = json.loads(read_manifest["result"]["contents"][0]["text"])
    assert len(manifest_data["concepts"]) == 62

    for uri_suffix, expected_snippet in (
        ("classifications/bibliographic-sources.md", "Classification"),
        ("crosswalks/ciencia-instituciones-a-ror.md", "Crosswalk"),
        ("rules/cuarentena-homonimos-institucionales.md", "Rule"),
        ("computations/dept-discipline-matrix-bo.md", "dept_disciplines"),
    ):
        read_res = mcp_server.handle_message({
            "jsonrpc": "2.0",
            "id": 510,
            "method": "resources/read",
            "params": {"uri": f"odkn://bolivia-science/{uri_suffix}"},
        })
        assert expected_snippet in read_res["result"]["contents"][0]["text"]

    read_svc = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 52,
        "method": "resources/read",
        "params": {"uri": "odkn://bolivia-science/services/openalex.md"},
    })
    assert "openapi/3.1.0" in read_svc["result"]["contents"][0]["text"]

    # Backwards-compatible okf:// and connectors/ alias reads
    read_idx_legacy = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 521,
        "method": "resources/read",
        "params": {"uri": "okf://bolivia-science/index.md"},
    })
    assert "Ciencia Abierta" in read_idx_legacy["result"]["contents"][0]["text"]

    read_conn_legacy = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 522,
        "method": "resources/read",
        "params": {"uri": "okf://bolivia-science/connectors/openalex.md"},
    })
    assert "API Endpoint" in read_conn_legacy["result"]["contents"][0]["text"]

    for bad_uri in (
        "odkn://bolivia-science/../pyproject.toml",
        "okf://bolivia-science/../pyproject.toml",
    ):
        bad_read = mcp_server.handle_message({
            "jsonrpc": "2.0",
            "id": 53,
            "method": "resources/read",
            "params": {"uri": bad_uri},
        })
        assert "error" in bad_read

    prompts_list = mcp_server.handle_message({"jsonrpc": "2.0", "id": 54, "method": "prompts/list"})
    prompt_names = {p["name"] for p in prompts_list["result"]["prompts"]}
    assert prompt_names == {
        "bolivia_literature_review",
        "bolivia_institution_benchmark",
        "cross_database_synthesis",
    }

    prompt_get = mcp_server.handle_message({
        "jsonrpc": "2.0",
        "id": 55,
        "method": "prompts/get",
        "params": {
            "name": "bolivia_literature_review",
            "arguments": {"topic": "litio", "year_from": 2020, "open_access_only": True},
        },
    })
    msgs = prompt_get["result"]["messages"]
    assert len(msgs) == 1
    assert "litio" in msgs[0]["content"]["text"]


def test_stdio_transport_roundtrip(monkeypatch: pytest.MonkeyPatch, mcp_server: BiblioMCPServer) -> None:
    stdin_data = (
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}) + "\n"
        + json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n"
        + json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}) + "\n"
    )
    fake_in = io.StringIO(stdin_data)
    fake_out = io.StringIO()
    monkeypatch.setattr(sys, "stdin", fake_in)
    monkeypatch.setattr(sys, "stdout", fake_out)

    exit_code = run_stdio(mcp_server)
    assert exit_code == 0
    lines = [json.loads(line) for line in fake_out.getvalue().strip().splitlines()]
    assert len(lines) == 2
    assert lines[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(lines[1]["result"]["tools"]) == 11


def test_streamable_http_endpoints(mcp_server: BiblioMCPServer) -> None:
    app = create_http_app(mcp_server)
    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["tools_count"] == 11
    assert health.json()["odkn_version"] == "0.4"
    assert health.json()["okf_version"] == "0.3"

    wk_odkn = client.get("/.well-known/odkn.json")
    assert wk_odkn.status_code == 200
    wk_odkn_json = wk_odkn.json()
    assert wk_odkn_json["odkn_version"] == "0.4"
    assert wk_odkn_json["okf_version"] == "0.3"
    assert wk_odkn_json["bundle_subpath"] == "knowledge"
    assert wk_odkn_json["mcp"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(wk_odkn_json["concepts"]) == 62

    wk_okf = client.get("/.well-known/okf.json")
    assert wk_okf.status_code == 200
    assert wk_okf.json() == wk_odkn_json

    # Reject non-localhost Origin
    forbidden = client.post(
        "/mcp",
        headers={"Origin": "https://evil.example.com"},
        json={"jsonrpc": "2.0", "id": 1, "method": "ping"},
    )
    assert forbidden.status_code == 403

    # Initialize session
    init_res = client.post(
        "/mcp",
        headers={"Origin": "http://127.0.0.1:8081"},
        json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
    )
    assert init_res.status_code == 200
    session_id = init_res.headers.get("Mcp-Session-Id")
    assert session_id

    # Notification returns 202
    notif_res = client.post(
        "/mcp",
        headers={"Mcp-Session-Id": session_id},
        json={"jsonrpc": "2.0", "method": "notifications/initialized"},
    )
    assert notif_res.status_code == 202

    # tools/list with session
    tools_res = client.post(
        "/mcp",
        headers={"Mcp-Session-Id": session_id},
        json={"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    )
    assert tools_res.status_code == 200
    assert len(tools_res.json()["result"]["tools"]) == 11

    # tools/call bolivia_science_query
    call_res = client.post(
        "/mcp",
        headers={"Mcp-Session-Id": session_id},
        json={
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "bolivia_science_query", "arguments": {"preset": "summary"}},
        },
    )
    assert call_res.status_code == 200
    body = json.loads(call_res.json()["result"]["content"][0]["text"])
    assert body["preset"] == "summary"

    # DELETE /mcp terminates session
    del_res = client.delete("/mcp", headers={"Mcp-Session-Id": session_id})
    assert del_res.status_code == 200

    # Terminated session returns 404
    after_del = client.post(
        "/mcp",
        headers={"Mcp-Session-Id": session_id},
        json={"jsonrpc": "2.0", "id": 4, "method": "ping"},
    )
    assert after_del.status_code == 404
