from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from index.indexer import Indexer
from search.engine import SearchEngine
from connectors.base import BaseConnector

router = APIRouter(prefix="/api")

_indexer: Indexer | None = None
_search_engine: SearchEngine | None = None
_connectors: dict[str, BaseConnector] = {}


def init(indexer: Indexer, search_engine: SearchEngine, connectors: dict[str, BaseConnector]):
    global _indexer, _search_engine, _connectors
    _indexer = indexer
    _search_engine = search_engine
    _connectors = connectors


@router.get("/sources")
async def get_sources():
    return [
        {"id": sid, "type": type(c).__name__.replace("Connector", "").lower()}
        for sid, c in _connectors.items()
    ]


class IndexRequest(BaseModel):
    source_id: str


@router.post("/index")
async def index_source(body: IndexRequest):
    if body.source_id not in _connectors:
        raise HTTPException(404, f"Source '{body.source_id}' not found")

    connector = _connectors[body.source_id]
    async with connector:
        count = await _indexer.index_source(connector)

    global _search_engine
    _search_engine = SearchEngine(_indexer)
    return {"indexed": count, "source_id": body.source_id}


@router.get("/search")
async def search(q: str, limit: int = 20):
    if not _search_engine:
        raise HTTPException(503, "Nothing indexed yet")
    results = _search_engine.search(q, limit=limit)
    return [
        {
            "source_id": r.source_id,
            "table_name": r.table_name,
            "matched_columns": r.matched_columns,
            "row_count": r.row_count,
            "score": r.score,
        }
        for r in results
    ]


@router.get("/schema")
async def get_schema(source_id: str, table_name: str):
    entry = _indexer.get_entry(source_id, table_name)
    if not entry:
        raise HTTPException(404, "Table not found in index")
    return {
        "source_id": source_id,
        "table_name": table_name,
        "row_count": entry.row_count,
        "columns": [{"name": c, "type": entry.column_types[c]} for c in entry.columns],
        "sample_rows": entry.sample_rows,
        "indexed_at": entry.indexed_at,
    }
