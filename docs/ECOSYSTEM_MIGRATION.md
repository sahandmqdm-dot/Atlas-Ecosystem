# Migration and Recovery

## Scope

This umbrella pins AtlasTrading, APEX-Quant, ChartAnalyzer, and the draft Trading-Market-Data-Contracts repository. It does not yet contain or certify every local-only tool, runtime database, market-history archive, or Android deployment state.

## Architecture

AtlasTrading is the single source of truth for canonical market data. Trading-Market-Data-Contracts defines exchange-neutral schemas and conformance tests, but remains draft until mapped to live Atlas gateway payloads and validated by APEX and ChartAnalyzer. Downstream applications consume Atlas interfaces; do not create competing canonical collectors.

## Reconstruct on a new machine

1. Install Git and the runtime versions documented in each component repository.
2. Authenticate to GitHub. APEX-Quant and Trading-Market-Data-Contracts are private and require read permission.
3. Run `git clone --recurse-submodules https://github.com/sahandmqdm-dot/Atlas-Ecosystem.git`.
4. Run `./scripts/verify-pins.ps1` in PowerShell.
5. Read each component README and install dependencies in isolated environments.
6. Configure secrets through a local secret manager or protected environment variables. Never commit populated `.env` files or tokens.
7. Start Atlas first; validate health, Clock Authority, data quality, and API contract.
8. Validate the draft contracts against actual Atlas payloads before wiring consumers.
9. Connect APEX and ChartAnalyzer to the compatible Atlas API.
10. Keep execution in DRY_RUN / paper-only mode and verify the Kill Switch.

## Data backup / restore

Runtime SQLite databases and market-history datasets are not stored in Git. For each database, record authoritative path, owner process, schema version, timestamp, integrity check, and SHA-256. Use SQLite backup API or another transactionally consistent mechanism; restore to staging, run `PRAGMA integrity_check` plus application-level validation, then promote. Preserve the source until the restored copy is validated and backed up independently.

Secrets, exchange keys, VPN credentials, browser profiles, logs, caches, runtime files, and backups must stay out of source control.

## Excluded work

- Atlas PR #6: validated market context API, open and not merged.
- Atlas PR #7: migration manifest/runbook, CI passed, not merged.
- ChartAnalyzer PR #84: draft, 372 commits ahead / 5 behind the reviewed main baseline; requires deletion inventory, parity/security review, and full tests before merge.

## Local-only components requiring separate review

- FuturesForecastEngine: research-only source with local SQLite/CSV data; 68 local tests pass. Its code must be separated from data, logs and backup copies, and dependency metadata must be made reproducible before publication.
- QuantCommandCenter: dashboard source mixed with backups/runtime; 20 local tests pass. Perform security and scope review; exclude browser profiles, caches, logs, runtime state and backups.
- AtlasTrading-MobileBase: preserve the detached worktree; only selectively recovered MarketContext is in Atlas PR #6. Do not wholesale-copy legacy mobile_server.py/provider_snapshot.py without review.

## Acceptance criteria

- [ ] Recursive clone succeeds and all four pins match the manifest.
- [ ] Clean-machine dependency installation succeeds.
- [ ] Atlas health, clock, and data-quality checks pass.
- [ ] Draft contracts match actual Atlas payloads and pass consumer conformance tests.
- [ ] APEX and ChartAnalyzer consume the intended Atlas contract.
- [ ] Tests, lint, and build pass for every component.
- [ ] SQLite backup restores and passes integrity/application checks.
- [ ] Secrets are absent from Git and logs.
- [ ] DRY_RUN and Kill Switch are verified.

The ecosystem is not migration-certified until all acceptance items have recorded evidence.
