"""
MCP server exposing data discovery tools to AI agents.
Run standalone: python mcp/server.py
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

from config_loader import load_connectors
from index.indexer import Indexer
from search.engine import SearchEngine


app = Server("data-discovery")
indexer = Indexer()
search_engine: SearchEngine | None = None
connectors: dict = {}


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="listSources",
            description="List all configured data sources",
            inputSchema={"type": "object", "properties": {}},
        ),
        types.Tool(
            name="indexSource",
            description="Index (or re-index) a data source by its ID",
            inputSchema={
                "type": "object",
                "properties": {"sourceId": {"type": "string"}},
                "required": ["sourceId"],
            },
        ),
        types.Tool(
            name="search",
            description="Search tables and columns by keyword",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "limit": {"type": "integer", "default": 10},
                },
                "required": ["query"],
            },
        ),
        types.Tool(
            name="getSchema",
            description="Get full schema and sample data for a table",
            inputSchema={
                "type": "object",
                "properties": {
                    "sourceId": {"type": "string"},
                    "tableName": {"type": "string"},
                },
                "required": ["sourceId", "tableName"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    global search_engine

    if name == "listSources":
        sources = [
            {"id": sid, "type": type(c).__name__.replace("Connector", "").lower()}
            for sid, c in connectors.items()
        ]
        return [types.TextContent(type="text", text=json.dumps(sources, indent=2))]

    if name == "indexSource":
        sid = arguments["sourceId"]
        if sid not in connectors:
            return [types.TextContent(type="text", text=f"Source '{sid}' not found")]
        async with connectors[sid]:
            count = await indexer.index_source(connectors[sid])
        search_engine = SearchEngine(indexer)
        return [types.TextContent(type="text", text=f"Indexed {count} tables from '{sid}'")]

    if name == "search":
        if search_engine is None:
            return [types.TextContent(type="text", text="No sources indexed yet. Call indexSource first.")]
        results = search_engine.search(arguments["query"], limit=arguments.get("limit", 10))
        out = [
            {
                "source": r.source_id,
                "table": r.table_name,
                "matchedColumns": r.matched_columns,
                "rowCount": r.row_count,
                "score": r.score,
            }
            for r in results
        ]
        return [types.TextContent(type="text", text=json.dumps(out, indent=2))]

    if name == "getSchema":
        sid, table = arguments["sourceId"], arguments["tableName"]
        entry = indexer.get_entry(sid, table)
        if entry is None:
            return [types.TextContent(type="text", text=f"Table '{table}' not found in index for source '{sid}'")]
        out = {
            "source": sid,
            "table": table,
            "rowCount": entry.row_count,
            "columns": [{"name": c, "type": entry.column_types[c]} for c in entry.columns],
            "sampleRows": entry.sample_rows,
        }
        return [types.TextContent(type="text", text=json.dumps(out, indent=2, default=str))]

    return [types.TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    global connectors, search_engine
    connectors = load_connectors()

    for sid, connector in connectors.items():
        try:
            async with connector:
                await indexer.index_source(connector)
            print(f"[mcp] indexed source: {sid}", file=sys.stderr, flush=True)
        except Exception as e:
            print(f"[mcp] failed to index {sid}: {e}", file=sys.stderr, flush=True)

    search_engine = SearchEngine(indexer)

    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
