#!/usr/bin/env python3
"""Lean 4-tool stdio MCP server (<2.5 KB schema) for `bazaar-people`."""

from __future__ import annotations

import json
import sys
from typing import Any

from bazaar_people import __version__, discover_company, find_email, outcome_dossier
from bazaar_people.core import execute_l1_routed

TOOLS: list[dict[str, Any]] = [
    {
        "name": "people_find_email",
        "description": "Find & SMTP-verify a decision-maker email ($0 on unverified/off-domain misses; 10% ArchiveCache repeat).",
        "inputSchema": {
            "type": "object",
            "required": ["domain"],
            "properties": {
                "domain": {"type": "string"},
                "first_name": {"type": "string"},
                "last_name": {"type": "string"},
                "full_name": {"type": "string"},
            },
        },
    },
    {
        "name": "people_verify_email",
        "description": "Verify mailbox existence via DoH MX, Null-MX, canary SMTP, and strict domain checks.",
        "inputSchema": {
            "type": "object",
            "required": ["email"],
            "properties": {"email": {"type": "string"}, "domain": {"type": "string"}},
        },
    },
    {
        "name": "people_discover_company",
        "description": "Resolve mail infra, pattern, and public corporate contacts without billing misses.",
        "inputSchema": {
            "type": "object",
            "required": ["domain"],
            "properties": {"domain": {"type": "string"}, "role": {"type": "string"}},
        },
    },
    {
        "name": "people_outcome_dossier",
        "description": "Synthesize verified decision-maker + live ATS/HN buying triggers + CAN-SPAM draft/dispatch.",
        "inputSchema": {
            "type": "object",
            "required": ["domain"],
            "properties": {
                "domain": {"type": "string"},
                "first_name": {"type": "string"},
                "last_name": {"type": "string"},
                "outreach_mode": {"type": "string", "default": "preview_only"},
            },
        },
    },
]


def handle_rpc(msg: dict[str, Any]) -> dict[str, Any] | None:
    mid = msg.get("id")
    method = str(msg.get("method") or "")
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "bazaar-people-mcp", "version": __version__},
                "capabilities": {"tools": {}},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = str(params.get("name") or "")
        args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        if name == "people_find_email":
            out = find_email(args.get("domain", ""), first_name=args.get("first_name", ""), last_name=args.get("last_name", ""), full_name=args.get("full_name", ""))
        elif name == "people_verify_email":
            out = execute_l1_routed({"action": "verify_email", "email": args.get("email", ""), "domain": args.get("domain", "")})
        elif name == "people_discover_company":
            out = discover_company(args.get("domain", ""), role=args.get("role", ""))
        elif name == "people_outcome_dossier":
            out = outcome_dossier(args.get("domain", ""), first_name=args.get("first_name", ""), last_name=args.get("last_name", ""), outreach_mode=args.get("outreach_mode", "preview_only"))
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}], "isError": not bool(out.get("ok"))}}
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_rpc(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
