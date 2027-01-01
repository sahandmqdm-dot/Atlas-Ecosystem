# ATLAS Public Core Release Readiness — 2027-01-01

## Scope and isolation

Preparation is occurring in the isolated worktree `atlas-public-prep-20270101` on branch `prep/public-core-20270101`, based on umbrella commit `4ef03f8718aac139bfa2d2c7bb6fb090b150536f`. Production repositories, services, databases, collectors, and backups have not been changed by this preparation.

No merge to Main, deployment, or live execution is part of this mission. The dedicated branch is the only permitted publication target.

## Public boundary

- Public submodules: AtlasTrading and ChartAnalyzer only.
- Private gitlinks removed from the public umbrella index; the two public gitlinks remain pinned.
- `.gitmodules` contains only the two public repository URLs.
- Local private working copies remain ignored in this isolated worktree; they are not part of the public index.
- `ecosystem.lock.json` and `docs/ECOSYSTEM_MIGRATION.md` have been rewritten as public-safe documents without internal PR state or local machine paths.
- A local backup-duplicate inventory is kept outside the public worktree; no market data or backup was deleted by this release preparation.

## Target topology

- VPS: Nobitex Margin collection and durable incremental transfer spool only.
- Windows: canonical ATLAS SSoT, data quality/PIT, analysis, paper ledger, dashboard, and consumer APIs.
- Universe: BTCUSDT, ETHUSDT, ZECUSDT, SOLUSDT, XRPUSDT, NEARUSDT.
- Futures: confirmation only.
- Safety: PAPER_ONLY=true, DRY_RUN=true, MONITORING_ONLY=true, live_trading_enabled=false, execution_authorized=false.
- Invalid, stale, backfilled, or lineage-unverified inputs must yield WAIT/UNAVAILABLE.

## Verified evidence

- Python 3.12 clean Windows environment created from scratch.
- Hash-verified install from `requirements-unified.lock`: passed.
- `pip check`: no broken requirements.
- Public Core tests: 11 passed.
- AtlasTrading tests: 1067 passed.
- ChartAnalyzer tests: 754 passed, 2 skipped, 1 existing NumPy datetime64 timezone warning.
- Atlas ASGI import: passed; Starlette application; 19 routes.
- Exact public submodule pin verification: passed for both repositories.
- Anonymous clean HTTPS clone at branch commit d435660 passed with credential prompts disabled; only the two public submodules initialized, exact pins verified, no private gitlinks present, and Public Core tests passed (11/11).
- `git diff --check`: passed.
- The lock was generated with package hashes from the unified compatibility input; SHA-256: `6cfc7ae26a9ba953309a6c8576f9b10120a379d8a5c84dc9ccccec8a7c3f2ff7`.

## Remaining release gates

1. Complete a full secret/credential scan over the exact public tree and review historical commits for unintended private material.
2. Confirm every tracked path and public repository history excludes private source, populated environment files, databases, WAL/SHM, market data, snapshots, event journals, and backups.
3. Complete VPS-to-Windows transfer fault-injection, ACK idempotency, and SQLite contention tests.
4. Complete isolated backup-restore and reboot/recovery drills.
5. Re-certify PIT independently for exactly 168 hours UTC and at least 98% coverage across the six Nobitex Margin symbols, with separate lineage and clock certification.

## Trading and PIT status

PIT remains NOT CERTIFIED until the independent 168h coverage, lineage, and clock gates pass. The latest previously reported weighted global 168h coverage was 94.2%, below the 98% target; this is historical evidence, not a current certification. No operational directional signal may be promoted from this state. Invalid or insufficient evidence must remain WAIT / UNAVAILABLE.

## Publication status

The dedicated public branch is pushed and PR #8 remains Draft. Anonymous clone and public-submodule pin validation passed at commit d435660. No merge to Main, deployment, production restore, PIT certification, or live-data conformance is claimed. Main merge and deployment remain out of scope.
