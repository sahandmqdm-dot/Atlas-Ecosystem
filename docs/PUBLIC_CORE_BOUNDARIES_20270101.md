# Public Core Boundaries

## Public core contents
- AtlasTrading canonical data authority source pin.
- ChartAnalyzer consumer source pin.
- Public lock manifest and Windows pin initialization/verification scripts.
- Documentation for safety, topology, install and acceptance criteria.

## Excluded private components
- APEX-Quant
- Trading-Market-Data-Contracts
- FuturesForecastEngine

These repositories remain private. This release does not change their visibility, copy their source, or expose their issue/PR history. A future public contract package must be independently reviewed, versioned, and tested before replacing the private contract dependency.

## Runtime separation
No production database, market event archive, raw payload, snapshot, WAL/SHM, populated environment file, API token, SSH key, log, or backup is part of this source bundle.

## Acceptance
- Anonymous clone of umbrella succeeds.
- Public initialization fetches only the two public pinned repositories.
- Pin verification passes.
- Public checkout contains no private gitlink requirement in its public initialization path.
- Secret and runtime-data scans pass.
- A clean Windows install and read-only smoke test pass.
- Paper-only safety assertions pass.
