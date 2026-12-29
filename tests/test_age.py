"""Age and skattekraft: the arithmetic, the artifacts and what the pages say."""

import json
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.fetch.fetch_age import INCOME_BANDS
from src.model.age import GROUPS, build_age_table, income_per_inhabitant
from src.ui.labels import format_change

_ROOT = Path(__file__).resolve().parents[1]
_TABLE = _ROOT / "artifacts" / "age.parquet"
_SUMMARY = _ROOT / "artifacts" / "age_summary.json"


def _people(rows):
    return pd.DataFrame(rows, columns=["kommun_kod", "year", "age", "population"])


@pytest.fixture(scope="module")
def table() -> pd.DataFrame:
    return pd.read_parquet(_TABLE)


@pytest.fixture(scope="module")
def summary() -> dict:
    return json.loads(_SUMMARY.read_text(encoding="utf-8"))


def test_the_groups_cover_every_age_once():
    for age in range(0, 101):
        assert sum(low <= age <= high for _, low, high in GROUPS) == 1, age


def test_shares_and_changes_on_a_small_example():
    people = _people([
        ("0001", 2024, 10, 20), ("0001", 2024, 40, 60), ("0001", 2024, 70, 15), ("0001", 2024, 85, 5),
        ("0001", 2040, 10, 10), ("0001", 2040, 40, 60), ("0001", 2040, 70, 20), ("0001", 2040, 85, 10),
    ])
    row = build_age_table(people).iloc[0]
    assert (row["share_65_now"], row["share_65_then"]) == (20.0, 30.0)
    assert (row["change_young"], row["change_work"], row["change_oldest"]) == (-50.0, 0.0, 100.0)


def test_children_count_as_inhabitants_without_income():
    income = pd.DataFrame({"band": INCOME_BANDS, "income_tkr": [100.0] * len(INCOME_BANDS)})
    people = _people([("0001", 2024, 5, 50), ("0001", 2024, 40, 50), ("0001", 2040, 90, 100)])
    assert income_per_inhabitant(people, income) == {2024: 50.0, 2040: 100.0}


def test_every_kommun_has_a_complete_row(table):
    assert len(table) == 290 and table["kommun_kod"].is_unique and table.notna().all().all()
    for column in ("share_65_now", "share_65_then"):
        assert table[column].between(5, 60).all()
    assert (table["share_80_now"] < table["share_65_now"]).all()


def test_the_first_year_agrees_with_the_panel(table):
    """The projection starts from the same observed population as the panel."""
    panel = pd.read_parquet(_ROOT / "data" / "processed" / "panel.parquet")
    year = int(table["base_year"].iloc[0])
    ours = panel[panel["year"] == year].set_index("kommun_kod")["dependency_ratio"]
    linked = table.set_index("kommun_kod")["share_65_now"].corr(ours)
    assert linked > 0.85


def test_the_texts_still_match_the_result(summary):
    """The wording claims a clear raw link and no certain adjusted one."""
    assert summary["raw"]["high"] < 0
    assert summary["adjusted"]["low"] < 0 < summary["adjusted"]["high"]
    assert summary["index_fewest_older"] > 100 > summary["index_most_older"]
    assert summary["age_effect_pct"] > 0
    assert summary["change_pct"]["oldest"] > summary["change_pct"]["work"] > 0
    assert summary["change_pct"]["young"] < 0


def test_changes_are_written_with_a_sign_and_no_negative_zero():
    assert [format_change(v) for v in (42.6, -11.9, 0.3, -0.4)] == ["+43 %", "-12 %", "0 %", "0 %"]


def _text(app: AppTest) -> str:
    return " ".join(getattr(e.proto, "body", "") for e in app.main if isinstance(getattr(e.proto, "body", None), str))


@pytest.mark.parametrize("kod, expected", [
    ("2380", "fler i arbetsför ålder till 2040"), ("1782", "färre i arbetsför ålder till 2040"),
])
def test_the_heading_follows_the_kommun(kod, expected):
    app = AppTest.from_file(str(_ROOT / "app.py"), default_timeout=120)
    app.query_params["kommun"] = kod
    app.run()
    assert not app.exception and expected in _text(app)


def test_the_page_works_without_the_age_file(tmp_path, monkeypatch):
    """The section is left out, and nothing else is affected."""
    real = Path.exists
    monkeypatch.setattr(Path, "exists", lambda self: False if self.name == "age.parquet" else real(self))
    import streamlit as st

    st.cache_data.clear()
    app = AppTest.from_file(str(_ROOT / "app.py"), default_timeout=120).run()
    st.cache_data.clear()
    assert not app.exception and "arbetsför ålder till" not in _text(app)
