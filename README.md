# Atlas Ecosystem

Private umbrella repository for reproducible checkout of the Atlas / APEX-Quant / ChartAnalyzer trading ecosystem.

## Architecture

- **AtlasTrading** is the canonical market-data authority and system of record.
- **APEX-Quant** and **ChartAnalyzer** consume Atlas through versioned contracts and APIs.
- Component repositories retain independent histories and CI; this repository pins exact commits as Git submodules.

## Clone the complete baseline

```powershell
git clone --recurse-submodules https://github.com/sahandmqdm-dot/Atlas-Ecosystem.git
cd Atlas-Ecosystem
./scripts/verify-pins.ps1
```

APEX-Quant is private. The GitHub identity used for cloning must have read access. Never put tokens in URLs or files; use Git Credential Manager or `gh auth setup-git`.

## Safety and migration boundary

Runtime databases, market-history archives, secrets, browser profiles, logs, caches, and local backups are excluded from Git. See `docs/ECOSYSTEM_MIGRATION.md`. Default execution remains DRY_RUN / paper-only; this umbrella does not enable live order submission.

The local-only components Trading-Market-Data-Contracts, FuturesForecastEngine, and QuantCommandCenter remain pending security and integration review. Database backup/restore and clean-machine recovery are not yet certified.
