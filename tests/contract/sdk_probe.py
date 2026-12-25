"""Disposable synthetic SDK probe, never a production server."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import FastAPI
from mcp import types
from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import BaseModel, Field, TypeAdapter
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

VERSION = "2026-07-28"
LIMIT = 65_536


class Ok(BaseModel, extra="forbid"):
    status: Literal["ok"] = "ok"
    value: int


class Unavailable(BaseModel, extra="forbid"):
    status: Literal["unavailable"] = "unavailable"
    value: None = None


class Error(BaseModel, extra="forbid"):
    status: Literal["error"] = "error"
    value: None = None
    reason: Literal["probe_failure"] = "probe_failure"


class Envelope(BaseModel, extra="forbid"):
    result: Annotated[Ok | Unavailable | Error, Field(discriminator="status")]


def make_server() -> MCPServer:
    server = MCPServer("stage0-probe", version="0.0.0")
    cancelled = 0
    started = 0

    @server.tool()
    async def synthetic(
        mode: Literal["ok", "missing", "failure", "crash", "slow", "count", "started"],
    ) -> Annotated[types.CallToolResult, Envelope]:
        nonlocal cancelled, started
        if mode == "crash":
            raise RuntimeError("private probe marker")
        if mode == "slow":
            started += 1
            try:
                await asyncio.sleep(30)
            finally:
                cancelled += 1
        answer: Ok | Unavailable | Error
        if mode == "failure":
            answer = Error()
        elif mode == "missing":
            answer = Unavailable()
        else:
            answer = Ok(value={"count": cancelled, "started": started}.get(mode, 42))
        # Explicit validation also covers isError, which the SDK does not validate.
        payload = TypeAdapter(Envelope).validate_python({"result": answer}).model_dump()
        return types.CallToolResult(
            content=[types.TextContent(type="text", text=json.dumps(payload))],
            structured_content=payload,
            is_error=mode == "failure",
        )

    return server


class ProbeBoundary:
    """Minimal outer ASGI probe. Not the full Stage 2 perimeter."""

    def __init__(self, app: ASGIApp, counters: dict[str, int]) -> None:
        self.app = app
        self.counters = counters

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["path"] != "/mcp":
            await self.app(scope, receive, send)
            return
        headers = dict(scope["headers"])
        if scope["method"] in {"GET", "DELETE"}:
            await JSONResponse(None, status_code=405)(scope, receive, send)
            return
        declared = headers.get(b"content-length", b"0")
        if declared.isdigit() and int(declared) > LIMIT:
            await JSONResponse({"error": "too large"}, status_code=413)(scope, receive, send)
            return
        body = bytearray()
        while True:
            event = await receive()
            if event["type"] == "http.disconnect":
                return
            chunk = event.get("body", b"")
            if len(body) + len(chunk) > LIMIT:
                await JSONResponse({"error": "too large"}, status_code=413)(scope, receive, send)
                return
            body.extend(chunk)
            if not event.get("more_body", False):
                break
        self.counters["bounded"] += 1
        if b"mcp-protocol-version" not in headers:
            await JSONResponse(
                {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32020, "message": "missing protocol header"},
                },
                status_code=400,
            )(scope, receive, send)
            return
        delivered = False

        async def replay() -> Message:
            nonlocal delivered
            if not delivered:
                delivered = True
                return {"type": "http.request", "body": bytes(body), "more_body": False}
            return await receive()

        self.counters["forwarded"] += 1
        await self.app(scope, replay, send)


def make_http(counters: dict[str, int], fail: bool = False) -> ASGIApp:
    server = make_server()
    child = server.streamable_http_app(
        streamable_http_path="/mcp",
        stateless_http=True,
        json_response=True,
        json_cancel_on_disconnect=True,
        transport_security=TransportSecuritySettings(
            allowed_hosts=["127.0.0.1:*"],
            allowed_origins=["http://127.0.0.1:*"],
            validate_host=True,
            validate_origin=True,
        ),
    )

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        async with server.session_manager.run():
            counters["entered"] += 1
            try:
                if fail:
                    raise RuntimeError("startup probe")
                yield
            finally:
                counters["exited"] += 1

    app = FastAPI(lifespan=lifespan)
    app.mount("/", child)
    return ProbeBoundary(app, counters)


if __name__ == "__main__":
    make_server().run(transport="stdio")
