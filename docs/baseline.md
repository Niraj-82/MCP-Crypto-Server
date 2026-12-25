# Stage 0 baseline verification (G0)

25 December 2026. Repository Niraj-82/MCP-Crypto-Server. Audited and current main commit
`1ea6c3d7481e2a335ea9f37bd9e8a3d6458c2e81`. Fresh clone was clean, main equals the audited
snapshot, 26 tracked paths, all 26 compared byte-for-byte with the previous recovered snapshot.
See [tree inventory](stage0/baseline-tree.txt). No v1 source, requirements, Dockerfile, tests or
README changed. The dedicated branch is v2/stage-0.

## Executed baseline results

Linux x86_64, CPython 3.12.16, uv 0.13.15. From an exact Git archive of the baseline, with
an isolated environment:

| Procedure | Actual |
|---|---|
| uv venv --python 3.12; uv pip install -r requirements.txt | Successful, original eight direct pins installed |
| python -m compileall -q analytics models realtime routers services tests config.py server.py | Exit 0 |
| python -m pytest tests in original tree with declared dependencies | Exit 2, four collection errors (missing pandas) |
| Add pandas 3.1.2 only in diagnostic environment; rerun | 7 passed, 4 skipped (async plugin missing), 8 warnings |
| Add pytest-asyncio 0.21.2 only in diagnostic environment; rerun | 11 passed in 10.55 s |
| Inspect actual exchange instance in diagnostic environment, compare to async control | ccxt 4.1.84 imports both APIs. v1's instance is ccxt.binance, fetch_ticker is synchronous; async control is ccxt.async_support.binance, fetch_ticker coroutine |
| GET /openapi.json via in-process TestClient | 200 after diagnostic additions |
| WebSocket first frame in TestClient | prices.BTC is a float from the existing random-number generator; teardown did not finish in an 8 s bounded diagnostic (timeout) |
| Docker | Inspected only; Docker executable unavailable. Python 3.10-slim, original requirements, port 8000, binds 0.0.0.0. Image build/start and 3.10 runtime not verified |

Original baseline run did not load the new pytest configuration. An initial run from the
development directory also encountered an unknown asyncio_mode configuration with legacy
pytest; discarded as a contaminated baseline measurement and repeated in the exact archive.
The diagnostic additions never enter requirements.txt or the v2 runtime. They demonstrate
test feasibility only, not repaired v1 or real provider correctness.

## Reproduction

From the repository root in a disposable Linux environment, create a separate directory,
extract using `git archive 1ea6c3d7481e2a335ea9f37bd9e8a3d6458c2e81 | tar -x -C <directory>`.
Create a fresh venv outside the archive and use `uv pip install --python <venv>/bin/python -r
<directory>/requirements.txt`. Before executing pytest from the archive root, set PYTHONPATH
to the absolute `scripts/stage0/guard` directory plus archive root. The Python-level socket
guard rejects IPv4/IPv6 connect/connect_ex; it is not an OS network sandbox. The tests mock
exchange calls. Do not run unmocked requests. Use network-denied execution where available.
Optional diagnostic installs: `uv pip install --python <venv>/bin/python pandas==3.1.2
pytest-asyncio==0.21.2`. The v1 requirements have no transitive lock, so future results may vary.

## Contract inventory and known defects

- POST /api/v1/real_time/{ticker,order_book,trades}; WebSocket /api/v1/real_time/stream_prices.
- POST /api/v1/historical/{ohlcv,sma,ema}.
- GET /api/v1/utils/exchanges, /symbols/{exchange}, /status; POST /validate, /portfolio_value under the same prefix.
- GET /metrics and OpenAPI documentation.
- Missing Pandas, missing async test runner, dual CCXT import shadowing, blocking rate limiter in
  async middleware, open-ended path labels, exception text exposure and simulated WebSocket
  data are existing issues. Diagnostic tests use mocks and do not establish exchange compatibility.
- No external v1 consumer was established from repository documentation or tests; actual usage is
  unknown. No routes retired and no compatibility shims created. Confirm consumer impact before migration.

No live venue request was introduced. G0 passes as reproducible baseline evidence with the
documented defects and Docker limitation; it is not a passing v1 release assessment.
