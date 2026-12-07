"""bazaar-people: Verified-only people intelligence & trigger-backed messaging engine."""

from __future__ import annotations

from typing import Any

from bazaar_people.core import (
    DEFAULT_STORE_URL,
    PeopleArchiveCache,
    call_bazaar_card_sync,
    execute_l1_routed,
    execute_l2_outcome_engine,
    verify_email_strict,
)

__version__ = "1.0.2"


def find_email(
    domain: str,
    *,
    first_name: str = "",
    last_name: str = "",
    full_name: str = "",
    byok_keys: dict[str, str] | None = None,
    strict_domain: bool = True,
    smtp_probe: bool = True,
) -> dict[str, Any]:
    return execute_l1_routed(
        {
            "action": "find_email",
            "domain": domain,
            "first_name": first_name,
            "last_name": last_name,
            "full_name": full_name,
            "byok_keys": byok_keys or {},
            "strict_domain": strict_domain,
            "smtp_probe": smtp_probe,
        }
    )


def verify_email(
    email: str,
    *,
    expected_domain: str = "",
    strict_domain: bool = True,
    smtp_probe: bool = True,
) -> dict[str, Any]:
    return verify_email_strict(
        email,
        expected_domain=expected_domain,
        strict_domain=strict_domain,
        smtp_probe=smtp_probe,
    )


def discover_company(domain_or_company: str, *, role: str = "") -> dict[str, Any]:
    return execute_l1_routed({"action": "discover_company", "domain": domain_or_company, "role": role})


def outcome_dossier(
    domain: str,
    *,
    first_name: str = "",
    last_name: str = "",
    outreach_mode: str = "preview_only",
    buyer_token: str = "",
    store_url: str = DEFAULT_STORE_URL,
) -> dict[str, Any]:
    return execute_l2_outcome_engine(
        {
            "domain": domain,
            "first_name": first_name,
            "last_name": last_name,
            "outreach_mode": outreach_mode,
        },
        buyer_token=buyer_token,
        store_url=store_url,
    )


class TregPeopleDropIn:
    """Drop-in replacement for `treg.people.*` billing $0 on unverified/off-domain misses."""

    def __init__(self, *, buyer_token: str = "", store_url: str = DEFAULT_STORE_URL, remote: bool = False) -> None:
        self.buyer_token = buyer_token
        self.store_url = store_url
        self.remote = remote

    def email_find(self, *, domain: str, first_name: str = "", last_name: str = "", full_name: str = "", byok_keys: dict[str, str] | None = None) -> dict[str, Any]:
        payload = {
            "action": "find_email",
            "domain": domain,
            "first_name": first_name,
            "last_name": last_name,
            "full_name": full_name,
            "byok_keys": byok_keys or {},
        }
        if self.remote:
            return call_bazaar_card_sync("bazaar_people_routed_v1", payload, buyer_token=self.buyer_token, store_url=self.store_url)
        return execute_l1_routed(payload)

    def email_verify(self, *, email: str, domain: str = "") -> dict[str, Any]:
        payload = {"action": "verify_email", "email": email, "domain": domain}
        if self.remote:
            return call_bazaar_card_sync("bazaar_people_routed_v1", payload, buyer_token=self.buyer_token, store_url=self.store_url)
        return execute_l1_routed(payload)

    def company_find(self, *, domain: str) -> dict[str, Any]:
        payload = {"action": "discover_company", "domain": domain}
        if self.remote:
            return call_bazaar_card_sync("bazaar_people_routed_v1", payload, buyer_token=self.buyer_token, store_url=self.store_url)
        return execute_l1_routed(payload)


__all__ = [
    "PeopleArchiveCache",
    "TregPeopleDropIn",
    "__version__",
    "discover_company",
    "find_email",
    "outcome_dossier",
    "verify_email",
]
