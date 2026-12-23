from pathlib import Path
import yaml
from connectors import BaseConnector, PostgresConnector, CsvConnector


def load_connectors(config_path: str | Path = Path(__file__).with_name("config.yaml")) -> dict[str, BaseConnector]:
    config_path = Path(config_path).resolve()
    with config_path.open(encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh) or {}

    connectors: dict[str, BaseConnector] = {}
    for source in cfg.get("sources", []):
        sid = source["id"]
        kind = source["type"]
        if sid in connectors:
            raise ValueError(f"Duplicate source ID: {sid}")
        if kind == "postgres":
            connectors[sid] = PostgresConnector(sid, source["dsn"])
        elif kind == "csv":
            connectors[sid] = CsvConnector(sid, str(config_path.parent / source["directory"]))
        else:
            raise ValueError(f"Unknown source type: {kind}")

    return connectors
