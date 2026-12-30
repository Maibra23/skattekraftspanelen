"""The headings on Riksöversikt and Så räknas det say what the data shows.

A heading there is a finding and not a label. Some are filled in from the
artifacts when the page runs. The others are fixed text, so these tests fail
when new figures make one of them untrue.
"""

import re
from pathlib import Path

import pandas as pd
import pytest

from src.ui.components import section_header, table_html
from src.ui.labels import SWEDISH_LABELS, number_word
from tests.test_pages_render import _page, _rendered_text

_ROOT = Path(__file__).resolve().parent.parent
_ARTIFACTS = _ROOT / "artifacts"


@pytest.fixture(scope="module")
def position() -> pd.DataFrame:
    """The latest year of position, with names."""
    frame = pd.read_parquet(_ARTIFACTS / "position.parquet")
    panel = pd.read_parquet(_ROOT / "data" / "processed" / "panel.parquet")
    names = panel[["kommun_kod", "kommun_name", "lan_name"]].drop_duplicates("kommun_kod")
    return frame[frame["year"] == frame["year"].max()].merge(names, on="kommun_kod")


@pytest.fixture(scope="module")
def riks_text() -> str:
    return _rendered_text(_page("pages/01_Riksoversikt.py"))


@pytest.fixture(scope="module")
def metod_text() -> str:
    return _rendered_text(_page("pages/03_Metod.py"))


def test_map_and_histogram_headings_follow_the_data(riks_text, position):
    top = position.nlargest(10, "relative_position")["lan_name"].value_counts()
    assert SWEDISH_LABELS["map_heading_position"].format(
        n=number_word(int(top.iloc[0])).capitalize(), lan=top.index[0]
    ) in riks_text
    below = int((position["relative_position"] < 100).sum())
    assert SWEDISH_LABELS["hist_heading_position"].format(n=below, total=290) in riks_text


def _marked(page: str, tag: str) -> list[str]:
    """What stands first in every element the page marks in yellow."""
    return re.findall(rf'<{tag} class="main"><(?:span|th scope="row")>(.*?)</', page)


def test_one_figure_in_a_row_is_marked(riks_text, metod_text):
    assert _marked(riks_text, "li") == [
        SWEDISH_LABELS["kpi_index_spread"], SWEDISH_LABELS["backtest_spearman"]
    ]
    assert _marked(metod_text, "li") == [SWEDISH_LABELS["landing_stat_identified"]]


def test_the_table_marks_the_variables_with_a_certain_effect(metod_text):
    """Yellow and the word Ja have to agree."""
    rows = re.findall(r'<tr class="(\w*)"><th scope="row">.*?</th>(.*?)</tr>', metod_text)
    yes = f'<td>{SWEDISH_LABELS["identified_yes"]}</td>'
    assert [bool(mark) for mark, _ in rows] == [cells.endswith(yes) for _, cells in rows]
    assert sum(bool(mark) for mark, _ in rows) == 2


def test_our_index_is_higher_than_scbs_for_every_kommun(riks_text, position):
    """The heading says always, so one exception makes it wrong."""
    assert "Vårt index ligger alltid högre än SCB:s" in riks_text
    assert (position["relative_position"] > position["tax_base_index_riket"]).all()


def test_the_forecast_beats_both_comparisons(riks_text):
    assert SWEDISH_LABELS["forecast_heading"] in riks_text
    first = pd.read_parquet(_ARTIFACTS / "forecast.parquet").iloc[0]
    assert first["backtest_rmse"] < first["backtest_naive_rmse"]
    assert first["backtest_rmse"] < first["backtest_persistence_rmse"]


def test_the_model_heading_counts_the_identified_variables(metod_text):
    coefs = pd.read_parquet(_ARTIFACTS / "coefficients_cross.parquet")
    latest = coefs[(coefs["spec"] == coefs["spec"].max()) & (coefs["variable"] != "const")]
    certain = ((latest["lower_ci_sd"] > 0) | (latest["upper_ci_sd"] < 0)).sum()
    assert SWEDISH_LABELS["landing_model_title"].format(
        n=number_word(int(certain)).capitalize(), total=number_word(len(latest))
    ) in metod_text


def test_number_word_writes_small_counts_in_words():
    assert [number_word(n) for n in (0, 2, 9, 12, 13)] == ["noll", "två", "nio", "tolv", "13"]


def test_section_parts_escape_their_text():
    assert "<b>" not in table_html(["<b>"], [["<b>", "<b>"]])
    assert "<b>" not in section_header("<b>", "<b>")
