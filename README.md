# bazaar-people

Verified-only B2B decision-maker enrichment, cross-tenant `ArchiveCache` (100% first / 10% repeat), `0%`-markup BYOK, and trigger-backed outreach outcome engine built to replace bounce-heavy seats on Clay, Apollo, ZoomInfo, and legacy `treg.people.*` relays.

## Verified-Only `$0` on Bounce Guarantee

Every lookup passes live DNS MX, RFC 7505 Null-MX, domain corroboration, and SMTP nonexistent-canary verification before billing triggers:
- **`$0.00` fail-closed** on `550 5.1.1` bounces, off-domain former employers, disposable domains, Null-MX hosts, and uncorroborated catch-alls.
- **90% repeat discount** across tenants and agents via pre-auth SQLite WAL `ArchiveCache` (`$0.025 -> $0.0025` L1 router / `$0.20 -> $0.02` L2 outcome dossier).

## Dual-Rail Billing: Global Card / Apple Pay (`Creem Live`) + Base Mainnet USDC (`x402`)

Pay via global Credit Card / Apple Pay (`$9, $19, $49, $79, $199, $249` — zero monthly lock-in) at <https://bazaar.fastmesh.dev/wallet> or pay per verified call in Base Mainnet USDC (`eip155:8453`, `0x3A12566500467fa34987BB54791E450680Aa4d7B`, `0%` protocol rake):

- **Starter Prepaid (`$9`)**: <https://www.creem.io/product/prod_dSJzhskuczwmXFNUQrBcj>
- **Pro Monthly (`$49/mo`, `$55` credit)**: <https://www.creem.io/product/prod_6A983quhQWiEb8d2R163H0>
- **Team Volume (`$199`, `$230` shared credit)**: <https://www.creem.io/product/prod_N8uVpvCs1AFkXfw2rWkeZ>
- **Full Tier Checkout (`$9 / $19 / $49 / $79 / $199 / $249`) + API Keys**: <https://bazaar.fastmesh.dev/wallet>

## 1-Click Zero-Install Remote MCP

Connect directly to the hosted Streamable HTTP MCP endpoints from Claude, Cursor, Windsurf, or Codex (no local runtime required):

```json
{
  "mcpServers": {
    "bazaar-people-outcome": {
      "url": "https://bazaar.fastmesh.dev/x402/cards/bazaar_people_outcome_v1/mcp"
    },
    "bazaar-people-router": {
      "url": "https://bazaar.fastmesh.dev/x402/cards/bazaar_people_routed_v1/mcp"
    }
  }
}
```

MCP Registry: `io.github.pjrpjr/bazaar-people` (`v1.0.2`)

## Clay / Apollo / ZoomInfo / `treg.people.*` Comparison

| Dimension | Clay / Apollo / ZoomInfo / `treg.people.*` | `bazaar-people` (`L1 + L2`) |
| --- | --- | --- |
| Dead / `550` / Off-Domain Billing | Consumes SaaS credits or bills per attempt even when invalid | **`$0.00` fail-closed** — bills only after strict MX/Null-MX/SMTP canary or first-party proof |
| Catch-All Trap Protection | Often returns guessed `250` as valid | Blocked at `$0` unless corroborated via first-party site, `security.txt`, GitHub commit, or OpenPGP VKS |
| Repeat Lookups Across Agents | Full seat or per-call price paid every time | **`ArchiveCache` 10% repeat** (`$0.025 -> $0.0025` L1, `$0.20 -> $0.02` L2) |
| Bring Your Own Keys (`Hunter`, `Apollo`) | Locked upstream markup | **`0%` markup** + cross-tenant cache compounding |
| Output Scope | Single-field contact JSON | **End-to-end Outcome Blackbox** (`bazaar_people_outcome_v1`): decision-maker + Ashby/Greenhouse/Lever/HN buying triggers + DMARC witness + CAN-SPAM draft / dispatch |

Measured reproducible truth benchmark script & artifact: [`benchmarks/run_truth_benchmark.py`](benchmarks/run_truth_benchmark.py) and [`benchmarks/truth_benchmark_2026-12-07.json`](benchmarks/truth_benchmark_2026-12-07.json).

## Local CLI & Python Quickstart

```bash
pip install "git+https://github.com/pjrpjr/bazaar-people.git"

# 1. Inspect live Creem tiers, Base USDC x402 rail & direct MCP URLs
bazaar-people pricing --store-url https://bazaar.fastmesh.dev

# 2. Verify a mailbox strictly ($0 bill if unverified / catch-all guess)
bazaar-people verify security@resend.com

# 3. Discover corporate mail infrastructure, pattern & verified contacts
bazaar-people discover resend.com

# 4. Synthesize full L2 decision-maker + live ATS/HN buying triggers dossier
bazaar-people outcome linear.app
```

Or run the published OCI container via `stdio` MCP:

```bash
docker run -i --rm ghcr.io/pjrpjr/bazaar-people:1.0.2
```

### Drop-in Python Migration from `treg.people.*`

```python
from bazaar_people import TregPeopleDropIn

client = TregPeopleDropIn()  # zero dependencies, fail-closed verification
res = client.email_find(domain="resend.com", first_name="Zeno", last_name="Rocha")
```

Portal: https://pjrpjr.github.io/bazaar-people/
Live Arena: https://bazaar.fastmesh.dev/arena
Monorepo Cards (`SPEC-004`): https://github.com/pjrpjr/causal-bazaar-cards
