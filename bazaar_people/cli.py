#!/usr/bin/env python3
"""Zero-dependency CLI for `bazaar-people`."""

from __future__ import annotations

import argparse
import json
import sys

from bazaar_people import discover_company, find_email, outcome_dossier, verify_email
from bazaar_people.core import call_bazaar_card_sync, execute_l1_routed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bazaar-people", description="Verified-only B2B decision-maker & buying-trigger engine")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_find = sub.add_parser("find", help="Find & live-verify corporate decision-maker email")
    p_find.add_argument("domain")
    p_find.add_argument("--first-name", default="")
    p_find.add_argument("--last-name", default="")
    p_find.add_argument("--full-name", default="")
    p_find.add_argument("--no-smtp", action="store_true")
    p_find.add_argument("--remote", action="store_true", help="Invoke hosted Base x402 / Bazaar endpoint")

    p_ver = sub.add_parser("verify", help="Verify an email with MX + SMTP canary gate")
    p_ver.add_argument("email")
    p_ver.add_argument("--domain", default="")
    p_ver.add_argument("--no-smtp", action="store_true")

    p_disc = sub.add_parser("discover", help="Discover corporate mail infra, pattern, and public contacts")
    p_disc.add_argument("domain")
    p_disc.add_argument("--role", default="")
    p_disc.add_argument("--remote", action="store_true")

    p_out = sub.add_parser("outcome", help="Run L2 decision-maker + ATS/HN buying trigger + outreach synthesis")
    p_out.add_argument("domain")
    p_out.add_argument("--first-name", default="")
    p_out.add_argument("--last-name", default="")
    p_out.add_argument("--remote", action="store_true")

    args = parser.parse_args(argv)
    if args.cmd == "find":
        if args.remote:
            res = call_bazaar_card_sync(
                "bazaar_people_routed_v1",
                {"action": "find_email", "domain": args.domain, "first_name": args.first_name, "last_name": args.last_name, "full_name": args.full_name},
                buyer_token="",
            )
        else:
            res = find_email(args.domain, first_name=args.first_name, last_name=args.last_name, full_name=args.full_name, smtp_probe=not args.no_smtp)
    elif args.cmd == "verify":
        res = execute_l1_routed({"action": "verify_email", "email": args.email, "domain": args.domain, "smtp_probe": not args.no_smtp})
    elif args.cmd == "discover":
        if args.remote:
            res = call_bazaar_card_sync("bazaar_people_routed_v1", {"action": "discover_company", "domain": args.domain, "role": args.role}, buyer_token="")
        else:
            res = discover_company(args.domain, role=args.role)
    else:
        if args.remote:
            res = call_bazaar_card_sync(
                "bazaar_people_outcome_v1",
                {"domain": args.domain, "first_name": args.first_name, "last_name": args.last_name, "outreach_mode": "preview_only"},
                buyer_token="",
            )
        else:
            res = outcome_dossier(args.domain, first_name=args.first_name, last_name=args.last_name)

    sys.stdout.write(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
    return 0 if res.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
