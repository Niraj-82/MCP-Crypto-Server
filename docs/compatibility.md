# Stage 0 dependency compatibility (G1)

25 December 2026. Target CPython 3.12 only. Exact Linux interpreter 3.12.16 and uv 0.13.15.
The core is deliberately small: Pydantic only, plus the standard library. Optional protocol
extra and dev group are separate. No database, pandas, NumPy, CCXT or aiohttp in the v2 lock.
The actual SDK uses httpx2 internally. httpx is used for independent raw wire probes.
No credential, paid model, exchange or cloud API is used.

| Selected component | Locked version | License (installed distribution metadata) |
|---|---|---|
| Pydantic | 2.14.4 | MIT |
| MCP / mcp-types | 2.4.1 / 2.4.1 | MIT |
| FastAPI / Starlette | 0.168.4 / 1.11.2 | MIT / BSD-3-Clause |
| HTTPX / httpx2 | 0.29.0 / 2.18.2 | BSD-3-Clause |
| Uvicorn / AnyIO | 0.58.0 / 4.16.0 | BSD-3-Clause / MIT |
| pytest / pytest-asyncio | 9.2.0 / 1.5.0 | MIT / Apache-2.0 |
| jsonschema | 4.26.0 | MIT |
| Ruff / mypy | 0.17.8 / 1.20.2 | MIT / MIT |
| pip-audit | 2.10.1 | Apache (classifier) |
| hatchling | 1.33.0 | MIT |

V1 CCXT 4.1.84 (MIT metadata) installed on CPython 3.12, and both sync and async class
constructors were exercised without requests. The v1 code selects the wrong sync class.
No v2 CCXT version is approved or imported. CCXT and native HTTP client evaluation belong
to the isolated live adapter gate G7/G8, which includes physical wire accounting. A successful
import is not an assertion of venue compatibility. Pydantic BaseModel handles validation;
a separate settings library is unnecessary at Stage 0.

## Commands and observed results

- `uv lock` generated a cross-platform lock with artifact hashes, 75 resolved packages
  counting platform markers and the local package. `uv lock --check` succeeded.
- `UV_PROJECT_ENVIRONMENT=<fresh directory> uv sync --frozen --no-dev` on Linux
  succeeded. Imported mcp_crypto and pydantic; mcp was absent.
- `uv sync --frozen --extra protocol` succeeded on Linux. SDK reports 2.4.1 and
  protocol 2026-07-28. Test and lint tools execute from this environment.
- The build backend is pinned. The lock includes the development copy of hatchling.
  Build isolation itself may still resolve transitive build requirements; release-artifact
  reproducibility is a separate G12 condition.
- GitHub Actions run 51724564079 executed clean Linux (CPython 3.12.16) and Windows
  Server 2025 (CPython 3.12.10) installs with the same tracked lockfile bytes and SHA-256.
  Both core-only and protocol environments imported successfully. G1 passes for the
  selected matrix. Future versions and other platforms remain unverified.
  See stage0/quality.md for job links and the initial CRLF discrepancy.
- Some package metadata lacks an SPDX expression; inspect license files and classifiers
  before distribution. No project license selected. See stage0/dependency-inventory.md.

## Advisory evidence

`pip-audit --local --format json` was executed against the installed environment. See
stage0/quality.md and stage0/audit.json. The local project is not a PyPI package and is
excluded by the scanner. This is a snapshot, not a guarantee. Check again in CI.

Official advisory feed reviewed 25 December 2026:
- https://github.com/modelcontextprotocol/python-sdk/security/advisories
- https://github.com/modelcontextprotocol/python-sdk/security/advisories/GHSA-fmmv-w9g8-j3gc
- https://github.com/modelcontextprotocol/python-sdk/security/advisories/GHSA-jpw9-pfvf-9f58
- https://github.com/modelcontextprotocol/python-sdk/security/advisories/GHSA-vj7q-gjh5-988w
- https://github.com/modelcontextprotocol/python-sdk/security/advisories/GHSA-9h52-p55h-vw2f

Retain the 64 KiB outer boundary, modern-only routing, no legacy WebSocket, explicit
Host/Origin validation and separate local authorization. Known advisory fixes in 2.x
do not prove application controls. Before activating transport, repeat package/advisory checks
and complete G5. Source for SDK integration: https://py.sdk.modelcontextprotocol.io/run/asgi/
and https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.
