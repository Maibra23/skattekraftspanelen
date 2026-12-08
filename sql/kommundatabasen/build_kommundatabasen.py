"""Kommundatabasen: one DuckDB database joining three projects on kommunkod and year.

The three projects are separate repositories that describe the same 290 kommuner:

    Skattekraftspanelen                    skattekraft (this repository)
    Kommunal Finansiell Riskindikator      kri    (Maibra23/Finansiella-riskindikator)
    Swedish Housing Affordability Indicator shai  (Maibra23/Swedish-Housing-Affordability-Indicator)

The other two are read from local clones placed next to this repository if they
exist, otherwise straight from GitHub over HTTPS (DuckDB's httpfs extension).

Usage (from the repository root):
    python sql/kommundatabasen/build_kommundatabasen.py           # writes data/kommundatabasen.duckdb
    python sql/kommundatabasen/build_kommundatabasen.py --check   # also runs every query
"""
from __future__ import annotations

import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "kommundatabasen.duckdb"

RAW = "https://raw.githubusercontent.com/Maibra23"
SOURCES = {
    "kri": ("Finansiella-riskindikator", "master", "data/processed/kri_results.parquet"),
    "shai": ("Swedish-Housing-Affordability-Indicator", "main", "data/processed/affordability_ranked.parquet"),
}


def source_path(key: str, prefer: str = "auto") -> str:
    """Local sibling clone if present (and allowed), else the GitHub raw URL."""
    repo, branch, rel = SOURCES[key]
    local = ROOT.parent / repo / rel
    if prefer in ("auto", "local") and local.exists():
        return local.as_posix()
    if prefer == "local":
        raise FileNotFoundError(f"{local} not found; clone {repo} next to this repository")
    return f"{RAW}/{repo}/{branch}/{rel}"


def connect(path: Path | str = DB_PATH, prefer: str = "auto") -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(str(path))
    kri, shai = source_path("kri", prefer), source_path("shai", prefer)
    if kri.startswith("https") or shai.startswith("https"):
        con.execute("INSTALL httpfs; LOAD httpfs;")
    skatt_panel = (ROOT / "data" / "processed" / "panel.parquet").as_posix()
    skatt_pos = (ROOT / "artifacts" / "position.parquet").as_posix()
    schema = (HERE / "schema.sql").read_text(encoding="utf-8")
    con.execute(
        schema.replace("{KRI}", kri)
        .replace("{SHAI}", shai)
        .replace("{SKATT_PANEL}", skatt_panel)
        .replace("{SKATT_POSITION}", skatt_pos)
    )
    return con


def run_query(con: duckdb.DuckDBPyConnection, name: str):
    sql = (HERE / "queries" / f"{name}.sql").read_text(encoding="utf-8")
    return con.execute(sql).df()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="run all queries after building")
    parser.add_argument("--source", choices=["auto", "local", "github"], default="auto")
    args = parser.parse_args()

    con = connect(DB_PATH, args.source)
    print(f"Built {DB_PATH.relative_to(ROOT)} (KRI from {source_path('kri', args.source)})")
    for name, kind in con.execute("SELECT table_name, table_type FROM information_schema.tables ORDER BY 1").fetchall():
        n = con.execute(f'SELECT count(*) FROM "{name}"').fetchall()[0][0]
        print(f"  {name:<22} {kind:<11} {n:>6} rows")
    if args.check:
        for path in sorted((HERE / "queries").glob("*.sql")):
            print(f"  ok  {path.name:<36} {len(run_query(con, path.stem)):>5} rows")


if __name__ == "__main__":
    main()
