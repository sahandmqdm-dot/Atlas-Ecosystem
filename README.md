# Atlas Ecosystem

Private umbrella repository for a reproducible, pinned source checkout of the Atlas quantitative trading ecosystem.

> **Current release state:** source bundle is assembled and submodule pins are validated by CI. It is not yet a production-certified deployment. Runtime data, local-only QuantCommandCenter, consumer conformance, and clean-machine recovery remain outside the certified baseline.

## System architecture

```text
Exchange / market providers
          |
          v
   AtlasTrading
   canonical data authority
   validation + Clock Authority
   market context API (read-only)
          |
          +------------------------------+
          |                              |
          v                              v
Trading-Market-Data-Contracts      Consumer applications
draft schemas + conformance       +-- APEX-Quant (private)
          |                       +-- ChartAnalyzer (public)
          |                              |
          +------------------------------+
                                         |
                                         v
                              FuturesForecastEngine
                              research-only evaluation
```

- **AtlasTrading** is the canonical market-data authority and system of record.
- **Trading-Market-Data-Contracts** is the exchange-neutral schema/conformance layer. It remains draft until tested against real Atlas gateway payloads and both consumers.
- **APEX-Quant** and **ChartAnalyzer** consume Atlas data through versioned APIs/contracts. They must not create competing canonical collectors.
- **FuturesForecastEngine** is a research-only evaluator. It has no account, order, or execution authority and has no demonstrated trading edge.
- Each component keeps its own Git history and CI. This umbrella records exact submodule commit pins; it is not a flattened copy of their files.

## Reconstruct the pinned source baseline

### Windows PowerShell

```powershell
git clone --recurse-submodules https://github.com/sahandmqdm-dot/Atlas-Ecosystem.git
Set-Location Atlas-Ecosystem
./scripts/verify-pins.ps1
```

### Linux / macOS / Termux

```bash
git clone --recurse-submodules https://github.com/sahandmqdm-dot/Atlas-Ecosystem.git
cd Atlas-Ecosystem
git submodule status --recursive
python - <<'PY'
import json, subprocess
from pathlib import Path
m = json.loads(Path("ecosystem.lock.json").read_text())
for item in m["repositories"].values():
    actual = subprocess.check_output(
        ["git", "-C", item["path"], "rev-parse", "HEAD"], text=True
    ).strip()
    if actual != item["ref"]:
        raise SystemExit(f"PIN MISMATCH {item['path']}: {actual} != {item['ref']}")
    print("OK", item["repository"], actual)
PY
```

The APEX-Quant, Trading-Market-Data-Contracts, and FuturesForecastEngine submodules are private. The GitHub identity used for clone must have read access to them. Use Git Credential Manager or `gh auth setup-git`; never embed tokens in clone URLs, scripts, or files.

## Repository layout

- `modules/AtlasTrading`
- `modules/APEX-Quant`
- `modules/ChartAnalyzer`
- `modules/Trading-Market-Data-Contracts`
- `modules/FuturesForecastEngine`
- `ecosystem.lock.json`: canonical pin and readiness manifest
- `scripts/verify-pins.ps1`: Windows submodule pin verifier
- `docs/ECOSYSTEM_MIGRATION.md`: migration, data and recovery boundaries
- `.github/workflows/manifest-check.yml`: CI verification of manifest, gitlinks and submodule URLs

## Safety boundaries

- Default execution remains `DRY_RUN` / paper-only.
- Live order submission is disabled; the umbrella does not enable it.
- A Kill Switch is required by the system design.
- Binance is excluded.
- Secrets, populated environment files, exchange keys, runtime databases, market-history archives, browser profiles, logs, caches and backups must stay out of Git.
- SQLite backup/restore tooling is included, but a real operational database restore drill has not yet been certified.

## Explicitly not included in this release baseline

- **QuantCommandCenter:** local-only; source/runtime/backup separation and security review are pending. It is intentionally not pinned or published here.
- **AtlasTrading-MobileBase:** retained as a separate worktree; only selectively reviewed code has been recovered into Atlas.
- **ChartAnalyzer PR #84:** remains Draft due to large-scale deletion/replacement risk. Do not treat the feature branch as the current pinned ChartAnalyzer release.
- **Atlas PR #8:** provider-route correction has been merged into Atlas main; the umbrella pin is being advanced to that exact commit in the current integration update.

## Readiness

A successful umbrella CI proves that the manifest matches the recorded Git submodule pointers. It does **not** prove that every service starts, provider data is live, consumer integration is complete, or a trading edge exists. See the migration guide and each component's own test/build instructions.
