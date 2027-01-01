# ATLAS Public Core — Clone, Install and Recovery Boundaries

## 1. Scope

This repository publishes a public source baseline containing the AtlasTrading canonical market-data authority and the ChartAnalyzer consumer. The public bundle is deliberately narrower than the complete private development ecosystem. Private components are not vendored, their visibility is not changed, and their source or operational records are not copied into this repository.

The source bundle does not contain production databases, market-history archives, Android runtime state, credentials, deployment secrets, or operational backups.

## 2. Canonical architecture

AtlasTrading is the single source of truth for canonical market data. It owns collection contracts, source validation, timestamps, quality gates, market context, and read-only data APIs.

ChartAnalyzer consumes AtlasTrading interfaces. Downstream consumers must not create competing canonical market-data collectors or independent copies of the authoritative database.

The VPS is a collection and durable-transfer edge. Windows remains the canonical host for the central store, PIT evaluation, analysis, paper ledger, dashboard, and consumer APIs.

## 3. Public clone and pin verification

The public source baseline contains only the two public submodules recorded in `public-core.lock.json`.

Windows PowerShell:

```powershell
git clone https://github.com/sahandmqdm-dot/Atlas-Ecosystem.git
Set-Location Atlas-Ecosystem
./scripts/init-public-core.ps1
./scripts/verify-public-core.ps1
```

The initialization script fetches only the public submodules listed in the manifest and verifies their exact pinned revisions. It does not initialize private components.

## 4. Reproducible Windows environment

Use Python 3.12 and a dedicated virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements-unified.lock
python -m pip check
python -m pytest -q tests
python -m pytest -q modules/AtlasTrading
python -m pytest -q modules/ChartAnalyzer
```

The lock is generated with package hashes. Do not replace it with an unpinned `pip freeze` from an unrelated or production environment. Dependency compatibility adjustments in this public preparation are validated against the pinned source commits and must not be copied into production without a separate review.

## 5. Runtime safety

The public manifest asserts:

- `PAPER_ONLY=true`
- `DRY_RUN=true`
- `MONITORING_ONLY=true`
- `live_trading_enabled=false`
- `execution_authorized=false`

This source publication does not enable order submission, account-write access, deployment, or live trading. Stale, missing, backfilled, lineage-invalid, or untrusted-clock inputs must produce WAIT / UNAVAILABLE.

The PIT evaluation window is exactly 168 hours UTC. The target is at least 98% coverage across the six agreed Nobitex Margin symbols. Coverage, lineage, and clock certification are separate gates; a source checkout or passing unit test does not certify PIT eligibility.

## 6. Data preservation and recovery

Runtime SQLite databases and market-history datasets are never stored in Git. For each data store, record its authoritative path, owning process, schema version, last successful write, provenance, file size, and checksum.

Use SQLite's online backup API or another transactionally consistent method. Restore only to a new staging path; run `PRAGMA integrity_check` and application-level validation; compare row counts, ranges, and checksums where appropriate. Preserve the source and all recovery copies until the restored copy has been independently validated and separately backed up.

Never delete or rewrite market data, snapshots, event journals, WAL/SHM files, PIT evidence, or the only known recoverable copy as part of source cleanup.

## 7. Operational acceptance gates

A successful public clone and test run do not certify unattended operation. Separate evidence is required for:

- VPS-to-Windows transfer interruption, idempotent ACK recovery, and SQLite contention.
- One restart owner per service and successful reboot/recovery drills.
- Backup restore in isolated staging.
- Independent 168h PIT coverage, lineage, and clock certification.
- Read-only signal-to-paper-ledger-to-dashboard integration.
- Stale-data and missing-lineage fail-closed behavior.

Until those gates pass, this is a public source baseline, not a production-readiness or trading-performance certification.
