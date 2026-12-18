# Atlas Ecosystem

Private umbrella repository for reproducible checkout of the Atlas / APEX-Quant / ChartAnalyzer ecosystem and its shared draft data contracts.

## Architecture

- **AtlasTrading** is the canonical market-data authority and system of record.
- **Trading-Market-Data-Contracts** contains draft, exchange-neutral schemas and conformance tests; it is not production-certified until validated against live Atlas payloads and both consumers.
- **APEX-Quant** and **ChartAnalyzer** consume Atlas through versioned contracts and APIs.
- Component repositories retain independent histories and CI; this repository pins exact commits as Git submodules.

## Clone the complete pinned baseline

```powershell
git clone --recurse-submodules https://github.com/sahandmqdm-dot/Atlas-Ecosystem.git
cd Atlas-Ecosystem
./scripts/verify-pins.ps1
```

APEX-Quant and Trading-Market-Data-Contracts are private. The GitHub identity used for cloning must have read access to both. Never put tokens in URLs or files; use Git Credential Manager or `gh auth setup-git`.

## Safety and migration boundary

Runtime databases, market-history archives, secrets, browser profiles, logs, caches, and local backups are excluded from Git. See `docs/ECOSYSTEM_MIGRATION.md`. Default execution remains DRY_RUN / paper-only; this umbrella does not enable live order submission.

FuturesForecastEngine and QuantCommandCenter remain pending source/data separation and security review. Database backup/restore and clean-machine recovery are not yet certified.
