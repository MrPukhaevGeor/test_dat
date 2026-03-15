from dataclasses import dataclass
from index.indexer import Indexer, IndexEntry


@dataclass
class SearchResult:
    source_id: str
    table_name: str
    matched_columns: list[str]
    row_count: int | None
    score: int


class SearchEngine:
    def __init__(self, indexer: Indexer):
        self.indexer = indexer

    def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        terms = [t.lower().strip() for t in query.split() if t.strip()]
        if not terms:
            return []

        results: list[SearchResult] = []
        for entry in self.indexer.all_entries():
            score, matched_cols = _score_entry(entry, terms)
            if score > 0:
                results.append(SearchResult(
                    source_id=entry.source_id,
                    table_name=entry.table_name,
                    matched_columns=matched_cols,
                    row_count=entry.row_count,
                    score=score,
                ))

        results.sort(key=lambda r: r.score, reverse=True)
        return results[:limit]


def _score_entry(entry: IndexEntry, terms: list[str]) -> tuple[int, list[str]]:
    score = 0
    matched_cols: list[str] = []
    table_lower = entry.table_name.lower()

    for term in terms:
        if term == table_lower:
            score += 10
        elif term in table_lower:
            score += 5

        for col in entry.columns:
            col_lower = col.lower()
            if term == col_lower:
                score += 4
                if col not in matched_cols:
                    matched_cols.append(col)
            elif term in col_lower:
                score += 2
                if col not in matched_cols:
                    matched_cols.append(col)

    return score, matched_cols
