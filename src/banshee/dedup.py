"""Deduplication and normalization utilities."""

from __future__ import annotations


def normalize_domain(domain: str) -> str:
    """Normalize a domain: lowercase, strip leading *., strip trailing dot."""
    d = domain.lower().strip()
    if d.startswith("*."):
        d = d[2:]
    d = d.rstrip(".")
    return d


def filter_subdomains(domains: list[str], base_domain: str) -> list[str]:
    """Return only names that are proper subdomains of base_domain."""
    base = normalize_domain(base_domain)
    result: list[str] = []
    for d in domains:
        normalized = normalize_domain(d)
        if normalized != base and normalized.endswith(f".{base}"):
            result.append(normalized)
    return result


def group_by_subdomain_depth(domains: list[str]) -> dict[int, list[str]]:
    """Group subdomains by depth (number of subdomain labels above the base).

    For example with base example.com:
      api.example.com       → depth 1
      dev.api.example.com   → depth 2

    This function does not know the base domain; it counts labels.
    A depth-1 subdomain has 3 labels (api.example.com), depth-2 has 4, etc.
    """
    groups: dict[int, list[str]] = {}
    for d in domains:
        parts = d.rstrip(".").split(".")
        # Treat TLD + SLD as 2 labels; additional labels are "subdomain depth"
        depth = max(len(parts) - 2, 0)
        groups.setdefault(depth, []).append(d)
    return groups
