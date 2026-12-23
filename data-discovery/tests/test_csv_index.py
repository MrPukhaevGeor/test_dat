import asyncio
import tempfile
import unittest
from pathlib import Path

from connectors.csv_connector import CsvConnector
from index.indexer import Indexer
from search.engine import SearchEngine


class CsvIndexTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.connector = CsvConnector("local", self.root)

    async def test_header_only_table(self):
        (self.root / "empty.csv").write_text("id,name\n", encoding="utf-8")
        meta = await self.connector.get_table_meta("empty")
        self.assertEqual([col.name for col in meta.columns], ["id", "name"])
        self.assertEqual(meta.sample_rows, [])
        self.assertEqual(meta.row_count, 0)

    async def test_zero_sample_limit_preserves_metadata(self):
        (self.root / "users.csv").write_text("id,name\n1,A\n2,B\n", encoding="utf-8")
        meta = await self.connector.get_table_meta("users", sample_limit=0)
        self.assertEqual(meta.row_count, 2)
        self.assertEqual(meta.columns[0].data_type, "integer")
        self.assertEqual(meta.sample_rows, [])

    async def test_reindex_removes_deleted_table(self):
        path = self.root / "users.csv"
        path.write_text("id\n1\n", encoding="utf-8")
        idx = Indexer()
        await idx.index_source(self.connector)
        self.assertEqual(len(SearchEngine(idx).search("users")), 1)
        path.unlink()
        await idx.index_source(self.connector)
        self.assertEqual(SearchEngine(idx).search("users"), [])

    async def test_short_rows_are_handled(self):
        (self.root / "partial.csv").write_text("id,name\n1\n", encoding="utf-8")
        meta = await self.connector.get_table_meta("partial")
        self.assertEqual(meta.sample_rows, [{"id": "1", "name": None}])

if __name__ == "__main__":
    unittest.main()
