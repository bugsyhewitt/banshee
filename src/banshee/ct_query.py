"""crt.sh CT log API client."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

import requests


@dataclass
class CTEntry:
    name_value: str
    issuer_name: str
    not_before: str
    not_after: str


def _is_expired(not_after: str) -> bool:
    try:
        expiry = datetime.fromisoformat(not_after.replace("Z", "+00:00")).date()
        return expiry < date.today()
    except (ValueError, AttributeError):
        return False


def query_crtsh(domain: str, include_expired: bool = False, timeout: int = 15) -> list[CTEntry]:
    """Query crt.sh for all CT log entries for a domain."""
    url = f"https://crt.sh/?q=%.{domain}&output=json"
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()

    raw = response.json()
    seen: set[str] = set()
    entries: list[CTEntry] = []

    for item in raw:
        name_value = item.get("name_value", "").strip()
        not_after = item.get("not_after", "")

        if not include_expired and _is_expired(not_after):
            continue

        if name_value in seen:
            continue
        seen.add(name_value)

        entries.append(
            CTEntry(
                name_value=name_value,
                issuer_name=item.get("issuer_name", ""),
                not_before=item.get("not_before", ""),
                not_after=not_after,
            )
        )

    return entries


def extract_subdomains(entries: list[CTEntry], base_domain: str) -> list[str]:
    """Extract unique sorted subdomains from CT entries."""
    base = base_domain.lower().rstrip(".")
    seen: set[str] = set()

    for entry in entries:
        for name in entry.name_value.split("\n"):
            name = name.strip().lower().lstrip("*").lstrip(".")
            if not name:
                continue
            if name == base or not name.endswith(f".{base}"):
                continue
            seen.add(name)

    return sorted(seen)
