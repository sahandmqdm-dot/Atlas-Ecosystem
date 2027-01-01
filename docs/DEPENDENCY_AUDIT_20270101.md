# Public Core Dependency Audit — 2027-01-01

## Original conflicts

- AtlasTrading declared `pandas>=2.2,<3`.
- ChartAnalyzer's source manifest declared `pandas>=3.1.1`.
- AtlasTrading declared `pytest>=8,<9`, while ChartAnalyzer declared `pytest>=9.2.0`.
- These were resolver conflicts. They did not, by themselves, prove that the ChartAnalyzer source required Pandas 3.x.

## Isolated compatibility resolution

A public-preparation-only compatibility profile was created for the exact public source pins:

- AtlasTrading: `1387aa05e12cb4e08f1b8005f33bdff42ea615c8`.
- ChartAnalyzer: `7748792a67568d34d9584d03cf528cfdf8a95ac5`.
- Python: 3.12.
- NumPy: 2.6.0.
- Pandas: 2.3.3.
- pytest: 9.2.0.

The unified requirements input resolves both components against one Pandas 2.x environment. The generated `requirements-unified.lock` is hash-pinned using pip-tools; it is not a raw `pip freeze` copied from a production machine.

## Clean validation evidence

A new Windows Python 3.12 virtual environment was created from scratch and installed with:

```powershell
python -m pip install --require-hashes -r requirements-unified.lock
python -m pip check
```

Results:

- Hash-verified clean install: passed.
- `pip check`: no broken requirements.
- Public Core tests: 11 passed.
- AtlasTrading tests: 1067 passed.
- ChartAnalyzer tests: 754 passed, 2 skipped.
- ChartAnalyzer emitted one existing NumPy datetime64 timezone-representation warning.
- Atlas ASGI import: passed; application type Starlette; 19 routes.
- Exact public submodule pin verification: passed.

This evidence validates the isolated public preparation environment only. It does not authorize dependency changes in production or prove runtime/provider conformance.

## Remaining review

- Run an anonymous clean clone against the pushed public branch and initialize only its public submodules.
- Verify CI on the exact branch commit.
- Complete secret/runtime-data scanning before publication.
- Keep production, transfer, PIT, clock, and database state untouched by this dependency work.
