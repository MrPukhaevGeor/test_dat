from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config_loader import load_connectors
from index.indexer import Indexer
from search.engine import SearchEngine
import api.routes as routes_module
from api.routes import router


indexer = Indexer()
connectors = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    global connectors
    connectors = load_connectors()

    for sid, connector in connectors.items():
        try:
            async with connector:
                count = await indexer.index_source(connector)
            print(f"[startup] indexed {count} tables from '{sid}'")
        except Exception as e:
            print(f"[startup] failed to index '{sid}': {e}")

    search_engine = SearchEngine(indexer)
    routes_module.init(indexer, search_engine, connectors)
    yield


app = FastAPI(title="Data Discovery", lifespan=lifespan)
app.include_router(router)

ui_dir = Path(__file__).parent / "ui"
app.mount("/static", StaticFiles(directory=ui_dir), name="static")


@app.get("/")
async def serve_ui():
    return FileResponse(ui_dir / "index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
