# Unified Runtime Decision — 2027-01-01

## Requirement
ATLAS is delivered as one Windows-hosted runtime with one Python environment, one central configuration surface, one canonical database, and one service lifecycle owner per process. VPS remains a collection/transfer edge only.

## Resolver evidence
A combined pip resolution of the current AtlasTrading and ChartAnalyzer requirements fails because AtlasTrading pins `pandas>=2.2,<3` while ChartAnalyzer declares `pandas>=3.1.1`. This is a declared dependency conflict, not yet proof that the source code requires two Pandas major versions.

## Candidate resolution for isolated compatibility testing
Use the AtlasTrading-compatible Pandas 2.x line (initial candidate 2.3.3) and NumPy 2.6.x, then test ChartAnalyzer's actual imports, indicator calculations, CSV paths, backtests, and full test suite against that environment. If tests pass, update only the public preparation copy's ChartAnalyzer lower bound to the tested compatible range and generate a single combined lock. If tests fail due a demonstrated API dependency, patch only the smallest incompatible call in the isolated preparation copy and add regression coverage.

## Release gate
No runtime/production dependency change until a clean one-environment install, full tests for both components, paper-only safety assertions, and API smoke tests pass. No second virtual environment is part of the target design.

## Second resolver finding
The first compatibility candidate still exposed a second declared conflict: AtlasTrading requires `pytest>=8,<9`, while ChartAnalyzer requires `pytest>=9.2.0`. This is a development/test dependency conflict, not a runtime dependency conflict. The unified candidate must use one pytest line (candidate 9.2.x) and run both repositories' full test suites. Any adjustment remains confined to this preparation copy until test evidence exists.
