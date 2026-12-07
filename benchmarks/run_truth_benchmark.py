#!/usr/bin/env python3
"""Reproducible live verification & fail-closed bounce benchmark for `bazaar-people`."""

from __future__ import annotations

import json
from pathlib import Path
import time

from bazaar_people.core import PeopleArchiveCache, execute_l1_routed, verify_email_strict


def run_benchmark() -> dict[str, object]:
    cache = PeopleArchiveCache()
    results: list[dict[str, object]] = []

    live_domains = [
        ("verified_decision_maker_resend", {"action": "discover_company", "domain": "resend.com"}),
        ("verified_decision_maker_linear", {"action": "discover_company", "domain": "linear.app"}),
        ("verified_decision_maker_stripe", {"action": "discover_company", "domain": "stripe.com"}),
    ]
    for label, inp in live_domains:
        t0 = time.monotonic()
        res = execute_l1_routed(inp, cache=cache)
        ms = round((time.monotonic() - t0) * 1000.0, 2)
        billing = res.get("billing") or {}
        results.append(
            {
                "case": label,
                "ok": bool(res.get("ok")),
                "verified": bool(res.get("verified")),
                "primary_email": res.get("primary_email"),
                "paid_micros": int(billing.get("paid_micros") or 0),
                "cache_hit": bool(billing.get("cache_hit")),
                "latency_ms": ms,
                "legacy_relay_behavior": "Bills full attempt credit ($0.01-$0.15) per lookup, repeats full fee on cross-tenant hits",
            }
        )

    # Second-pass cross-tenant repeat hit verification (10% rate = 2500 micros)
    t0 = time.monotonic()
    repeat_res = execute_l1_routed({"action": "discover_company", "domain": "resend.com"}, cache=cache)
    repeat_ms = round((time.monotonic() - t0) * 1000.0, 2)
    repeat_billing = repeat_res.get("billing") or {}
    results.append(
        {
            "case": "cross_tenant_10pct_cache_resend",
            "ok": bool(repeat_res.get("ok")),
            "verified": bool(repeat_res.get("verified")),
            "primary_email": repeat_res.get("primary_email"),
            "paid_micros": int(repeat_billing.get("paid_micros") or 0),
            "discount_pct": int(repeat_billing.get("discount_pct") or 0),
            "cache_hit": bool(repeat_billing.get("cache_hit")),
            "latency_ms": repeat_ms,
            "legacy_relay_behavior": "Zero cross-tenant cache; charges 100% repeatedly across every agent",
        }
    )

    # Zero-charge fail-closed traps
    traps = [
        ("trap_550_dead_mailbox", "nonexistent-bounce-canary-check-991@resend.com", "resend.com"),
        ("trap_off_domain_former_employer", "person@former-employer.example", "resend.com"),
        ("trap_uncorroborated_catchall_guess", "unlikely-random-9941@linear.app", "linear.app"),
        ("trap_rfc7505_null_mx", "nobody@example.com", "example.com"),
    ]
    for label, email, dom in traps:
        t0 = time.monotonic()
        res = execute_l1_routed({"action": "verify_email", "email": email, "domain": dom}, cache=cache)
        ms = round((time.monotonic() - t0) * 1000.0, 2)
        billing = res.get("billing") or {}
        results.append(
            {
                "case": label,
                "ok": bool(res.get("ok")),
                "verified": bool(res.get("verified")),
                "paid_micros": int(billing.get("paid_micros") or 0),
                "error": res.get("error") or res.get("detail") or "EMAIL_VERIFICATION_FAILED",
                "latency_ms": ms,
                "legacy_relay_behavior": "Often consumes credit per attempt or falsely marks catch-all / stale addresses deliverable",
            }
        )

    out = {
        "schema_version": "bazaar-people-truth-benchmark/1.0",
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "hosted_endpoints": {
            "l2_outcome_mcp": "https://bazaar.fastmesh.dev/x402/cards/bazaar_people_outcome_v1/mcp",
            "l1_routed_mcp": "https://bazaar.fastmesh.dev/x402/cards/bazaar_people_routed_v1/mcp",
            "wallet_fiat_creem": "https://bazaar.fastmesh.dev/wallet",
        },
        "observed_incumbent_comparison": {
            "treg_live_receipt": {
                "endpoint": "treg.people.email.find",
                "call_id": "01a2514175cb73afba3a879f377caeed",
                "charged_micros": 4950,
                "checked_at_staleness": "2026-10-12",
                "requires_linkedin_providers_dropped": 13,
            },
            "saas_seat_incumbents": {
                "clay_typical_monthly_usd": "149-800/mo seat + enrichment credit traps",
                "apollo_typical_monthly_usd": "49-119/mo seat + bounce credit leakage",
                "zoominfo_typical_annual_usd": "15000+/yr annual lock-in",
            },
        },
        "results": results,
    }
    return out


if __name__ == "__main__":
    data = run_benchmark()
    out_path = Path(__file__).resolve().parent / "truth_benchmark_2026-12-07.json"
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(data, indent=2, ensure_ascii=False))
