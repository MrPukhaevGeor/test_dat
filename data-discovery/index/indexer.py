import time
from dataclasses import dataclass, field
from connectors.base import BaseConnector, TableMeta


@dataclass
class IndexEntry:
    source_id: str
    table_name: str
    columns: list[str]
    column_types: dict[str, str]
    sample_rows: list[dict]
    row_count: int | None
    indexed_at: float = field(default_factory=time.time)


class Indexer:
    def __init__(self):
        self._index: dict[tuple[str, str], IndexEntry] = {}

    async def index_source(self, connector: BaseConnector) -> int:
        tables = await connector.list_tables()
        staged = {}
        for table_name in tables:
            meta: TableMeta = await connector.get_table_meta(table_name)
            staged[(connector.source_id, table_name)] = IndexEntry(
                source_id=connector.source_id,
                table_name=table_name,
                columns=[c.name for c in meta.columns],
                column_types={c.name: c.data_type for c in meta.columns},
                sample_rows=meta.sample_rows,
                row_count=meta.row_count,
            )
        # Replace a source only after the complete refresh succeeds.
        self._index = {k: v for k, v in self._index.items() if k[0] != connector.source_id}
        self._index.update(staged)
        return len(tables)

    def get_entry(self, source_id: str, table_name: str) -> IndexEntry | None:
        return self._index.get((source_id, table_name))

    def all_entries(self) -> list[IndexEntry]:
        return list(self._index.values())

    def source_ids(self) -> list[str]:
        return list({e.source_id for e in self._index.values()})
