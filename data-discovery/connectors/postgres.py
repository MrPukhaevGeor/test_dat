import asyncpg
from .base import BaseConnector, ColumnMeta, TableMeta


class PostgresConnector(BaseConnector):
    def __init__(self, source_id: str, dsn: str):
        super().__init__(source_id)
        self.dsn = dsn
        self._pool: asyncpg.Pool | None = None

    async def connect(self):
        self._pool = await asyncpg.create_pool(self.dsn, min_size=1, max_size=5)

    async def disconnect(self):
        if self._pool:
            await self._pool.close()

    async def list_tables(self) -> list[str]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
            )
        return [r["table_name"] for r in rows]

    async def get_table_meta(self, table_name: str, sample_limit: int = 5) -> TableMeta:
        async with self._pool.acquire() as conn:
            col_rows = await conn.fetch(
                "SELECT column_name, data_type FROM information_schema.columns "
                "WHERE table_schema = 'public' AND table_name = $1 ORDER BY ordinal_position",
                table_name,
            )
            columns = [ColumnMeta(r["column_name"], r["data_type"]) for r in col_rows]

            count_row = await conn.fetchrow(f'SELECT COUNT(*) AS c FROM "{table_name}"')
            row_count = count_row["c"]

            sample = await conn.fetch(f'SELECT * FROM "{table_name}" LIMIT $1', sample_limit)
            sample_rows = [dict(r) for r in sample]

        return TableMeta(
            source_id=self.source_id,
            table_name=table_name,
            columns=columns,
            sample_rows=sample_rows,
            row_count=row_count,
        )
