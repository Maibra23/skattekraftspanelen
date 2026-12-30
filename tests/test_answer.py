"""Kommunbladet: the first page answers for the kommun that was asked for."""

import re
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.ui import answer
from src.ui.css import COMPARE_LINES

_ROOT = Path(__file__).resolve().parents[1]


def _run(kod: str | None = None) -> AppTest:
    app = AppTest.from_file(str(_ROOT / "app.py"), default_timeout=120)
    if kod:
        app.query_params["kommun"] = kod
    return app.run()


def _text(app: AppTest) -> str:
    return " ".join(
        getattr(e.proto, "body", "") for e in app.main if isinstance(getattr(e.proto, "body", None), str)
    )


def _truth() -> pd.DataFrame:
    position = pd.read_parquet(_ROOT / "artifacts" / "position.parquet")
    latest = position[position["year"] == position["year"].max()]
    names = pd.read_parquet(_ROOT / "data" / "processed" / "panel.parquet")[["kommun_kod", "kommun_name"]]
    latest = latest.merge(names.drop_duplicates(), on="kommun_kod")
    return latest.sort_values("relative_position", ascending=False).reset_index(drop=True)


def test_every_kommun_gets_its_own_rank_and_no_error():
    truth = _truth()
    app = _run()
    options = {o.split(" (")[0]: o for o in app.selectbox[0].options}
    # First, last, a county with one kommun, a name with a space, two in between.
    chosen = {truth.kommun_name[0], truth.kommun_name[289], "Gotland", "Östra Göinge", truth.kommun_name[100], truth.kommun_name[201]}
    for name in sorted(chosen):
        app.selectbox[0].set_value(options[name]).run()
        assert not app.exception, (name, [str(e.value) for e in app.exception])
        rank = int(truth.index[truth["kommun_name"] == name][0]) + 1
        assert f"{name} ligger på plats {rank} av 290." in _text(app)


def test_the_address_carries_the_kommun():
    app = _run("0162")
    assert "Danderyd ligger på plats 1 av 290." in _text(app)
    assert app.query_params["kommun"] in ("0162", ["0162"])


def test_an_unknown_kommun_in_the_address_falls_back():
    app = _run("9999")
    assert not app.exception
    assert "Östersund ligger på plats" in _text(app)


def test_a_peer_button_moves_to_that_kommun():
    app = _run()
    before = _text(app)
    app.button[0].click().run()
    assert not app.exception
    assert _text(app) != before


def test_the_filter_never_drops_the_chosen_kommun():
    app = _run("0162")
    app.pills(key="kb_bands").set_value([app.pills(key="kb_bands").options[-1]]).run()
    assert not app.exception
    assert app.selectbox[0].value.startswith("Danderyd")


def _contrast(a: str, b: str) -> float:
    def lum(h: str) -> float:
        rgb = [int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    high, low = sorted((lum(a), lum(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize(
    "text, ground, need",
    [("ink", "paper", 4.5), ("ink_2", "paper", 4.5), ("muted", "paper", 4.5), ("board_ink", "board", 4.5),
     ("teal", "paper", 4.5), ("paper", "ink", 4.5), ("board_ink", "paper", 3.0), ("rest", "well", 3.0)],
)
def test_colours_can_be_read(text, ground, need):
    assert _contrast(answer.TOKENS[text], answer.TOKENS[ground]) >= need


def test_comparison_lines_can_be_told_apart():
    colours, styles = zip(*COMPARE_LINES)
    assert all(_contrast(colour, answer.TOKENS["paper"]) >= 4.5 for colour in colours)
    # The chosen kommun is teal, and the average is a grey dashed line.
    assert len({*colours, answer.TOKENS["teal"], answer.TOKENS["muted"]}) == len(colours) + 2
    assert len({*styles, "dash"}) == len(styles) + 1


def test_yellow_marks_the_chosen_kommun_and_the_main_result():
    page = _text(_run("0162"))
    marked = re.findall(r'<(?:div|li) class="(?:t main|main|on)"><span>(.*?)</span>', page)
    assert sorted(marked) == ["Danderyd", "Summa", "Vårt index 2027"]


def test_html_builders_escape_names():
    assert "<b>x" not in answer.county_html([("<b>x</b>", 90.0, "90,0", True)])
    assert "<b>x" not in answer.facts_html([("<b>x</b>", "1")])


@pytest.mark.parametrize(
    "kod, heading, text",
    [
        ("0162", "Högst i Stockholms län", None),
        ("0980", "Ensam kommun i Gotlands län", "Länet har bara en kommun"),
        ("2380", "Högst i Jämtlands län", "En av länets kommuner når upp till genomsnittet 100."),
        ("0821", "Lägst i Kalmar län", None),
    ],
)
def test_the_county_section_says_where_the_kommun_stands(kod, heading, text):
    page = _text(_run(kod))
    assert heading in page
    assert text is None or text in page


def test_the_county_text_counts_the_kommuner_above_the_mean():
    truth = _truth()
    lan = pd.read_parquet(_ROOT / "data" / "processed" / "panel.parquet")[["kommun_kod", "lan_name"]].drop_duplicates()
    above = truth.merge(lan, on="kommun_kod").groupby("lan_name")["relative_position"].agg(["size", lambda s: (s >= 100).sum()])
    above.columns = ["size", "above"]
    codes = truth.merge(lan, on="kommun_kod").drop_duplicates("lan_name").set_index("lan_name")["kommun_kod"]
    none = above.index[(above["above"] == 0) & (above["size"] > 1)]
    for name in none:
        assert "Ingen av länets kommuner når upp till genomsnittet 100." in _text(_run(codes[name])), name


def test_the_forecast_says_when_it_can_go_both_ways():
    forecast = pd.read_parquet(_ROOT / "artifacts" / "forecast.parquet")
    for kod in ("2380", "0162"):
        own = forecast[forecast["kommun_kod"] == kod].iloc[0]
        spans_zero = own["lower"] < 0 < own["upper"]
        assert ("så den kan gå åt båda håll" in _text(_run(kod))) == spans_zero


def test_the_search_comes_before_the_answer_and_nothing_is_a_button_before_it():
    """The search sits in the top row, so the keyboard reaches it first."""
    app = _run()
    order = [type(e).__name__ for e in app.main]
    assert "Selectbox" in order
    assert "Button" not in order[: order.index("Selectbox")]
