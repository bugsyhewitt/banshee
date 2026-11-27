"""banshee CLI — certificate transparency subdomain discovery."""

from __future__ import annotations

import json
import sys

import click

from .ct_query import extract_subdomains, query_crtsh
from .dedup import filter_subdomains, group_by_subdomain_depth, normalize_domain


@click.group()
@click.version_option()
def cli() -> None:
    """banshee — certificate transparency log subdomain discovery."""


@cli.command()
@click.option("--domain", required=True, help="Target domain to scan.")
@click.option("--include-expired", is_flag=True, default=False, help="Include expired certificates.")
@click.option("--json", "output_json", is_flag=True, default=False, help="Output JSON.")
@click.option("--depth", default=0, help="Max subdomain depth (0 = all).")
@click.option("--timeout", default=15, show_default=True, help="Request timeout in seconds.")
def scan(domain: str, include_expired: bool, output_json: bool, depth: int, timeout: int) -> None:
    """Discover subdomains via certificate transparency logs."""
    try:
        entries = query_crtsh(domain, include_expired=include_expired, timeout=timeout)
    except Exception as exc:
        click.echo(f"Error querying crt.sh: {exc}", err=True)
        sys.exit(1)

    subdomains = extract_subdomains(entries, domain)
    subdomains = filter_subdomains(subdomains, domain)

    if depth > 0:
        grouped = group_by_subdomain_depth(subdomains)
        subdomains = []
        for d in range(1, depth + 1):
            subdomains.extend(grouped.get(d, []))
        subdomains = sorted(subdomains)

    if output_json:
        click.echo(json.dumps(subdomains))
    else:
        for sub in subdomains:
            click.echo(sub)


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
