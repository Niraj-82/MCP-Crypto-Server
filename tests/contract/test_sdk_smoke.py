import asyncio
import json
import socket
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
import pytest
import uvicorn
from jsonschema import validate  # type: ignore[import-untyped]
from mcp import Client, StdioServerParameters, types
from sdk_probe import LIMIT, VERSION, make_http
from starlette.types import Message

pytestmark = pytest.mark.asyncio


@pytest.fixture(autouse=True)
def isolate_loopback(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "ALL_PROXY",
        "http_proxy",
        "https_proxy",
        "all_proxy",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")


@asynccontextmanager
async def http_server(counters: dict[str, int], fail: bool = False) -> AsyncIterator[str]:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        server = uvicorn.Server(
            uvicorn.Config(make_http(counters, fail), log_level="error", lifespan="on")
        )
        task = asyncio.create_task(server.serve(sockets=[listener]))
        try:
            async with asyncio.timeout(8):
                while not server.started and not task.done():
                    await asyncio.sleep(0.01)
            if not server.started:
                raise RuntimeError("probe startup failed")
            yield f"http://127.0.0.1:{listener.getsockname()[1]}/mcp"
        finally:
            server.should_exit = True
            await asyncio.wait_for(task, timeout=8)


def counters() -> dict[str, int]:
    return dict(entered=0, exited=0, forwarded=0, bounded=0)


async def exercise(client: Client) -> None:
    assert client.protocol_version == VERSION
    assert client.server_capabilities.tools is not None
    tools = (await client.list_tools()).tools
    assert [tool.name for tool in tools] == ["synthetic"]
    assert tools[0].output_schema is not None
    ok = await client.call_tool("synthetic", {"mode": "ok"})
    assert not ok.is_error and ok.structured_content == {"result": {"status": "ok", "value": 42}}
    negative = await client.call_tool("synthetic", {"mode": "missing"})
    assert not negative.is_error
    assert negative.structured_content == {"result": {"status": "unavailable", "value": None}}
    error = await client.call_tool("synthetic", {"mode": "failure"})
    assert error.is_error
    for answer in (ok, negative, error):
        validate(answer.structured_content, tools[0].output_schema)
        text = answer.content[0]
        assert isinstance(text, types.TextContent)
        assert json.loads(text.text) == answer.structured_content
        assert answer.result_type == "complete"
    crash = await client.call_tool("synthetic", {"mode": "crash"})
    assert crash.is_error and crash.structured_content is None
    assert "private probe marker" not in str(crash)
    invalid = await client.call_tool("synthetic", {"mode": "invalid"})
    assert invalid.is_error
    print(
        "protocol",
        client.protocol_version,
        "tool",
        tools[0].name,
        "error structured content",
        error.structured_content,
    )


async def exercise_cancel(client: Client) -> None:
    task = asyncio.create_task(client.call_tool("synthetic", {"mode": "slow"}))
    try:
        async with asyncio.timeout(5):
            while True:
                state = await client.call_tool("synthetic", {"mode": "started"})
                if state.structured_content["result"]["value"] == 1:
                    break
                await asyncio.sleep(0.01)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        async with asyncio.timeout(5):
            while True:
                state = await client.call_tool("synthetic", {"mode": "count"})
                if state.structured_content["result"]["value"] == 1:
                    break
                await asyncio.sleep(0.01)
    finally:
        if not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


async def test_stdio() -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("sdk_probe.py"))],
    )
    async with Client(params, mode="auto", read_timeout_seconds=5) as client:
        await exercise(client)
        await exercise_cancel(client)


async def test_http_and_boundaries() -> None:
    counts = counters()
    async with http_server(counts) as url:
        async with Client(url, mode="auto", read_timeout_seconds=5) as client:
            await exercise(client)
        async with httpx.AsyncClient(trust_env=False, timeout=5) as raw:
            before = counts["forwarded"]
            oversize = await raw.post(url, content=b"x" * (LIMIT + 1))
            assert oversize.status_code == 413 and counts["forwarded"] == before
            missing = await raw.post(url, json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
            assert missing.status_code == 400 and missing.json()["error"]["code"] == -32020
            assert counts["forwarded"] == before

            async def chunks() -> AsyncIterator[bytes]:
                yield b"x" * LIMIT
                yield b"x"

            assert (await raw.post(url, content=chunks())).status_code == 413
            assert counts["forwarded"] == before

            headers = {
                "MCP-Protocol-Version": VERSION,
                "Mcp-Method": "tools/list",
                "Accept": "application/json, text/event-stream",
            }
            body = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/list",
                "params": {
                    "_meta": {
                        "io.modelcontextprotocol/protocolVersion": VERSION,
                        "io.modelcontextprotocol/clientCapabilities": {},
                    }
                },
            }
            response = await raw.post(url, json=body, headers=headers)
            print("raw list", response.status_code, response.text)
            assert response.status_code == 200
            assert response.json()["result"]["resultType"] == "complete"
            unknown = await raw.post(
                url,
                json={**body, "method": "unknown"},
                headers={**headers, "Mcp-Method": "unknown"},
            )
            assert unknown.status_code == 404 and unknown.json()["error"]["code"] == -32601
            unsupported_body = {
                **body,
                "params": {
                    "_meta": {
                        "io.modelcontextprotocol/protocolVersion": "2099-01-01",
                        "io.modelcontextprotocol/clientCapabilities": {},
                    }
                },
            }
            unsupported = await raw.post(
                url,
                json=unsupported_body,
                headers={**headers, "MCP-Protocol-Version": "2099-01-01"},
            )
            assert unsupported.status_code == 400 and unsupported.json()["error"]["code"] == -32022
            invalid_accept = await raw.post(
                url, json=body, headers={**headers, "Accept": "text/plain"}
            )
            print("invalid accept", invalid_accept.status_code)
            assert invalid_accept.status_code == 406

            mismatch = await raw.post(url, json=body, headers={**headers, "Mcp-Method": "bad"})
            assert mismatch.status_code == 400 and mismatch.json()["error"]["code"] == -32020
            for name in ("Origin", "Host"):
                denied = await raw.post(
                    url, json=body, headers={**headers, name: "https://evil.invalid"}
                )
                assert denied.status_code in (400, 403, 421)
            assert (await raw.get(url)).status_code == 405
    assert counts["entered"] == counts["exited"] == 1


async def test_startup_rollback() -> None:
    counts = counters()
    app = make_http(counts, fail=True)
    messages: list[str] = []

    async def receive() -> Message:
        return {"type": "lifespan.startup"}

    async def send(message: Message) -> None:
        messages.append(message["type"])

    with pytest.raises(ExceptionGroup):
        await app({"type": "lifespan", "asgi": {"version": "3.0"}}, receive, send)
    assert messages == ["lifespan.startup.failed"]
    assert counts["entered"] == counts["exited"] == 1


async def test_async_sentinel() -> None:
    await asyncio.sleep(0)
    assert asyncio.current_task() is not None


async def test_http_cancellation() -> None:
    counts = counters()
    async with http_server(counts) as url:
        async with Client(url, mode="auto", read_timeout_seconds=5) as client:
            await exercise_cancel(client)
    assert counts["entered"] == counts["exited"] == 1
