# banshee

**Part of the necromancer suite.** Certificate transparency log subdomain discovery.

## Niche we're defending

CT logs are public and reveal subdomains that DNS brute-force misses. banshee's job: query crt.sh, deduplicate, normalize, return a clean list ready to pipe to graverobber.

## Stack

- Python 3.11+ with uv
- Click for CLI
- requests for HTTP

## Architecture

```
src/banshee/
  ct_query.py   — crt.sh API client, CTEntry dataclass
  dedup.py      — normalization and grouping utilities
  cli.py        — Click CLI (scan subcommand)
```

## Post-v0.1 directions

- DNS resolution of discovered subdomains (live/dead filtering)
- Support multiple CT APIs beyond crt.sh (Censys, Facebook CT)
- Rate limiting and retry logic for large domains
- Output integration with graverobber (pipe format)
- Concurrency: parallel resolution of discovered hosts
