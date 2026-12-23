# Data discovery prototype

A local catalogue for exploring CSV and PostgreSQL metadata. It builds an in-memory index and ranks tables and columns by keyword matches. The same index is exposed through a FastAPI interface and MCP tools.

## Start the application

```bash
cd data-discovery
python -m pip install -r requirements.txt
python main.py
```

Open http://127.0.0.1:8000. Configure sources in `config.yaml`; relative CSV paths are resolved relative to that file. The bundled CSV data is intended for demonstration. A PostgreSQL source requires a locally configured database and a read-only account.

## Interfaces

- `GET /api/sources` — list sources.
- `POST /api/index` — refresh a source.
- `GET /api/search?q=user` — keyword search.
- `GET /api/schema?source_id=csv_data&table_name=users` — metadata and sample rows.

The MCP server exposes `listSources`, `indexSource`, `search` and `getSchema` using stdio:

```bash
python mcp/server.py
```

## Limitations

This is a local prototype without authentication or authorization. Schema responses include sample rows, so use synthetic or explicitly authorized data and do not expose the HTTP service publicly. The index is held in memory; search uses literal keyword matching rather than semantic similarity; CSV type inference uses the first data row.
