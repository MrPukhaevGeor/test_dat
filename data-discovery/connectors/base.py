from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class ColumnMeta:
    name: str
    data_type: str


@dataclass
class TableMeta:
    source_id: str
    table_name: str
    columns: list[ColumnMeta]
    sample_rows: list[dict[str, Any]]
    row_count: int | None = None


class BaseConnector(ABC):
    def __init__(self, source_id: str):
        self.source_id = source_id

    @abstractmethod
    async def connect(self) -> None: ...

    @abstractmethod
    async def disconnect(self) -> None: ...

    @abstractmethod
    async def list_tables(self) -> list[str]: ...

    @abstractmethod
    async def get_table_meta(self, table_name: str, sample_limit: int = 5) -> TableMeta: ...

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, *_):
        await self.disconnect()
