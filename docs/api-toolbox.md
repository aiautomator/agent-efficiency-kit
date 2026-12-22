# API Toolbox

API Toolbox is a free-first, local-first API discovery and review module for Agent Efficiency Kit. It turns entries discovered in [Public APIs](https://github.com/public-apis/public-apis) and other sources into a small, searchable catalogue with evidence about pricing, authentication, usage terms, data sensitivity, security notes, and manual tests.

## What the first MVP does

- Stores API metadata in `data/api_catalog.json` using a versioned JSON schema.
- Lists, filters, searches, and displays catalogue entries offline.
- Adds APIs as `candidate` records rather than implying that a directory listing is an endorsement.
- Records verified pricing/authentication/commercial-use facts and evidence URLs.
- Records a human-performed test result without making a network request itself.
- Shows approval blockers and requires explicit `--confirm` before approval.
- Rejects non-HTTPS links and embedded URL credentials, rejects unknown catalogue fields (including secret-like fields), and refuses to follow a catalogue symlink.
- Uses only the Python standard library. It does not install API clients, call API endpoints, execute third-party code, or store API credentials.

## Quick start

Python 3.10+ is required. From the repository root:

```bash
python3 scripts/api_toolbox.py list
python3 scripts/api_toolbox.py search weather
python3 scripts/api_toolbox.py show open-meteo
python3 scripts/api_toolbox.py review open-meteo
python3 scripts/api_toolbox.py validate
```

Use `--catalog PATH` before the subcommand to work with a separate local catalogue:

```bash
python3 scripts/api_toolbox.py --catalog ./my-api-catalog.json list
```

## Review lifecycle

`candidate` → human evidence gathering → recorded manual test → `review` → explicit `approve --confirm` → `approved`.

An API cannot pass the approval gate while its official documentation, terms, authentication requirements, pricing status, commercial-use rights, data sensitivity, security notes, verification date, evidence links, or successful test evidence are missing. Entries with restricted or prohibited commercial use cannot be approved for general commercial reuse. `approved` means the recorded checklist passed at that point in time; it is not a security certification, a guarantee of uptime, or legal advice.

## Initial examples

The starter catalogue includes three **candidates**, not approved integrations:

- Open-Meteo: its official free API is limited to non-commercial use. The provider publishes request limits and requires attribution for data. Do not use its free tier in a paid or ad-supported SaaS without obtaining suitable commercial terms. See [terms](https://open-meteo.com/en/terms) and [pricing](https://open-meteo.com/en/pricing).
- NASA POWER: its official documentation describes globally available solar and meteorological data. Authentication and intended-use details remain unverified in the starter record. See [API docs](https://power.larc.nasa.gov/docs/services/api/) and [getting started](https://power.larc.nasa.gov/docs/tutorials/api-getting-started/).
- NHTSA vPIC: the official FAQ says no registration is required and public access is free, but traffic is rate-controlled. Commercial-use suitability for a particular product still needs review. See [API documentation](https://vpic.nhtsa.dot.gov/api/) and [FAQ](https://vpic.nhtsa.dot.gov/api/Home/Index/FAQ).

Starter records are dated 2026-12-22 and should be rechecked before integration. They are examples to show how evidence and unknowns are tracked, not recommendations to integrate all three.

## CLI reference

```text
list [--status candidate|approved] [--category NAME]
search QUERY [--status candidate|approved]
show API_ID
add --id ... --name ... --category ... --description ... --provider-url ... --docs-url ... [metadata options]
set API_ID --field KEY=VALUE [--field KEY=VALUE ...]
record-test API_ID --status passed|failed|skipped --notes TEXT --evidence-url HTTPS_URL
review API_ID
approve API_ID --confirm
validate
```

`record-test` does not send a request. A human must perform any permitted safe test separately and record a non-secret evidence URL. Never place API keys, OAuth tokens, passwords, cookies, or signed URLs in the catalogue or evidence links.

## Security model and non-goals

The catalogue is a local evidence register, not a live API proxy or security scanner. Provider pages and third-party API directories are untrusted input. Review official docs, terms, privacy/data-retention policies, security documentation, rate limits, licences, and status pages. Inspect third-party SDKs and MCP servers before installation. Store secrets only in an appropriate server-side secret manager. Do not send personal/sensitive data to an API without a separate privacy and security review.

The MVP does not crawl websites, automatically test arbitrary URLs, monitor uptime, run third-party code, validate a provider's legal claims, or certify APIs as safe. Those capabilities should only be added with explicit security controls and tests.
