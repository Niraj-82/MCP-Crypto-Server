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
The JSON advisory snapshot is adjacent. No benchmark was run. CI workflow executes both OSes.
No test skip is accepted by the workflow. See hosted runs below.

## First hosted matrix

[Run 51724331708](https://github.com/Niraj-82/MCP-Crypto-Server/actions/runs/51724331708)
at commit 709ea07b8f6f49e7ddee42708b8c28db06234563 completed successfully on Ubuntu
(CPython 3.12.16, 5 passed in 3.13 s) and Windows Server 2025 (CPython 3.12.10,
5 passed in 3.52 s). Both core and protocol installs, lint, formatting, typing,
case count/no-skip assertion and pip-audit succeeded.

Windows printed SHA-256 a48a8bb60286d8b6fe4d47c250c8546e8c5bbe50e071b530964d84dcc4842367;
locally converting the LF lock to CRLF reproduced this exact hash. The dependency
semantics match but FZ1 requires byte equality. The second commit enforces LF on
uv.lock via .gitattributes and adds a direct tracked-byte equality assertion before
sync. The second matrix must establish G1 closure.

## Final hosted confirmation

[Run 51724564079](https://github.com/Niraj-82/MCP-Crypto-Server/actions/runs/51724564079)
at tested commit b5062a557b354142b3641549d4e395885c9983e5. Retrieved both job logs and
step conclusions. Both jobs concluded success.

| Job | Interpreter | Test result | Lock check | Remaining checks |
|---|---|---|---|---|
| [Ubuntu 159899012137](https://github.com/Niraj-82/MCP-Crypto-Server/actions/runs/51724564079/job/159899012137) | 3.12.16 | 5 passed in 3.62 s | Exact bytes | All passed |
| [Windows 159899012602](https://github.com/Niraj-82/MCP-Crypto-Server/actions/runs/51724564079/job/159899012602) | 3.12.10 | 5 passed in 2.28 s | Exact bytes | All passed |

Both jobs reported lock SHA-256 `7bdfd36f579a73e41213d4feac007a737a728f4a79248a67c0ec780545d343f2`.
The explicit tracked-byte equality check, fresh frozen core and protocol installs, async
sentinel, no-skip assertion, lint, format, mypy and pip-audit all succeeded. Scanner logs
said no known vulnerabilities found. This closes G1 and the scoped G2 experiment.
No production security claim. Documentation-only evidence commit follows; workflow intentionally
ignores docs-only pushes. Executable files and the lock have not changed since the tested commit.
