import csv
from pathlib import Path
from .base import BaseConnector, ColumnMeta, TableMeta


class CsvConnector(BaseConnector):
    def __init__(self, source_id: str, directory: str):
        super().__init__(source_id)
        self.directory = Path(directory)

    async def connect(self):
        if not self.directory.is_dir():
            raise FileNotFoundError(f"CSV directory not found: {self.directory}")

    async def disconnect(self):
        pass

    async def list_tables(self) -> list[str]:
        return sorted(f.stem for f in self.directory.glob("*.csv") if f.is_file())

    async def get_table_meta(self, table_name: str, sample_limit: int = 5) -> TableMeta:
        if sample_limit < 0:
            raise ValueError("sample_limit must be non-negative")
        root = self.directory.resolve()
        path = (root / f"{table_name}.csv").resolve()
        if path.parent != root or not path.is_file():
            raise FileNotFoundError(f"CSV table not found: {table_name}")

        rows: list[dict] = []
        row_count = 0
        first = None
        with path.open(newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            names = reader.fieldnames or []
            for row in reader:
                row_count += 1
                if first is None:
                    first = row
                if len(rows) < sample_limit:
                    rows.append({name: row.get(name) for name in names})
        columns = [ColumnMeta(name, _infer_type(first.get(name) if first else None))
                   for name in names]
        return TableMeta(self.source_id, table_name, columns, rows, row_count)


def _infer_type(value: str | None) -> str:
    if value is None or value == "":
        return "text"
    try:
        int(value)
        return "integer"
    except (ValueError, TypeError):
        pass
    try:
        float(value)
        return "float"
    except (ValueError, TypeError):
        return "text"
