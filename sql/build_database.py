"""Build the DuckDB database for Skattekraftspanelen from data/processed and artifacts.

Usage (from the repository root):
    python sql/build_database.py            # writes data/skattekraft.duckdb
    python sql/build_database.py --check    # also runs every query in sql/queries
"""
from __future__ import annotations

import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql"
DB_PATH = ROOT / "data" / "skattekraft.duckdb"


def connect(path: Path | str = DB_PATH) -> duckdb.DuckDBPyConnection:
    """Open a connection with the schema loaded. Use ":memory:" for tests."""
    con = duckdb.connect(str(path))
    # Paths in schema.sql are relative to the repository root.
    con.execute(f"SET file_search_path = '{ROOT.as_posix()}'")
    con.execute((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
    return con


def run_query(con: duckdb.DuckDBPyConnection, name: str):
    """Run sql/queries/<name>.sql and return a pandas DataFrame."""
    sql = (SQL_DIR / "queries" / f"{name}.sql").read_text(encoding="utf-8")
    return con.execute(sql).df()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="run all queries after building")
    args = parser.parse_args()

    con = connect(DB_PATH)
    tables = con.execute("SELECT table_name, table_type FROM information_schema.tables ORDER BY 1").fetchall()
    print(f"Built {DB_PATH.relative_to(ROOT)}:")
    for name, kind in tables:
        n = con.execute(f'SELECT count(*) FROM "{name}"').fetchall()[0][0]
        print(f"  {name:<20} {kind:<11} {n:>6} rows")

    if args.check:
        for path in sorted((SQL_DIR / "queries").glob("*.sql")):
            df = run_query(con, path.stem)
            print(f"  ok  {path.name:<40} {len(df):>5} rows")


if __name__ == "__main__":
    main()
