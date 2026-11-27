# banshee

Certificate transparency log subdomain discovery for bug bounty and pentesting.

CT logs are public and reveal subdomains that DNS brute-force misses — companies regularly issue certs for internal, staging, and development subdomains that never appear in public DNS. banshee queries crt.sh to find them all.

## Install

```bash
pip install .
```

## Usage

```bash
# Discover subdomains for a target
banshee scan --domain example.com

# Include expired certificates (useful: expired certs may still be live targets)
banshee scan --domain example.com --include-expired

# Output JSON for piping
banshee scan --domain example.com --json

# Limit to shallow subdomains (depth 1 = api.example.com, not dev.api.example.com)
banshee scan --domain example.com --depth 1

# Pipe to graverobber for takeover detection
banshee scan --domain example.com --json | jq -r '.[]' | xargs -I{} graverobber scan --target {}
```

## How it works

banshee queries the crt.sh certificate transparency search API (`https://crt.sh/?q=%.{domain}&output=json`). CT logs record every TLS certificate issued — including for subdomains that are never registered in public DNS. banshee deduplicates results, strips wildcard prefixes (`*.example.com` → `example.com`), and returns a clean sorted subdomain list.

## Options

| Flag | Default | Description |
|------|---------|-------------|
| `--domain` | required | Target domain to scan |
| `--include-expired` | false | Include expired certificates |
| `--json` | false | Output JSON array |
| `--depth N` | 0 (all) | Max subdomain depth (1 = single-level subdomains only) |
| `--timeout N` | 15 | Request timeout in seconds |
