# ATLAS Public Core

A reproducible, read-only source baseline for the ATLAS market-data ecosystem. AtlasTrading owns canonical market data; ChartAnalyzer consumes its read-only interfaces. The VPS is a collection and durable-transfer edge. Windows remains the canonical host for the central store, PIT evaluation, analytics, paper ledger, dashboard, and consumer APIs.

## Architecture

```text
Nobitex Margin — six agreed symbols
        |
        v
VPS collector + durable transfer spool
        |
        v
Incremental, acknowledged transfer
        |
        v
Windows ATLAS SSoT — canonical store
        |
        +--> Read-only analysis and signal evaluation
        +--> Paper ledger
        +--> read-only monitoring dashboard
        +--> Read-only consumer APIs
```

External Futures data is confirmation-only. It never replaces Nobitex Margin as the primary source.

## Supported market universe

BTCUSDT, ETHUSDT, ZECUSDT, SOLUSDT, XRPUSDT, NEARUSDT — Nobitex Margin.

## Safety invariants

- `PAPER_ONLY=true`
- `DRY_RUN=true`
- `MONITORING_ONLY=true`
- `live_trading_enabled=false`
- `execution_authorized=false`
- No order submission or account-write integration.
- Stale, backfilled, missing-lineage, or untrusted-clock inputs must yield WAIT / UNAVAILABLE.
- PIT window is exactly 168 hours UTC; target coverage is at least 98%. Coverage, lineage, and clock certification remain separate gates.
- Runtime databases, snapshots, WAL/SHM, market history, logs, populated environment files, and credentials never belong in Git.

## Public source checkout

The public core intentionally includes only the public AtlasTrading and ChartAnalyzer source pins. Other private components are excluded from this public source bundle and are not vendored.

Windows PowerShell:

```powershell
git clone https://github.com/sahandmqdm-dot/Atlas-Ecosystem.git
Set-Location Atlas-Ecosystem
./scripts/init-public-core.ps1
./scripts/verify-public-core.ps1
```

The exact component revisions are recorded in `public-core.lock.json`. Initialization fetches only the two public repositories.

## Reproducible Windows environment

Use Python 3.12 and a dedicated environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements-unified.lock
python -m pip check
python -m pytest -q tests
python -m pytest -q modules/AtlasTrading
python -m pytest -q modules/ChartAnalyzer
```

The unified dependency lock is hash-pinned. Do not regenerate it from a production or unrelated developer environment.

## Operational topology and recovery

- VPS: collection, durable local spool, retryable incremental transfer.
- Windows: canonical data store, data quality, PIT evaluation, analysis, paper ledger, dashboard, and read-only APIs.
- A service must have one restart owner. Do not combine duplicate service managers.
- Transfer ACK is accepted only after destination commit and read-back verification.
- Collector failures, SQLite contention, stale heartbeats, transfer lag, disk pressure, clock trust, and per-symbol freshness must be observable.
- Backup and restore must use a consistent SQLite backup method and a verified restore drill.

A successful source checkout or unit-test run does not certify live data, PIT eligibility, consumer integration, or strategy performance. PIT, lineage, clock, transfer recovery, backup restore, and read-only integration require separate evidence.
