from pathlib import Path
import yaml
from connectors import BaseConnector, PostgresConnector, CsvConnector


def load_connectors(config_path: str = "config.yaml") -> dict[str, BaseConnector]:
    with open(config_path) as fh:
        cfg = yaml.safe_load(fh)

    connectors: dict[str, BaseConnector] = {}
    for source in cfg.get("sources", []):
        sid = source["id"]
        kind = source["type"]
        if kind == "postgres":
            connectors[sid] = PostgresConnector(sid, source["dsn"])
        elif kind == "csv":
            connectors[sid] = CsvConnector(sid, source["directory"])
        else:
            raise ValueError(f"Unknown source type: {kind}")

    return connectors
