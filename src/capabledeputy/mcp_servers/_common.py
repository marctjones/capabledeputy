"""Shared MCP-stdio scaffolding for CapableDeputy's bundled servers.

Each server in this package follows the same shape:
  1. A list of tool descriptors (name, description, inputSchema, handler)
  2. A `serve()` coroutine that wires them to MCP stdio

This module factors out the wiring so each server file stays small.
"""

from __future__ import annotations

import json
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

import mcp.types as mcp_types
from mcp.server.context import ServerRequestContext
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server

# A tool handler takes the parsed args dict and returns either:
#   - a string (rendered as TextContent)
#   - a dict (rendered as structuredContent + JSON text fallback)
ToolHandler = Callable[[dict[str, Any]], Awaitable[str | dict[str, Any]]]


@dataclass(frozen=True)
class ToolDescriptor:
    name: str
    description: str
    input_schema: dict[str, Any]
    handler: ToolHandler
    annotations: dict[str, bool] | None = None


def _to_content_list(result: str | dict[str, Any]) -> list[mcp_types.ContentBlock]:
    """Convert a handler's return value to MCP content blocks.

    Dicts are rendered as structuredContent (when wrapped in CallToolResult)
    and also as a text-fallback so clients without structured-content
    support still see something readable. Strings are TextContent.
    """
    if isinstance(result, str):
        return [mcp_types.TextContent(type="text", text=result)]
    text = json.dumps(result, indent=2, sort_keys=True, default=str)
    return [mcp_types.TextContent(type="text", text=text)]


def build_server(server_name: str, tools: list[ToolDescriptor]) -> Server:
    """Construct an MCP ``Server`` from a list of ToolDescriptors without
    binding it to any transport. The caller decides whether to attach
    stdio (production), an in-memory pipe (tests), or HTTP (future).

    Extracted from ``serve_tools`` so tests can wire the server into
    ``create_connected_server_and_client_session`` without spawning
    a subprocess.
    """
    tool_by_name: dict[str, ToolDescriptor] = {t.name: t for t in tools}

    async def _on_list_tools(
        ctx: ServerRequestContext,
        params: mcp_types.PaginatedRequestParams | None,
    ) -> mcp_types.ListToolsResult:
        out: list[mcp_types.Tool] = []
        for t in tools:
            annotations = None
            if t.annotations is not None:
                # t.annotations is dict[str, bool] (hint flags only, never
                # `title`); unpacking into ToolAnnotations' heterogeneous
                # fields is sound here but pyright can't prove it.
                annotations = mcp_types.ToolAnnotations(**t.annotations)  # type: ignore[arg-type]
            out.append(
                mcp_types.Tool(
                    name=t.name,
                    description=t.description,
                    input_schema=t.input_schema,
                    annotations=annotations,
                ),
            )
        return mcp_types.ListToolsResult(tools=out)

    async def _on_call_tool(
        ctx: ServerRequestContext,
        params: mcp_types.CallToolRequestParams,
    ) -> mcp_types.CallToolResult:
        if params.name not in tool_by_name:
            raise ValueError(f"unknown tool: {params.name}")
        args = params.arguments or {}
        result = await tool_by_name[params.name].handler(args)
        return mcp_types.CallToolResult(
            content=_to_content_list(result),
            structured_content=result if isinstance(result, dict) else None,
        )

    server: Server = Server(
        server_name,
        on_list_tools=_on_list_tools,
        on_call_tool=_on_call_tool,
    )
    return server


async def serve_tools(server_name: str, tools: list[ToolDescriptor]) -> None:
    """Wire ``tools`` into an MCP stdio server identified by ``server_name``.

    Blocks until the stdio connection closes (typically when the parent
    MCP host terminates the subprocess).
    """
    server = build_server(server_name, tools)
    async with stdio_server() as (read, write):
        await server.run(
            read,
            write,
            server.create_initialization_options(),
        )
