# bazaar-people

Verified-only B2B people intelligence, cross-tenant `ArchiveCache` (100% first / 10% repeat), `0%`-markup BYOK, and trigger-backed outreach outcome engine built to replace `treg.people.*`.

## Why Replace `treg.people.*`

| Dimension | `treg.people.*` | `bazaar-people` (`L1 + L2`) |
| --- | --- | --- |
| Dead / 550 / Off-Domain Email Billing | Charges per attempt even when verification fails or off-domain hits occur | **`$0.00` fail-closed** — bills only after strict MX/Null-MX/SMTP canary or first-party corroboration |
| Repeat Lookups Across Agents | Full markup paid repeatedly | **`ArchiveCache` 10% repeat** (`$0.025 -> $0.0025`, pre-auth credential-stripped hash) |
| Bring Your Own Keys (`Hunter`, `Apollo`) | Locked upstream markup | **`0%` Causal Bazaar markup** + cross-tenant cache compounding |
| Output Scope | Raw single-field JSON relay | **End-to-end Outcome Blackbox** (`bazaar_people_outcome_v1`): verified decision-maker + ATS/HN triggers + DMARC/DNSSEC witness + CAN-SPAM draft / AgentMail dispatch |

## Quickstart

```bash
pip install bazaar-people

# 1. Verify a mailbox strictly ($0 bill if unverified / catch-all guess)
bazaar-people verify security@resend.com

# 2. Discover corporate mail infrastructure, pattern & verified contacts
bazaar-people discover resend.com

# 3. Synthesize full L2 decision-maker + live ATS/HN buying triggers dossier
bazaar-people outcome linear.app
```

### Drop-in Python Migration from `treg.people.*`

```python
from bazaar_people import TregPeopleDropIn

client = TregPeopleDropIn()  # zero dependencies, fail-closed verification
res = client.email_find(domain="resend.com", first_name="Zeno", last_name="Rocha")
```

### Lean 4-Tool MCP Server (`<2.5 KB` schema)

```json
{
  "mcpServers": {
    "bazaar-people": {
      "command": "bazaar-people-mcp"
    }
  }
}
```

Tools exposed:
- `people_find_email`
- `people_verify_email`
- `people_discover_company`
- `people_outcome_dossier`

## Hosted Base Mainnet USDC (`x402`) Cards

Listed in the Causal Bazaar `x402` catalog (`https://bazaar.fastmesh.dev/x402/catalog`):
- **`bazaar_people_routed_v1`** (`L1_meta_routed`): `$0.025` verified / `$0.0025` repeat `ArchiveCache` / `$0.00` fail-closed
- **`bazaar_people_outcome_v1`** (`L2_sovereign_organism`): `$0.20` decision-maker + ATS/HN buying triggers + TLS/DMARC witness + AgentMail dispatch

Portal: https://pjrpjr.github.io/bazaar-people/
Monorepo Cards (`SPEC-004`): https://github.com/pjrpjr/causal-bazaar-cards
