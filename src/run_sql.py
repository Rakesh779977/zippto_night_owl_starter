"""Execute the numbered DuckDB queries in sql/answers.sql from repo root."""
from __future__ import annotations

from pathlib import Path
import re

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SQL_PATH = ROOT / "sql" / "answers.sql"


def main() -> None:
    source = SQL_PATH.read_text(encoding="utf-8")
    sections = re.split(r"(?=^-- (?:Q\d+\.|Supporting M2))", source, flags=re.MULTILINE)
    con = duckdb.connect(database=":memory:")
    try:
        for section in sections:
            statement = section.strip()
            if not statement or not re.search(r"\bSELECT\b", statement, re.IGNORECASE):
                continue
            title = next((line[3:].strip() for line in statement.splitlines()
                          if line.startswith("-- Q") or line.startswith("-- Supporting")),
                         "Query")
            result = con.execute(statement).df()
            print(f"\n{title}\n{result.to_string(index=False)}")
    finally:
        con.close()


if __name__ == "__main__":
    main()

