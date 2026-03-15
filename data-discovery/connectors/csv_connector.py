import csv
from pathlib import Path
from .base import BaseConnector, ColumnMeta, TableMeta


class CsvConnector(BaseConnector):

    def __init__(self, source_id: str, directory: str):
        super().__init__(source_id)
        self.directory = Path(directory)

    async def connect(self):
        if not self.directory.exists():
            raise FileNotFoundError(f"CSV directory not found: {self.directory}")

    async def disconnect(self):
        pass

    async def list_tables(self) -> list[str]:
        return [f.stem for f in self.directory.glob("*.csv")]

    async def get_table_meta(self, table_name: str, sample_limit: int = 5) -> TableMeta:
        path = self.directory / f"{table_name}.csv"
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        rows: list[dict] = []
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for i, row in enumerate(reader):
                rows.append(dict(row))
                if i >= sample_limit - 1:
                    break

        columns: list[ColumnMeta] = []
        if rows:
            for col_name, value in rows[0].items():
                columns.append(ColumnMeta(col_name, _infer_type(value)))

        row_count = None
        try:
            with path.open(newline="", encoding="utf-8") as fh:
                row_count = sum(1 for _ in csv.DictReader(fh))
        except Exception:
            pass

        return TableMeta(
            source_id=self.source_id,
            table_name=table_name,
            columns=columns,
            sample_rows=rows,
            row_count=row_count,
        )


def _infer_type(value: str) -> str:
    try:
        int(value)
        return "integer"
    except ValueError:
        pass
    try:
        float(value)
        return "float"
    except ValueError:
        pass
    return "text"
