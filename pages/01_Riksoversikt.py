"""Streamlit page "Riksöversikt": all 290 kommuner at once.

Leads with relative position and drift, the reliable descriptive facts this
project has, and gives the forecast its track record in the same breath
(METHODOLOGY §13.4).  In order:

  1. Four figures: the spread, the largest fall and rise, and the fit
  2. What the spread means, and which years the data covers
  3. The map, position or five-year drift, beside a histogram of the same thing
  4. Our index against SCB's
  5. The forecast and how it did when tested, only when its artifact exists
  6. All kommuner in a table, with a CSV file

All data loaded from precomputed artifacts using @st.cache_data.
All Swedish strings come from SWEDISH_LABELS in src/ui/labels.py.
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page config (must be first Streamlit call)
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Skattekraftspanelen Riksöversikt",
    page_icon=None,
    layout="wide",
    menu_items={"Get Help": None, "Report a bug": None},
)

from src.provenance import analysis_year, data_date, panel_max_year  # noqa: E402
from src.ui.chart_theme import get_chart_layout  # noqa: E402
from src.ui.choropleth import (  # noqa: E402
    MAP_LAYERS,
    build_colormap,
    color_for,
    render_choropleth,
    resolve_layer,
)
from src.ui.components import (  # noqa: E402
    figures_html,
    footer_note,
    section_header,
    text_html,
)
from src.ui.css import COLORS, inject_css  # noqa: E402
from src.ui.filters import apply_kommun_filter  # noqa: E402
from src.ui.labels import (  # noqa: E402
    POSITION_BANDS,
    SWEDISH_LABELS,
    classify_position,
    format_index,
    format_index_points,
    format_interval,
    format_pct,
    number_word,
)
from src.ui.answer import inject_answer_css  # noqa: E402
from src.ui.topbar import render_band_filter, render_top  # noqa: E402

# ---------------------------------------------------------------------------
# Styles and page head
# ---------------------------------------------------------------------------

inject_css()
inject_answer_css()
render_top(
    "national",
    SWEDISH_LABELS["title_national"],
    f'{SWEDISH_LABELS["subtitle_national"]} till {panel_max_year()}.',
)

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_ARTIFACTS_DIR = _PROJECT_ROOT / "artifacts"

# Position runs to the panel's own last year; the model stops at the last year
# with every structural variable.  Neither is hardcoded — see src/provenance.py.
_POSITION_YEAR = panel_max_year()
_ANALYSIS_YEAR = analysis_year()


@st.cache_data
def _load_position() -> pd.DataFrame:
    """Position and drift for the latest year the panel reaches."""
    df = pd.read_parquet(_ARTIFACTS_DIR / "position.parquet")
    return df[df["year"] == _POSITION_YEAR].copy()


@st.cache_data
def _load_names() -> pd.DataFrame:
    """Kommun and län names, from the panel."""
    panel = pd.read_parquet(_PROJECT_ROOT / "data" / "processed" / "panel.parquet")
    return panel[["kommun_kod", "kommun_name", "lan_name"]].drop_duplicates()


@st.cache_data
def _load_panel_latest() -> pd.DataFrame:
    """Structural variables for the latest complete-case year, for tooltips."""
    panel = pd.read_parquet(_PROJECT_ROOT / "data" / "processed" / "panel.parquet")
    return panel[panel["year"] == _ANALYSIS_YEAR][
        ["kommun_kod", "tax_base_per_capita", "unemployment_rate", "population"]
    ].copy()


@st.cache_data
def _load_forecast() -> pd.DataFrame:
    """The five-year drift forecast, if it cleared its own gate.

    The artifact is absent when the forecast failed its backtest, which is a
    supported outcome rather than an error: Phases 0-2 are a complete product
    without a forward-looking number (METHODOLOGY §13.4).
    """
    path = _ARTIFACTS_DIR / "forecast.parquet"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)


@st.cache_data
def _load_cross_r2() -> float:
    """Cross-sectional R² for the analysis year, from the coefficient table."""
    coefs = pd.read_parquet(_ARTIFACTS_DIR / "coefficients_cross.parquet")
    row = coefs[coefs["spec"] == f"year_{_ANALYSIS_YEAR}"]
    return float(row["r_squared"].iloc[0])


forecast_df = _load_forecast()
position_df = _load_position().merge(_load_names(), on="kommun_kod", how="left")
panel_latest = _load_panel_latest()
cross_r2 = _load_cross_r2()

map_df = position_df.merge(panel_latest, on="kommun_kod", how="left")

# ---------------------------------------------------------------------------
# The spread, the largest movements and the fit
# ---------------------------------------------------------------------------

_highest = position_df.loc[position_df["relative_position"].idxmax()]
_lowest = position_df.loc[position_df["relative_position"].idxmin()]

_with_drift = position_df.dropna(subset=["drift_10y"])
_biggest_fall = _with_drift.loc[_with_drift["drift_10y"].idxmin()]
_biggest_rise = _with_drift.loc[_with_drift["drift_10y"].idxmax()]

st.html(
    figures_html(
        [
            (
                SWEDISH_LABELS["kpi_index_spread"],
                f"{format_index(_highest['relative_position'])} / "
                f"{format_index(_lowest['relative_position'])}",
            ),
            (
                SWEDISH_LABELS["kpi_largest_fall_10y"],
                f"{format_index_points(_biggest_fall['drift_10y'])}, {_biggest_fall['kommun_name']}",
            ),
            (
                SWEDISH_LABELS["kpi_largest_rise_10y"],
                f"{format_index_points(_biggest_rise['drift_10y'])}, {_biggest_rise['kommun_name']}",
            ),
            (SWEDISH_LABELS["kpi_cross_r2"], format_pct(cross_r2 * 100, decimals=0)),
        ],
        main=SWEDISH_LABELS["kpi_index_spread"],
    )
)


def _explain_figures(*pairs: tuple[str, str]) -> None:
    """What each figure in a row means, in one expander under the row."""
    with st.expander(SWEDISH_LABELS["figures_expander"]):
        st.markdown("\n\n".join(f"**{label}.** {text}" for label, text in pairs))


_explain_figures(
    (SWEDISH_LABELS["kpi_index_spread"], SWEDISH_LABELS["kpi_index_spread_tooltip"]),
    (SWEDISH_LABELS["kpi_largest_fall_10y"], SWEDISH_LABELS["kpi_largest_fall_tooltip"]),
    (SWEDISH_LABELS["kpi_largest_rise_10y"], SWEDISH_LABELS["kpi_largest_rise_tooltip"]),
    (
        SWEDISH_LABELS["kpi_cross_r2"],
        SWEDISH_LABELS["kpi_cross_r2_tooltip"].format(year=_ANALYSIS_YEAR),
    ),
)

with st.container(key="sec_spread"):
    _head_col, _text_col = st.columns([5, 7], gap="large")
    with _head_col:
        st.html(section_header(SWEDISH_LABELS["national_heading"]))
    with _text_col:
        st.html(
            text_html(
                SWEDISH_LABELS["national_position_summary"].format(
                    high_name=_highest["kommun_name"],
                    high=_highest["relative_position"],
                    low_name=_lowest["kommun_name"],
                    low=_lowest["relative_position"],
                ),
                SWEDISH_LABELS["vintage_note"].format(
                    position_year=_POSITION_YEAR, analysis_year=_ANALYSIS_YEAR
                ),
            )
        )

# ---------------------------------------------------------------------------
# The map and the histogram, under one filter
# ---------------------------------------------------------------------------

_map_section = st.container(key="sec_map")

_BAND_BY_LABEL = {band.label: band for band in POSITION_BANDS}
with _map_section:
    _selected_bands = {
        _BAND_BY_LABEL[label].key
        for label in render_band_filter()
        if label in _BAND_BY_LABEL
    }


def _band_key(index: float) -> str:
    band = classify_position(index)
    return band.key if band else ""


position_df["band_key"] = position_df["relative_position"].apply(_band_key)
filtered_df = position_df[position_df["band_key"].isin(_selected_bands)].copy()


def _map_heading(layer: str) -> str:
    """What the map shows, as a finding read from the data."""
    if layer == "drift":
        return SWEDISH_LABELS["map_heading_drift"].format(
            up=position_df.loc[position_df["drift_5y"].idxmax(), "kommun_name"],
            down=position_df.loc[position_df["drift_5y"].idxmin(), "kommun_name"],
        )
    top = position_df.nlargest(10, "relative_position")["lan_name"].value_counts()
    return SWEDISH_LABELS["map_heading_position"].format(
        n=number_word(int(top.iloc[0])).capitalize(), lan=top.index[0]
    )


col_map, col_hist = _map_section.columns([7, 5], gap="large")

with col_map:
    # The heading depends on the layer, and the choice of layer comes after it.
    _map_head = st.container()
    _layer_label = st.radio(
        SWEDISH_LABELS["map_layer_label"],
        options=[layer.label for layer in MAP_LAYERS.values()],
        index=0,
        horizontal=True,
    )
    active_layer = resolve_layer(_layer_label)
    _map_head.html(
        section_header(_map_heading(active_layer.key), help_terms=("index", "forflyttning"))
    )
    _clicked = render_choropleth(map_df, layer=active_layer)
    # The map cannot be reached by keyboard. The search on the first page can.
    _chosen = position_df[position_df["kommun_kod"] == _clicked]
    if _chosen.empty:
        st.html(text_html(SWEDISH_LABELS["map_click_hint"]))
    else:
        st.page_link(
            "app.py",
            label=SWEDISH_LABELS["map_click_link"].format(kommun=_chosen.iloc[0]["kommun_name"]),
            query_params={"kommun": _clicked},
        )
    st.html(text_html(SWEDISH_LABELS[f"map_legend_{active_layer.key}_full"]))
    with st.expander(SWEDISH_LABELS["explain_choropleth_expander"]):
        st.markdown(SWEDISH_LABELS["explain_choropleth_text"])

with col_hist:
    # The histogram follows the map: same quantity, same units, and now
    # the same colours, so a bar and the kommuner it counts are one shade.
    hist_values = filtered_df[active_layer.column].dropna()
    _heading = SWEDISH_LABELS[f"hist_heading_{active_layer.key}"].format(
        n=int((hist_values < active_layer.midpoint).sum()), total=len(hist_values)
    )
    st.html(
        section_header(
            SWEDISH_LABELS["hist_empty"] if hist_values.empty else _heading,
            help_terms=("index", "forflyttning"),
        )
    )

    # Binned here rather than by go.Histogram, for two reasons.  The bins
    # span the layer's own clipped domain, so the chart stops where the
    # map stops instead of stretching its axis out to the 211 outlier.
    # And go.Histogram bins in the browser, which leaves no bin centre on
    # the Python side to take a colour from.
    _NBINS = 30
    _lo, _hi = active_layer.vmin, active_layer.vmax
    _step = (_hi - _lo) / _NBINS
    _edges = [_lo + i * _step for i in range(_NBINS + 1)]
    _counts = [0] * _NBINS
    for _v in hist_values:
        _counts[min(max(int((_v - _lo) / _step), 0), _NBINS - 1)] += 1

    # Kommuner outside the domain are counted in the end bins, so the bars
    # still sum to 290.  The end bins say so in their hover text rather
    # than passing the pooled kommuner off as an ordinary interval.
    _n_below = int((hist_values < _lo).sum())
    _n_above = int((hist_values > _hi).sum())

    _centers = [(_edges[i] + _edges[i + 1]) / 2 for i in range(_NBINS)]
    _cmap = build_colormap(active_layer)
    _bar_colors = [color_for(active_layer, c, _cmap) for c in _centers]

    def _bin_num(value: float) -> str:
        text = f"{value:+.1f}" if active_layer.signed else f"{value:.1f}"
        return text.replace(".", ",")

    _bin_labels = [
        SWEDISH_LABELS["hist_bin_range"].format(
            low=_bin_num(_edges[i]), high=_bin_num(_edges[i + 1])
        )
        for i in range(_NBINS)
    ]
    if _n_below:
        _bin_labels[0] = SWEDISH_LABELS["hist_bin_low"].format(
            high=_bin_num(_edges[1])
        )
    if _n_above:
        _bin_labels[-1] = SWEDISH_LABELS["hist_bin_high"].format(
            low=_bin_num(_edges[-2])
        )

    fig_hist = go.Figure()
    fig_hist.add_trace(
        go.Bar(
            x=_centers,
            y=_counts,
            width=_step * 0.92,
            marker=dict(
                color=_bar_colors,
                line=dict(width=0.5, color="rgba(26, 26, 46, 0.25)"),
            ),
            customdata=[[label] for label in _bin_labels],
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                + SWEDISH_LABELS["axis_kommuner_count"]
                + ": %{y}<extra></extra>"
            ),
        )
    )

    # The band cuts the map changes colour at, and the pills above
    # it filter on.  A signed layer has none, so this draws nothing for drift.
    for _cut in active_layer.legend_ticks:
        fig_hist.add_vline(
            x=_cut,
            line_dash="dot",
            line_width=1,
            line_color=COLORS["text_tertiary"],
        )

    # Reference line: the national mean for a level, zero for a movement.
    # Both are the layer's own midpoint, which is where its ramp turns.
    fig_hist.add_vline(
        x=active_layer.midpoint,
        line_dash="dash",
        line_width=1,
        line_color=COLORS["text_secondary"],
    )

    # The median, which is the fact the reference line hides: on the
    # position layer the distribution is right-skewed, so the typical
    # kommun sits below 100 even though the mean is 100 by construction.
    if not hist_values.empty:
        _median = float(hist_values.median())
        fig_hist.add_vline(
            x=_median,
            line_dash="solid",
            line_width=1.5,
            line_color=COLORS["accent"],
            annotation_text="<b>"
            + SWEDISH_LABELS["hist_median"].format(value=_bin_num(_median))
            + "</b>",
            # Above the bars, where nothing can run into it.
            annotation=dict(
                y=1, yref="paper", yanchor="bottom", xanchor="center",
                bgcolor=COLORS["board"], borderpad=3,
            ),
            annotation_font_size=14,
            annotation_font_color=COLORS["board_ink"],
        )

    hist_layout = get_chart_layout(
        height=400,
        xaxis_title=active_layer.label,
        yaxis_title=SWEDISH_LABELS["axis_kommuner_count"],
        showlegend=False,
    )
    # Pin the axis to the layer's domain, so the bars line up with the
    # legend above the map rather than floating on an auto-fitted range.
    hist_layout["xaxis"]["range"] = [_lo, _hi]
    hist_layout["margin"].update(t=32, b=48)
    fig_hist.update_layout(**hist_layout)
    st.plotly_chart(
        fig_hist,
        width="stretch",
        config={"displayModeBar": False},
    )
    with st.expander(SWEDISH_LABELS["explain_histogram_expander"]):
        st.markdown(SWEDISH_LABELS["explain_histogram_text"])

# ---------------------------------------------------------------------------
# Our index against SCB's
# ---------------------------------------------------------------------------

with st.container(key="sec_scb"):
    _both = position_df.dropna(subset=["relative_position", "tax_base_index_riket"])
    fig_idx = go.Figure()
    _lo = float(min(_both["tax_base_index_riket"].min(), _both["relative_position"].min())) - 5
    _hi = float(max(_both["tax_base_index_riket"].max(), _both["relative_position"].max())) + 5
    # Where the two measures would agree.  Every kommun sits above it.
    fig_idx.add_trace(
        go.Scatter(
            x=[_lo, _hi], y=[_lo, _hi], mode="lines",
            line=dict(color=COLORS["text_tertiary"], width=1, dash="dash"),
            hoverinfo="skip", showlegend=False,
        )
    )
    fig_idx.add_trace(
        go.Scatter(
            x=_both["tax_base_index_riket"],
            y=_both["relative_position"],
            mode="markers",
            marker=dict(size=6, color=COLORS["secondary"], opacity=0.65),
            customdata=_both[["kommun_name"]].to_numpy(),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                + SWEDISH_LABELS["axis_scb_index"] + ": %{x:.0f}<br>"
                + SWEDISH_LABELS["axis_our_index"] + ": %{y:.0f}<extra></extra>"
            ),
            showlegend=False,
        )
    )
    idx_layout = get_chart_layout(
        height=380,
        xaxis_title=SWEDISH_LABELS["axis_scb_index"],
        yaxis_title=SWEDISH_LABELS["axis_our_index"],
        showlegend=False,
    )
    idx_layout["margin"].update(t=8, b=48)
    fig_idx.update_layout(**idx_layout)
    _text_col, _chart_col = st.columns([5, 7], gap="large")
    with _text_col:
        _always_higher = (_both["relative_position"] > _both["tax_base_index_riket"]).all()
        st.html(
            section_header(
                SWEDISH_LABELS["index_compare_higher" if _always_higher else "index_compare_title"],
                SWEDISH_LABELS["index_scatter_note"],
                help_terms=("tva_genomsnitt", "index"),
            )
        )
        with st.expander(SWEDISH_LABELS["index_compare_expander"]):
            st.markdown(SWEDISH_LABELS["index_compare_explanation"])
    with _chart_col:
        st.plotly_chart(fig_idx, width="stretch", config={"displayModeBar": False})

# ---------------------------------------------------------------------------
# The forecast and its track record
# ---------------------------------------------------------------------------


def _num(value: float, decimals: int) -> str:
    return f"{value:.{decimals}f}".replace(".", ",")


if not forecast_df.empty:
    _f = forecast_df.iloc[0]
    _horizon = int(_f["horizon"])
    # Scale the scores against how far a kommun actually moves, and against how
    # many forecasts cannot even name a direction.  Both are read from the
    # artifacts, so neither can go stale in the copy.
    _typical_move = position_df["drift_5y"].abs().median()
    _spans_zero = int(((forecast_df["lower"] < 0) & (forecast_df["upper"] > 0)).sum())

    with st.container(key="sec_forecast"):
        st.html(
            section_header(
                SWEDISH_LABELS["forecast_heading"],
                help_terms=("prognos", "traffsakerhet", "rangkorrelation"),
            )
        )
        _text_col, _test_col = st.columns(2, gap="large")
        with _text_col:
            st.html(
                f'<h3 class="kb-h3">{SWEDISH_LABELS["forecast_title"].format(horizon=_horizon)}</h3>'
                + text_html(
                    SWEDISH_LABELS["forecast_lead"].format(
                        horizon=_horizon, coverage=round(_f["interval_coverage"] * 100)
                    ),
                    SWEDISH_LABELS["backtest_verdict_better"].format(
                        rho=_num(_f["backtest_spearman"], 2),
                        rmse=_num(_f["backtest_rmse"], 1),
                        typical=_num(_typical_move, 1),
                        spans_zero=_spans_zero,
                        total=len(forecast_df),
                    ),
                )
            )
        with _test_col:
            st.html(
                f'<h3 class="kb-h3">{SWEDISH_LABELS["backtest_title"]}</h3>'
                + text_html(
                    SWEDISH_LABELS["backtest_lead"].format(
                        horizon=_horizon,
                        origins=int(_f["backtest_origins"]),
                        n=f"{int(_f['backtest_n']):,}".replace(",", " "),
                    ),
                    SWEDISH_LABELS["backtest_coverage_sentence"].format(
                        measured=f"{_f['interval_coverage_measured'] * 100:.0f} %",
                        nominal=f"{_f['interval_coverage'] * 100:.0f} %",
                    ),
                    SWEDISH_LABELS["backtest_caveat"],
                )
            )

        # Visible without a click: these scores are the standing defence
        # against shipping an unscored forecast again.
        st.html(
            figures_html(
                [
                    (SWEDISH_LABELS["backtest_spearman"], _num(_f["backtest_spearman"], 2)),
                    (SWEDISH_LABELS["backtest_rmse"], _num(_f["backtest_rmse"], 1)),
                    (SWEDISH_LABELS["backtest_naive"], _num(_f["backtest_naive_rmse"], 1)),
                    (SWEDISH_LABELS["backtest_persistence"], _num(_f["backtest_persistence_rmse"], 1)),
                ],
                main=SWEDISH_LABELS["backtest_spearman"],
            )
        )
        _explain_figures(
            *(
                (SWEDISH_LABELS[f"backtest_{k}"].rstrip("."), SWEDISH_LABELS[f"backtest_{k}_tooltip"])
                for k in ("spearman", "rmse", "naive", "persistence")
            )
        )
        with st.expander(SWEDISH_LABELS["forecast_guide_expander"]):
            st.markdown(SWEDISH_LABELS["forecast_guide"])

# ---------------------------------------------------------------------------
# All kommuner
# ---------------------------------------------------------------------------

with st.container(key="sec_table"):
    st.html(
        section_header(
            SWEDISH_LABELS["chart_ranking_title"].format(total=len(position_df)),
            SWEDISH_LABELS["table_scroll_note"],
            help_terms=("index", "forflyttning", "tva_genomsnitt", "prognos"),
        )
    )
    with st.expander(SWEDISH_LABELS["explain_ranking_expander"]):
        st.markdown(SWEDISH_LABELS["explain_ranking_text"])

    # Both index measures carry their year, because position runs to a later
    # year than the structural variables elsewhere on the page.
    _ours = SWEDISH_LABELS["col_with_year"].format(
        label=SWEDISH_LABELS["index_compare_ours"], year=_POSITION_YEAR
    )
    _scb = SWEDISH_LABELS["col_with_year"].format(
        label=SWEDISH_LABELS["index_compare_scb"], year=_POSITION_YEAR
    )

    # Pick kommuner by name. Composes with the pills above the map: they
    # narrow to a kind of kommun, this narrows to named ones.
    _chosen = st.multiselect(
        SWEDISH_LABELS["kommun_filter_label"],
        options=sorted(filtered_df["kommun_name"].dropna().unique()),
        default=[],
        placeholder=SWEDISH_LABELS["kommun_filter_placeholder"],
        help=SWEDISH_LABELS["kommun_filter_help"],
    )

    table_df = apply_kommun_filter(filtered_df, _chosen)
    table_df = table_df.sort_values("relative_position", ascending=False)
    if _chosen:
        st.html(
            text_html(
                SWEDISH_LABELS["kommun_filter_active"].format(
                    shown=len(table_df), total=len(filtered_df)
                )
            )
        )
    if not forecast_df.empty:
        table_df = table_df.merge(
            forecast_df[["kommun_kod", "drift_forecast", "lower", "upper"]],
            on="kommun_kod",
            how="left",
        )
    display_df = pd.DataFrame(
        {
            SWEDISH_LABELS["th_kommun"]: table_df["kommun_name"].values,
            SWEDISH_LABELS["th_lan"]: table_df["lan_name"].values,
            _ours: table_df["relative_position"].round(0).values,
            _scb: table_df["tax_base_index_riket"].values,
            SWEDISH_LABELS["index_diff"]: (
                table_df["relative_position"] - table_df["tax_base_index_riket"]
            ).round(0).values,
            # Movements are pre-formatted rather than left numeric. Streamlit's
            # numeric columns cannot show a Swedish decimal comma with a fixed
            # number of decimals: printf formats are C-locale, and "localized"
            # drops trailing zeros and the sign, so 17,3 sat beside a bare 14.
            # The explicit sign is what tells a reader the direction at a
            # glance, so it is worth the loss of numeric sorting on columns
            # that were never the sort key.
            SWEDISH_LABELS["drift_5y"]: [
                format_index_points(v) if pd.notna(v) else ""
                for v in table_df["drift_5y"]
            ],
            SWEDISH_LABELS["drift_10y"]: [
                format_index_points(v) if pd.notna(v) else ""
                for v in table_df["drift_10y"]
            ],
        }
    )

    if not forecast_df.empty:
        _horizon = int(forecast_df.iloc[0]["horizon"])
        display_df[SWEDISH_LABELS["forecast_col"].format(horizon=_horizon)] = [
            format_index_points(v) if pd.notna(v) else ""
            for v in table_df["drift_forecast"]
        ]
        # The interval is shown as text beside the point forecast: a bare
        # number invites more confidence than its backtest supports.
        display_df[SWEDISH_LABELS["forecast_interval_col"]] = [
            format_interval(lo, hi) if pd.notna(lo) else ""
            for lo, hi in zip(table_df["lower"], table_df["upper"])
        ]

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
        # The index beside the name, so that a phone shows it without a scroll.
        column_order=[c for c in display_df.columns if c != SWEDISH_LABELS["th_lan"]]
        + [SWEDISH_LABELS["th_lan"]],
        column_config={
            # Stays put when a phone scrolls the table sideways.
            SWEDISH_LABELS["th_kommun"]: st.column_config.TextColumn(pinned=True),
            _ours: st.column_config.NumberColumn(format="%.0f"),
            _scb: st.column_config.NumberColumn(format="%.0f"),
            SWEDISH_LABELS["index_diff"]: st.column_config.NumberColumn(format="%+.0f"),
        },
    )

    csv_data = display_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=SWEDISH_LABELS["btn_download_csv"],
        data=csv_data,
        file_name="riksoversikt_position.csv",
        mime="text/csv",
    )

st.html(footer_note(SWEDISH_LABELS["footer_source"], "v1.0", updated=data_date()))
