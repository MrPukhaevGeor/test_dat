# Data Discovery Tool

Поиск таблиц и колонок по ключевым словам в PostgreSQL и CSV файлах.
Веб-интерфейс + MCP-протокол для AI-агентов.

## Запуск

```bash
python setup.py
cd data-discovery
pip install -r requirements.txt
# отредактировать config.yaml
python main.py
```

Открыть: `http://127.0.0.1:8000`

Для PostgreSQL залить демо-данные:
```bash
psql -U postgres -d mydb -f demo_data/seed.sql
```

## Конфигурация

```yaml
sources:
  - id: main_db
    type: postgres
    dsn: postgresql://postgres:PASSWORD@localhost:5432/mydb

  - id: csv_data
    type: csv
    directory: ./demo_data/csv
```

## Структура

```
connectors/    подключение к источникам (BaseConnector, PostgresConnector, CsvConnector)
index/         хранение метаданных в памяти (Indexer)
search/        поиск по ключевым словам (SearchEngine)
mcp/           MCP-сервер для AI-агентов
api/           REST API
ui/            веб-интерфейс
```

## API

```
GET  /api/sources                                   список источников
POST /api/index          {"source_id": "main_db"}   переиндексировать
GET  /api/search?q=user                             поиск
GET  /api/schema?source_id=main_db&table_name=users схема таблицы
```

## MCP

```bash
python mcp/server.py
```

Инструменты: `listSources`, `indexSource`, `search`, `getSchema`.

## Добавить новый источник

Создать класс наследник `BaseConnector`, реализовать `connect`, `disconnect`, `list_tables`, `get_table_meta`. Добавить тип в `config_loader.py` и запись в `config.yaml`.

## Ограничения

- индекс в памяти, сбрасывается при перезапуске
- поиск без поддержки опечаток
- type inference для CSV по первой строке