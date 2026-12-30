"""Every page must actually execute against the committed artifacts.

The dashboard is deployed on Streamlit Cloud reading artifacts straight from
git, with no build step (METHODOLOGY 11.7).  A page that raises renders as a
stack trace for users, and an HTTP 200 on the page shell does not catch it --
the script runs over the websocket, after the shell is served.

These tests run each page's script for real, against the real artifacts, and
fail on any uncaught exception.  They are the check that the T1.2 cutover kept
the site working at the commit that changed it.

Pages are reached through `switch_page` rather than `AppTest.from_file`,
because the row of page links calls `st.page_link`, which needs a multipage
context to resolve.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

_PAGES = ["pages/01_Riksoversikt.py", "pages/02_Kommunjamforelse.py"]
# Absolute, because newer Streamlit resolves a relative path against this test file
_APP = Path(__file__).resolve().parent.parent / "app.py"


def _landing() -> AppTest:
    app = AppTest.from_file(str(_APP), default_timeout=120)
    app.run()
    return app


def _page(path: str) -> AppTest:
    app = _landing()
    app.switch_page(path)
    app.run()
    return app


@pytest.fixture(scope="module")
def landing() -> AppTest:
    """The method page. Its content used to be the landing page."""
    return _page("pages/03_Metod.py")


@pytest.fixture(scope="module")
def riks() -> AppTest:
    return _page(_PAGES[0])


@pytest.fixture(scope="module")
def kommun() -> AppTest:
    """The first page. The old address only forwards to it."""
    return _landing()


def test_landing_runs_without_exception(landing):
    assert not landing.exception, [str(e.value) for e in landing.exception]


def test_riksoversikt_runs_without_exception(riks):
    assert not riks.exception, [str(e.value) for e in riks.exception]


def test_kommun_page_runs_without_exception(kommun):
    assert not kommun.exception, [str(e.value) for e in kommun.exception]


@pytest.mark.parametrize("name", ["landing", "riks", "kommun"])
def test_no_page_renders_an_error_element(name, request):
    app = request.getfixturevalue(name)
    assert not app.error, [e.value for e in app.error]


def _rendered_text(app: AppTest) -> str:
    """Everything the page emitted, including st.html blocks.

    st.html lands in the tree as an UnknownElement with no `.value`, so the
    proto is read directly.  Widget elements are skipped rather than read
    through `.value`, which resolves against session state and raises for
    widgets this helper never needs.
    """
    parts = []
    for element in app.main:
        proto = getattr(element, "proto", None)
        for attr in ("body", "html"):
            text = getattr(proto, attr, None)
            if isinstance(text, str):
                parts.append(text)
    return " ".join(parts)


class TestLandingLeadsWithTheIdentifiedModel:
    def test_shows_the_within_time_panel_under_its_own_heading(self, landing):
        from src.ui.labels import SWEDISH_LABELS

        assert SWEDISH_LABELS["within_section_title"] in _rendered_text(landing)

    def test_states_that_the_panel_cannot_rank_kommuner(self, landing):
        assert "rangordna" in _rendered_text(landing).lower()

    def test_does_not_advertise_a_growth_forecast(self, landing):
        """The 2025 forecast scored r = +0.016 and no longer appears."""
        rendered = _rendered_text(landing).lower()
        assert "tillväxtprognos" not in rendered
        assert "prognos för 2025" not in rendered


class TestRiksoversiktContent:
    def test_offers_all_three_map_layers(self, riks):
        from src.ui.choropleth import MAP_LAYERS

        options = [opt for radio in riks.radio for opt in radio.options]
        for layer in MAP_LAYERS.values():
            assert layer.label in options

    def test_position_is_the_default_layer(self, riks):
        from src.ui.choropleth import MAP_LAYERS

        assert riks.radio[0].value == MAP_LAYERS["position"].label

    def test_renders_a_row_for_every_kommun(self, riks):
        assert riks.dataframe, "the kommun table is missing"
        assert len(riks.dataframe[0].value) == 290

    def test_table_carries_both_index_measures_and_their_difference(self, riks):
        from src.ui.labels import SWEDISH_LABELS

        columns = list(riks.dataframe[0].value.columns)
        joined = " ".join(columns)
        assert SWEDISH_LABELS["index_compare_ours"] in joined
        assert SWEDISH_LABELS["index_compare_scb"] in joined
        assert SWEDISH_LABELS["index_diff"] in columns

    def test_every_column_mixing_vintages_names_its_year(self, riks):
        """Position runs to a later year than the structural variables, so a
        bare column header would silently mix two vintages."""
        from src.provenance import panel_max_year
        from src.ui.labels import SWEDISH_LABELS

        columns = list(riks.dataframe[0].value.columns)
        indexed = [c for c in columns if SWEDISH_LABELS["index_compare_ours"] in c]
        assert indexed and str(panel_max_year()) in indexed[0]


class TestKommunPageContent:
    def test_selector_lists_every_kommun(self, kommun):
        assert len(kommun.selectbox[0].options) == 290

    def test_selector_is_ordered_by_position_not_by_forecast_rank(self, kommun):
        """Lowest position first; 'Rang' ordering came from the retired score."""
        first = kommun.selectbox[0].options[0]
        assert "index" in first.lower()
        assert "rang" not in first.lower()

    def test_decomposition_draws_only_identified_components(self, kommun):
        """Two attributed variables plus the residual -- never four bars."""
        import pandas as pd

        decomp = pd.read_parquet("artifacts/decomposition_cross.parquet")
        attributed = [c for c in decomp.columns if c.startswith("contrib_")]
        controls = [c for c in decomp.columns if c.startswith("control_")]
        assert len(attributed) == 2
        assert len(controls) == 2

    def test_controls_are_listed_with_their_intervals(self, kommun):
        from src.ui.labels import SWEDISH_LABELS

        tables = [df.value for df in kommun.dataframe]
        control_tables = [
            t for t in tables if SWEDISH_LABELS["vars_table_ci"] in t.columns
        ]
        assert control_tables, "controls must be shown with confidence intervals"
        assert len(control_tables[0]) == 2


class TestRetiredLayerIsGone:
    """The retired score is off the map, and its record stays on the page.

    Removing the layer must not remove the accountability: what that forecast
    scored is still stated, in the permanent backtest box instead of behind a
    radio button nobody had to press.
    """

    def test_the_map_offers_only_position_and_drift(self, riks):
        from src.ui.choropleth import MAP_LAYERS

        offered = set(riks.radio[0].options)
        assert offered == {layer.label for layer in MAP_LAYERS.values()}
        assert not any("arbarhet" in option for option in offered)

    def test_the_scored_record_survives_on_the_page(self, riks):
        text = _rendered_text(riks)
        assert "0,02" in text, "the page must still state what the score scored"
        assert "1,51 procentenheter" in text, "and what its error was"


class TestBacktestPanelIsPublished:
    """T3.3: the forecast's track record is permanent and needs no interaction.

    A dashboard that shows its own hit rate is worth more than one showing an
    untested number, and this panel is the standing defence against repeating
    the r = 0.016 history.
    """

    def test_the_panel_renders_without_any_interaction(self, riks):
        from src.ui.labels import SWEDISH_LABELS

        assert SWEDISH_LABELS["backtest_title"] in _rendered_text(riks)

    def test_it_states_the_naive_benchmark_beside_the_model(self, riks):
        from src.ui.labels import SWEDISH_LABELS

        text = _rendered_text(riks)
        assert SWEDISH_LABELS["backtest_naive"] in text
        assert SWEDISH_LABELS["backtest_persistence"] in text
        assert SWEDISH_LABELS["backtest_rmse"] in text

    def test_it_names_the_horizon_and_the_sample(self, riks):
        import pandas as pd

        forecast = pd.read_parquet("artifacts/forecast.parquet")
        text = _rendered_text(riks)
        assert str(int(forecast.iloc[0]["horizon"])) in text
        assert str(int(forecast.iloc[0]["backtest_origins"])) in text

    def test_the_table_shows_the_forecast_with_its_interval(self, riks):
        from src.ui.labels import SWEDISH_LABELS

        columns = list(riks.dataframe[0].value.columns)
        assert SWEDISH_LABELS["forecast_interval_col"] in columns
        assert any("Prognos" in c for c in columns)


class TestKommunFilter:
    """Picking kommuner by name narrows the ranking table.

    The band pills answer "show me kommuner like this one"; this answers
    "show me these kommuner". The default must stay all 290, because an
    empty selection is also what Streamlit reports before the user has
    touched the widget.
    """

    def test_the_filter_offers_every_kommun(self, riks):
        from src.ui.labels import SWEDISH_LABELS

        widget = riks.multiselect[0]
        assert widget.label == SWEDISH_LABELS["kommun_filter_label"]
        assert len(widget.options) == 290

    def test_it_shows_all_kommuner_before_anything_is_chosen(self, riks):
        assert len(riks.dataframe[0].value) == 290

    def test_choosing_kommuner_narrows_the_table_to_exactly_those(self):
        app = _page(_PAGES[0])
        app.multiselect[0].select("Filipstad").select("Danderyd")
        app.run()

        assert not app.exception, [str(e.value) for e in app.exception]
        table = app.dataframe[0].value
        assert len(table) == 2
        assert set(table.iloc[:, 0]) == {"Filipstad", "Danderyd"}

    def test_clearing_the_choice_restores_every_kommun(self):
        app = _page(_PAGES[0])
        app.multiselect[0].select("Filipstad")
        app.run()
        app.multiselect[0].unselect("Filipstad")
        app.run()

        assert len(app.dataframe[0].value) == 290
