# MCP SDK feasibility (G2)

Tests in tests/contract only. Synthetic tool returns integer 42, a typed unavailable,
or a typed error. No market logic and no production entry point. CPython 3.12.16,
MCP 2.4.1, FastAPI 0.168.4, Starlette 1.11.2, protocol 2026-07-28.

| Assumption / procedure | Expected and observed on Linux | Status / implication |
|---|---|---|
| SDK Client with auto discovery over subprocess stdio and local HTTP | Both negotiate 2026-07-28; tools capability and one discoverable tool | Pass |
| Typed model inputs, unknown enum | SDK rejects invalid argument with isError true | Pass on probe |
| Annotated CallToolResult with discriminated Pydantic envelope | ok, unavailable and explicit error validated by independent jsonschema; text JSON equals structured data; resultType complete | Pass |
| Unexpected exception | SDK returns isError true, no structured content, marker not in client result. SDK logs actual traceback | Pass for client sanitization only. Stage 2 sanitize logs and define unexpected-error branch |
| Cancel an already-started slow request, barrier via started counter | Both transports cancel and finally increments count; subsequent calls progress | Pass on probe; no live cancellation guarantee |
| Parent FastAPI lifespan enters manager after creating HTTP app | One enter/exit; simulated startup failure produces lifespan.startup.failed and exits once | Pass |
| Raw HTTP list request | HTTP 200, complete; independent client sends protocol envelope and mirrors | Pass |
| Missing version / wrong method mirror / unsupported revision | 400/-32020, 400/-32020, 400/-32022 | Pass on probe |
| Unknown RPC / bad Accept, GET | 404/-32601, 406, 405 | Pass on probe |
| Oversize declared and fragmented bodies (65,537 B) | 413, forwarded counter unchanged, no SDK parse | Pass |
| Host/Origin invalid | Rejected by SDK settings with 400/403/421 range | Pass |

The installed SDK's explicit mode is the revision string, not "modern". Auto discovers
capabilities, while a fixed mode synthesizes discovery unless prior discovery is provided.
Modern requests need the envelope metadata keys io.modelcontextprotocol/protocolVersion and
io.modelcontextprotocol/clientCapabilities plus applicable HTTP mirrors. A raw modern ping
returned 404/-32601, so use tools/list for the feasibility positive control. No handshake-era
initialize is needed in the approved modern profile.

SDK 2.4.1 skips schema validation for isError results. Use Annotated[CallToolResult, Envelope]
and explicit server-side validation of error and success payloads. SDK-generated unexpected
errors may omit structured content. G5 must verify exact intended projection for all
exposed error paths and log redaction. Probe error logs intentionally include a synthetic marker.

Probe-only limits: no final local bearer authentication, no production framing parser,
no stdio pre-SDK line cap here, no full bounded response pool, exact missing-header request ID
handling, or legacy defense beyond the tested gate. Do not deploy this harness. Stage 2
implements and verifies the complete perimeter. For modern HTTP, reject legacy or unsupported
requests before legacy allocation; this harness does not certify every legacy edge case.
Local test client clears proxy environment for loopback only. No venue calls.

Commands: `uv sync --frozen --extra protocol`; `uv run --no-sync pytest -W error`.
All five tests executed successfully on Linux, including real subprocess/loopback tests.
Hosted run 51724564079 also passed all five tests on Linux and Windows. G2 passes for
this narrow feasibility harness. No complete MCP server or independent ecosystem-client
compatibility claim. See quality.md for execution references.
