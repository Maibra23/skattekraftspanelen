"""SQL-lagret måste ge samma svar som Python-pipelinen och README.

Varje test kör en fråga i sql/queries mot en DuckDB-databas i minnet, byggd från
data/processed och artifacts. Testerna för Kommundatabasen hoppas över om de två
andra projekten varken finns lokalt eller går att nå på GitHub.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

duckdb = pytest.importorskip("duckdb")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sql"))
sys.path.insert(0, str(ROOT / "sql" / "kommundatabasen"))
import build_database as db  # noqa: E402
import build_kommundatabasen as kdb  # noqa: E402


@pytest.fixture(scope="module")
def con():
    c = db.connect(":memory:")
    yield c
    c.close()


def test_every_query_runs(con):
    for path in sorted((ROOT / "sql" / "queries").glob("*.sql")):
        assert db.run_query(con, path.stem) is not None, path.name


def test_index_from_kronor_equals_published(con):
    df = db.run_query(con, "01_index_fran_grunden")
    assert len(df) == 4930
    assert (df["index_sql"] - df["index_publicerat"]).abs().max() < 1e-9


def test_two_indices_differ_by_level_not_rank(con):
    row = db.run_query(con, "02_tva_index").set_index("year").loc[2026]
    assert 7 <= row["medelskillnad_indexenheter"] <= 9
    assert row["rangkorrelation"] >= 0.998


def test_highest_and_lowest_2026(con):
    df = db.run_query(con, "03_hogst_och_lagst")
    top, bottom = df.iloc[0], df.iloc[-1]
    assert (top["kommun_name"], top["kronor_per_invanare"], top["index"]) == ("Danderyd", 517000, 208)
    assert (bottom["kommun_name"], bottom["kronor_per_invanare"], bottom["index"]) == ("Högsby", 198000, 80)


def test_173_fell_in_index_while_all_rose_in_kronor(con):
    row = db.run_query(con, "04_forflyttning").set_index("year").loc[2026]
    assert (row["okade_i_kronor"], row["sjonk_i_index"]) == (290, 173)
    assert row["max_avvikelse_mot_artefakt"] < 1e-9


def test_national_mean_growth(con):
    df = db.run_query(con, "05_riksgenomsnitt").set_index("year")
    assert (df.loc[2010, "genomsnitt_kr"], df.loc[2026, "genomsnitt_kr"]) == (162909, 248378)
    assert round(df.loc[2026, "tillvaxt_sedan_start_pct"]) == 52


def test_peers_match_the_app_logic(con):
    df = db.run_query(con, "07_jamforbara_kommuner")
    panel = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    pos = pd.read_parquet(ROOT / "artifacts" / "position.parquet")
    latest = pos[pos["year"] == pos["year"].max()].merge(
        panel[["kommun_kod", "kommun_name"]].drop_duplicates(), on="kommun_kod"
    )
    sel = latest[latest["kommun_name"] == "Eskilstuna"].iloc[0]
    peers = latest[latest["kommun_kod"] != sel["kommun_kod"]].copy()
    peers["_gap"] = (peers["relative_position"] - sel["relative_position"]).abs()
    assert df["jamforbar_kommun"].tolist() == peers.nsmallest(5, "_gap")["kommun_name"].tolist()


def test_panel_complete_where_expected(con):
    df = db.run_query(con, "11_datakvalitet").set_index("year")
    assert (df["rader"] == 290).all() and (df["dubbletter"] == 0).all()
    assert (df["saknar_skattekraft"] == 0).all()
    assert df.loc[2010:2024, ["saknar_arbetsloshet", "saknar_utbildning"]].to_numpy().sum() == 0


@pytest.fixture(scope="module")
def kcon():
    try:
        c = kdb.connect(":memory:")
    except Exception as exc:  # no local clones and no network
        pytest.skip(f"Kommundatabasen kunde inte byggas: {exc}")
    yield c
    c.close()


def test_kommundatabasen_keys_match(kcon):
    df = kdb.run_query(kcon, "01_tackning").set_index("year")
    assert (df.loc[2014:2024, "utan_motpart"] == 0).all()


def test_kommundatabasen_double_exposed(kcon):
    df = kdb.run_query(kcon, "02_dubbelt_utsatta")
    assert len(df) == 16
    assert df.iloc[0]["kommun_name"] == "Eskilstuna"


def test_kommundatabasen_crosstab_sums_to_290(kcon):
    df = kdb.run_query(kcon, "04_korstabell").set_index("kri_klass")
    assert df.to_numpy().sum() == 290
