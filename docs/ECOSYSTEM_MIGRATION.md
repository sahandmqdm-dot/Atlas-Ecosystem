# Ecosystem Migration and Recovery Guide

## 1. Scope and release boundary

This repository is a reproducible source bundle for five independently versioned Git repositories: AtlasTrading, APEX-Quant, ChartAnalyzer, Trading-Market-Data-Contracts, and FuturesForecastEngine.

It does not contain or certify every local-only tool, production database, market-history archive, Android runtime state, or deployment secret. The exact source revisions are recorded in `ecosystem.lock.json` and as Git submodule pointers.

## 2. Canonical architecture

AtlasTrading is the single source of truth for canonical market data. It owns collection, source validation, timestamps, quality gates, market context, and read-only data APIs.

Trading-Market-Data-Contracts defines exchange-neutral schemas and conformance tests. It remains a draft until:
1. Actual Atlas gateway payloads are captured and mapped.
2. Required/optional fields, units, timestamps, nullability and freshness semantics are validated.
3. APEX-Quant and ChartAnalyzer pass consumer conformance tests against the same contract version.

APEX-Quant and ChartAnalyzer consume Atlas interfaces. Do not add independent canonical collectors to downstream applications. FuturesForecastEngine is a research-only evaluator and cannot authorize trades or replace APEX governance/risk controls.

## 3. Clone and verify

1. Install Git and the runtime versions documented in each component repository.
2. Authenticate to GitHub. APEX-Quant, Trading-Market-Data-Contracts and FuturesForecastEngine are private.
3. Clone recursively:
   `git clone --recurse-submodules https://github.com/sahandmqdm-dot/Atlas-Ecosystem.git`
4. Run `./scripts/verify-pins.ps1` on Windows PowerShell.
5. On Linux/macOS/Termux, verify each submodule HEAD against `ecosystem.lock.json` (see README).
6. Install each component in an isolated environment, following its own README and lock/dependency files.
7. Run component CI/test commands before starting services.

Never place tokens in Git URLs, source files, command history, logs, or committed environment files. Use Git Credential Manager, `gh auth setup-git`, or a protected secret manager.

## 4. Recommended startup and integration order

1. Start Atlas in read-only / DRY_RUN mode.
2. Verify Atlas health and API bind configuration. Non-loopback binding must require a strong token and TLS.
3. Verify Clock Authority journal integrity, independent-source quorum, freshness and ingestion gate. A diagnostic clock measurement alone is not PIT certification.
4. Verify provider payload timestamps, source identity, symbol mapping, OHLCV availability, spread, order book, mark/index/funding/OI coverage and stale/gap handling. Do not infer provider capability from a provider name alone.
5. Validate Market Context API responses for Spot and Futures. Spot must not advertise derivatives-only risk capabilities.
6. Validate the draft contracts against actual Atlas payloads.
7. Run APEX and ChartAnalyzer consumer conformance tests against the exact contract/API versions.
8. Keep execution disabled. Confirm DRY_RUN, risk authorization false, order submission false, and Kill Switch behavior before any separate operational approval.

The Market Context API is read-only. It does not imply provider health or guarantee that a provider is reachable at runtime.

## 5. Data and recovery boundaries

Runtime SQLite databases and market-history datasets are not stored in Git. For each data store, inventory:
- Exact authoritative path and owning process.
- Schema/version and data retention policy.
- Last successful write and clock/source provenance.
- File size and SHA-256.
- SQLite integrity result and backup timestamp.

Use SQLite's online backup API or another transactionally consistent mechanism. Restore only to a new staging path; run `PRAGMA integrity_check` and application-level validation; compare row counts/ranges/checksums where appropriate; then promote through a documented change. Preserve the source until the restored copy is independently validated and backed up. The recovery utility intentionally does not discover databases, stop writers, prune files, or modify live databases.

Never commit secrets, keys, populated .env files, runtime databases, market-history archives, browser profiles, logs, caches, or backups.

## 6. Android / Windows topology

Windows is the intended central source repository and primary data store. Android/Termux is a secondary collection/monitoring/failover node. Do not assume that a phone is a full substitute for the Windows data store or that failover is safe merely because a health endpoint responds.

Before enabling automatic failover, validate:
- Single-writer/lease behavior and split-brain prevention.
- Clock Authority and monotonic freshness checks.
- Durable queue/checkpoint semantics and replay idempotency.
- Recovery-to-primary only after sustained health and data parity.
- Power, network, storage and process restart behavior under real outage tests.

The current umbrella does not certify these operational drills.

## 7. Local-only components and open review

- QuantCommandCenter: local source is mixed with runtime/backups; 20 local tests were reported passing. It needs a targeted secret/config audit and source/runtime separation before publication.
- AtlasTrading-MobileBase: preserve the detached worktree. Only selectively reviewed functionality should be recovered; do not wholesale-copy legacy mobile_server.py or provider_snapshot.py.
- ChartAnalyzer PR #84: Draft; deletion inventory, feature parity, security review, clean-machine tests and migration/rollback evidence are required before merge.
- Atlas PR #8: provider route metadata correction passed Python 3.12 and full repository CI, then merged. The umbrella pin is being advanced to the merge commit in this integration update.

## 8. Acceptance gates for production-readiness

- [ ] Recursive clone works with least-privilege GitHub access.
- [ ] All five submodule pins match the manifest.
- [ ] Clean-machine dependency install and builds pass for every component.
- [ ] Atlas API, Clock Authority and data-quality gates pass with real provider evidence.
- [ ] Provider capability claims match implemented adapters and live payload tests.
- [ ] Contract schemas match real Atlas gateway payloads.
- [ ] APEX and ChartAnalyzer pass consumer conformance and integration tests.
- [ ] All component CI checks are green on the exact pinned commits.
- [ ] SQLite restore drill passes in isolated staging and application-level validation.
- [ ] Windows primary / Android failover drills pass with split-brain and recovery tests.
- [ ] Secrets and runtime data are absent from Git.
- [ ] DRY_RUN, risk authorization disabled, order submission disabled and Kill Switch are verified.
- [ ] ChartAnalyzer consolidation is reviewed and approved independently.

Until all relevant gates have evidence, the source bundle is reproducible but not certified for unattended production trading.
