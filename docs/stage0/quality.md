# Stage 0 actual quality checks

25 December 2026, Linux x86_64 CPython 3.12.16 and uv 0.13.15.
Lock SHA-256: `7bdfd36f579a73e41213d4feac007a737a728f4a79248a67c0ec780545d343f2`.

| Command | Result |
|---|---|
| uv lock --check | Exit 0; 75 packages resolved |
| uv sync --frozen --no-dev (fresh core environment) | Exit 0; core imports and absence of mcp verified |
| uv sync --frozen --extra protocol | Exit 0 |
| pytest -q -W error --junitxml=results.xml | 5 passed in 4.47 s; zero skipped |
| mypy | Success, no issues found in 3 source files |
| ruff check src tests/contract | All checks passed |
| ruff format --check src tests/contract | 3 files already formatted |
| python -m compileall -q src tests/contract | Exit 0 |
| pip-audit --local --format json | Exit 0, no known vulnerabilities reported in 71 audited installed packages. One local package missing from PyPI skipped. |

Five collected cases: stdio discovery/outputs/cancellation, HTTP discovery/outputs/boundaries,
startup rollback, async sentinel, HTTP cancellation. Some cases contain several assertions.
Review raw results via `uv run --no-sync pytest -s -W error`. Run in a trusted local environment.
The JSON advisory snapshot is adjacent. No benchmark was run. CI workflow configured for both
OSes; runner execution remains pending until observed. No test skip is accepted by the workflow.
