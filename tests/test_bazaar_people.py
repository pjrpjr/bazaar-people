"""Test suite for `bazaar-people` package, MCP server, and TG-008 portal."""

from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

from bazaar_people import TregPeopleDropIn, __version__
from bazaar_people.mcp_server import TOOLS, handle_rpc


_REPO_ROOT = Path(__file__).resolve().parent.parent


class TestBazaarPeoplePackageAndPortal(unittest.TestCase):
    def test_version_and_mcp_manifest_under_2500_bytes(self) -> None:
        self.assertEqual(__version__, "1.0.2")
        tools_bytes = len(json.dumps(TOOLS).encode("utf-8"))
        self.assertLess(tools_bytes, 2500)
        init_resp = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "bazaar-people-mcp")
        list_resp = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        self.assertEqual(len(list_resp["result"]["tools"]), 4)

    def test_server_json_schema_has_remotes_and_oci_stdio(self) -> None:
        sdata = json.loads((_REPO_ROOT / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(sdata["name"], "io.github.pjrpjr/bazaar-people")
        self.assertEqual(sdata["version"], "1.0.2")
        self.assertLessEqual(len(sdata["description"]), 100)
        remotes = sdata.get("remotes") or []
        self.assertEqual(len(remotes), 2)
        self.assertEqual(remotes[0]["type"], "streamable-http")
        self.assertEqual(
            remotes[0]["url"],
            "https://bazaar.fastmesh.dev/x402/cards/bazaar_people_outcome_v1/mcp",
        )
        self.assertEqual(
            remotes[1]["url"],
            "https://bazaar.fastmesh.dev/x402/cards/bazaar_people_routed_v1/mcp",
        )
        self.assertEqual(sdata["packages"][0]["registryType"], "oci")
        self.assertEqual(sdata["packages"][0]["identifier"], "ghcr.io/pjrpjr/bazaar-people:1.0.2")
        self.assertEqual(sdata["packages"][0]["transport"]["type"], "stdio")

    def test_treg_dropin_rejects_ssrf_with_zero_charge(self) -> None:
        client = TregPeopleDropIn()
        res = client.company_find(domain="127.0.0.1")
        self.assertFalse(res["ok"])
        self.assertEqual(res["billing"]["paid_micros"], 0)

    def test_tg008_portal_compliance_and_live_payment_rails(self) -> None:
        html_path = _REPO_ROOT / "docs" / "index.html"
        raw = html_path.read_text(encoding="utf-8")
        self.assertLess(len(raw.encode("utf-8")), 50 * 1024)
        self.assertIn("#FBFBF8", raw)
        self.assertIn("#F3F3EF", raw)
        self.assertIn("#10110F", raw)
        self.assertIn("#118453", raw)
        self.assertIn("https://bazaar.fastmesh.dev/wallet", raw)
        self.assertIn("https://bazaar.fastmesh.dev/x402/cards/bazaar_people_outcome_v1/mcp", raw)
        self.assertIn("https://bazaar.fastmesh.dev/x402/cards/bazaar_people_routed_v1/mcp", raw)
        self.assertIn("0x3A12566500467fa34987BB54791E450680Aa4d7B", raw)
        self.assertNotIn("pip install bazaar-people\n", raw)
        self.assertEqual(len(re.findall(r"[\u4e00-\u9fff]", raw)), 0)
        self.assertNotIn("cdn.jsdelivr.net", raw)
        self.assertNotIn("unpkg.com", raw)
        self.assertNotIn("fonts.googleapis.com", raw)
        for ch in raw:
            self.assertLess(ord(ch), 0x1F300)

        readme = (_REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("pip install bazaar-people\n", readme)
        self.assertIn("https://bazaar.fastmesh.dev/x402/cards/bazaar_people_outcome_v1/mcp", readme)
        self.assertIn("https://bazaar.fastmesh.dev/wallet", readme)


if __name__ == "__main__":
    unittest.main()
