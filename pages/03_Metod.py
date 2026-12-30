"""Streamlit page "Så räknas det": the measure, the models and the sources.

This was the first page before the kommun page took its place.  In order:

  1. What skattekraft is and how to use the pages, in an expander
  2. The size of the data, with counts read from the artifacts
  3. The model as a flow, with the variables sorted by what the data can tell
  4. The effect of each variable: chart, table and reading guide
  5. The panel model, which follows kommuner over time and cannot rank them
  6. Age and skattekraft, only when its artifact exists
  7. The way from SCB to the page, links to the other pages, and the sources

All Swedish strings come from SWEDISH_LABELS in src/ui/labels.py.
"""

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page config (must be first Streamlit call)
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Skattekraftspanelen Så räknas det",
    page_icon=None,
    layout="wide",
    menu_items={"Get Help": None, "Report a bug": None},
)

from src.provenance import (  # noqa: E402
    analysis_year,
    data_date,
    load_provenance,
    panel_max_year,
)
from src.ui.chart_theme import get_chart_layout  # noqa: E402
from src.ui.components import (  # noqa: E402
    figures_html,
    flow_html,
    footer_note,
    section_header,
    steps_html,
    table_html,
    terms_html,
    text_html,
)
from src.ui.css import COLORS, inject_css  # noqa: E402
from src.ui.labels import (  # noqa: E402
    SWEDISH_LABELS,
    format_effect,
    format_index,
    format_interval,
    number_word,
)
from src.ui.answer import facts_html, inject_answer_css  # noqa: E402
from src.ui.topbar import render_top  # noqa: E402

# ---------------------------------------------------------------------------
# Styles and page head
# ---------------------------------------------------------------------------

inject_css()
inject_answer_css()
render_top("method", SWEDISH_LABELS["title_landing"], SWEDISH_LABELS["landing_lead"])

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_ARTIFACTS_DIR = _PROJECT_ROOT / "artifacts"

# Never hardcoded: 2024 today, and it moves when SCB publishes 2025
# unemployment.  See src/provenance.py.
_ANALYSIS_YEAR = analysis_year()
_PANEL_YEAR = panel_max_year()

# The counts are read from the provenance artifact and the coefficient table.
# As literals they went stale when the panel gained two years of skattekraft.
_PROVENANCE = load_provenance()
_N_KOMMUNER = max(s["n_kommuner"] for s in _PROVENANCE["sources"].values())
_FIRST_YEAR = min(s["min_year"] for s in _PROVENANCE["sources"].values())
_N_YEARS = _PANEL_YEAR - _FIRST_YEAR + 1


@st.cache_data
def _load_cross_coefficients() -> pd.DataFrame:
    """Cross-sectional coefficients for the analysis year.

    This is the headline model: it explains why kommuner differ from each
    other, which is the question the dashboard is about.
    """
    coefs = pd.read_parquet(_ARTIFACTS_DIR / "coefficients_cross.parquet")
    return coefs[coefs["spec"] == f"year_{_ANALYSIS_YEAR}"].copy()


@st.cache_data
def _load_within_primary() -> pd.DataFrame:
    """The FE panel's primary specification, for the within-time section.

    Selected by ``role``, not by spec name: T2.4 promoted the lagged spec
    without renaming anything, because the names are a published contract.
    """
    coefs = pd.read_parquet(_ARTIFACTS_DIR / "coefficients.parquet")
    if "role" in coefs.columns:
        return coefs[coefs["role"] == "primary"].copy()
    return coefs[coefs["spec"] == "lagged"].copy()


cross_df = _load_cross_coefficients()
within_df = _load_within_primary()

# What the measure is and how to read the pages, in one place.  The glossary
# travels to the sections that use its terms, behind the '?' in each heading.
with st.expander(SWEDISH_LABELS["concept_skattekraft_expander"]):
    st.markdown(SWEDISH_LABELS["concept_skattekraft_text"])

# ---------------------------------------------------------------------------
# The size of the data
# ---------------------------------------------------------------------------

_N_VARS = len(cross_df)
_N_IDENTIFIED = int(cross_df["identified"].sum())

st.html(
    figures_html(
        [
            (SWEDISH_LABELS["landing_stat_kommuner"], str(_N_KOMMUNER)),
            (SWEDISH_LABELS["landing_stat_panel"], str(_N_YEARS)),
            (SWEDISH_LABELS["landing_stat_vars"], str(_N_VARS)),
            (SWEDISH_LABELS["landing_stat_identified"], str(_N_IDENTIFIED)),
        ],
        main=SWEDISH_LABELS["landing_stat_identified"],
    )
    # The number that matters most is the last: two of the four variables
    # carry the model.
    + text_html(
        SWEDISH_LABELS["landing_stats_explanation"].format(
            kommuner=_N_KOMMUNER,
            years=_N_YEARS,
            first_year=_FIRST_YEAR,
            last_year=_PANEL_YEAR,
            n_vars=_N_VARS,
            n_identified=_N_IDENTIFIED,
        )
    )
)

# ---------------------------------------------------------------------------
# The model as a flow
# ---------------------------------------------------------------------------

_VAR_LABEL_MAP = {
    "unemployment_rate": SWEDISH_LABELS["var_unemployment"],
    "dependency_ratio": SWEDISH_LABELS["var_dependency"],
    "population_growth_pct": SWEDISH_LABELS["var_population"],
    "edu_share": SWEDISH_LABELS["var_education"],
}

_by_effect = cross_df.sort_values("beta_sd", key=abs, ascending=False)


def _variables(identified: bool) -> list[str]:
    """Names of the variables whose effect is, or is not, told from zero."""
    chosen = _by_effect[_by_effect["identified"].astype(bool) == identified]
    return [_VAR_LABEL_MAP[v] for v in chosen["variable"]]


with st.container(key="sec_model"):
    _head_col, _text_col = st.columns([5, 7], gap="large")
    _head_col.html(
        section_header(
            SWEDISH_LABELS["landing_model_title"].format(
                n=number_word(_N_IDENTIFIED).capitalize(), total=number_word(_N_VARS)
            )
        )
    )
    _text_col.html(text_html(SWEDISH_LABELS["landing_model_explanation"]))
    st.html(
        flow_html(
            drivers=(SWEDISH_LABELS["svg_identified_heading"], _variables(True)),
            controls=(SWEDISH_LABELS["svg_controls_heading"], _variables(False)),
            model=(SWEDISH_LABELS["svg_regression_model"], SWEDISH_LABELS["svg_cross_section"]),
            results=[SWEDISH_LABELS["svg_position"], SWEDISH_LABELS["svg_decomposition"]],
        )
    )

# ---------------------------------------------------------------------------
# The effect of each variable
# ---------------------------------------------------------------------------

# Effects are shown per standard deviation, with intervals.  Raw coefficients
# are not comparable across variables measured in different units: the
# dependency ratio's raw coefficient is the largest of the four and its actual
# effect the smallest but one, so a chart of raw betas inverts the ranking.
plot_df = cross_df.copy()
plot_df["label"] = plot_df["variable"].map(_VAR_LABEL_MAP)
plot_df = plot_df.sort_values("beta_sd")

# A dot with a whisker and not a bar.  A bar fills the space the interval needs:
# for education the interval runs from +6.9 to +15.0, and a bar from 0 to 11 hid
# its lower half.  Here "crosses zero", which decides whether a variable is
# identified, can be read at a glance.  Teal is a measured effect and grey is
# one the model cannot tell from zero, as on the first page.
plot_df = plot_df.reset_index(drop=True)
fig_coefs = go.Figure()

for _, row in plot_df.iterrows():
    colour = COLORS["accent"] if row["identified"] else COLORS["text_tertiary"]
    fig_coefs.add_trace(
        go.Scatter(
            x=[row["beta_sd"]],
            y=[row["label"]],
            mode="markers",
            marker={
                "size": 13,
                "color": colour,
                # A 2px surface ring keeps the marker legible where it overlaps
                # its own whisker.
                "line": {"width": 2, "color": COLORS["card_bg"]},
            },
            error_x={
                "type": "data",
                "symmetric": False,
                "array": [row["upper_ci_sd"] - row["beta_sd"]],
                "arrayminus": [row["beta_sd"] - row["lower_ci_sd"]],
                "color": colour,
                "thickness": 2,
                "width": 7,
            },
            hovertemplate=(
                f"<b>{row['label']}</b><br>"
                + format_effect(row["beta_sd"]) + " "
                + SWEDISH_LABELS["unit_index_points"]
                + "<br>95 % KI "
                + format_interval(row["lower_ci_sd"], row["upper_ci_sd"])
                + "<extra></extra>"
            ),
            showlegend=False,
        )
    )

# Values sit in a fixed column at the right, in text ink rather than the mark
# colour.  Following each whisker's own end put the unemployment label on top
# of the zero line; a column also reads like the table beneath it.
_span = float(plot_df["upper_ci_sd"].max() - plot_df["lower_ci_sd"].min())
_label_x = float(plot_df["upper_ci_sd"].max()) + _span * 0.05
fig_coefs.add_trace(
    go.Scatter(
        x=[_label_x] * len(plot_df),
        y=plot_df["label"],
        mode="text",
        text=[format_effect(v) for v in plot_df["beta_sd"]],
        textposition="middle right",
        textfont={
            "family": "IBM Plex Mono",
            "size": 14,
            "color": COLORS["text_primary"],
        },
        hoverinfo="skip",
        showlegend=False,
        cliponaxis=False,
    )
)

# Zero is the reference the whole chart is read against: if the whisker touches
# it, the effect cannot be told from nothing.
fig_coefs.add_vline(
    x=0,
    line_width=1.5,
    line_dash="dash",
    line_color=COLORS["text_tertiary"],
)

layout = get_chart_layout(
    height=320,
    # Two lines, or a phone cuts it off.
    xaxis_title=SWEDISH_LABELS["axis_beta_sd"].replace(" per ", "<br>per "),
    showlegend=False,
)
layout["yaxis"]["tickfont"] = {
    "family": "Epilogue, sans-serif",
    "size": 14,
    "color": COLORS["text_primary"],
}
layout["yaxis"]["showgrid"] = False
layout["xaxis"]["zeroline"] = False
layout["xaxis"]["dtick"] = 5
layout["xaxis"]["tickangle"] = 0
layout["margin"].update(l=148, r=48, t=8, b=64)
# Breathing room so the outermost whisker and its label are never clipped.
layout["xaxis"]["range"] = [
    float(plot_df["lower_ci_sd"].min()) - _span * 0.08,
    float(plot_df["upper_ci_sd"].max()) + _span * 0.3,
]
fig_coefs.update_layout(**layout)

with st.container(key="sec_vars"):
    _text_col, _chart_col = st.columns([5, 7], gap="large")
    with _text_col:
        st.html(
            section_header(
                SWEDISH_LABELS["answer_why_top"].format(
                    driver=SWEDISH_LABELS[f"driver_{_by_effect.iloc[0]['variable']}"]
                ),
                SWEDISH_LABELS["landing_vars_explanation"],
                SWEDISH_LABELS["landing_vars_scale_note"],
                help_terms=(
                    "standardavvikelse",
                    "konfidensintervall",
                    "kontrollvariabel",
                    "korrelation",
                ),
            )
        )
    with _chart_col:
        st.plotly_chart(fig_coefs, width="stretch", config={"displayModeBar": False})
        st.html(
            table_html(
                [
                    SWEDISH_LABELS["vars_table_variable"],
                    SWEDISH_LABELS["vars_table_effect"],
                    SWEDISH_LABELS["vars_table_interval"],
                    SWEDISH_LABELS["vars_table_identified"],
                ],
                [
                    [
                        row["label"],
                        format_effect(row["beta_sd"]),
                        format_interval(row["lower_ci_sd"], row["upper_ci_sd"]),
                        SWEDISH_LABELS["identified_yes" if row["identified"] else "identified_no"],
                    ]
                    for _, row in plot_df.iloc[::-1].iterrows()
                ],
                main=_variables(True),
            )
        )

    with st.expander(SWEDISH_LABELS["landing_vars_expander"]):
        st.markdown(SWEDISH_LABELS["landing_vars_example"])

# ---------------------------------------------------------------------------
# Within kommuner over time: the panel model
# ---------------------------------------------------------------------------

# A section of its own, because it answers a different question from the one
# above and cannot rank kommuner.
with st.container(key="sec_within"):
    within_table = within_df.copy()
    within_table["label"] = within_table["variable"].map(_VAR_LABEL_MAP)
    within_table = within_table.sort_values("t_stat")

    def _sig_label(p: float) -> str:
        if p < 0.001:
            return "***"
        if p < 0.01:
            return "**"
        if p < 0.05:
            return "*"
        return SWEDISH_LABELS["sig_not_significant"]

    _text_col, _table_col = st.columns([7, 5], gap="large")
    with _text_col:
        st.html(
            section_header(
                SWEDISH_LABELS["within_section_title"],
                SWEDISH_LABELS["within_section_lead"],
                SWEDISH_LABELS["within_section_spec"],
                SWEDISH_LABELS["within_section_caveat"],
                help_terms=("skattekraft", "arbetsloshet", "forsorjningskvot"),
            )
        )
    with _table_col:
        st.html(
            table_html(
                [
                    SWEDISH_LABELS["vars_table_variable"],
                    SWEDISH_LABELS["vars_table_coef"],
                    SWEDISH_LABELS["vars_table_sig"],
                ],
                [
                    [
                        row["label"],
                        f"{row['coefficient']:+.3f}".replace(".", ","),
                        _sig_label(row["p_value"]),
                    ]
                    for _, row in within_table.iterrows()
                ],
            )
        )

    with st.expander(SWEDISH_LABELS["within_section_guide_expander"]):
        st.markdown(SWEDISH_LABELS["within_section_guide"])

# ---------------------------------------------------------------------------
# Age and skattekraft
# ---------------------------------------------------------------------------

_AGE_PATH = _ARTIFACTS_DIR / "age_summary.json"
if _AGE_PATH.exists():
    _age = json.loads(_AGE_PATH.read_text(encoding="utf-8"))
    _facts = dict(
        few=format_index(_age["index_fewest_older"]),
        many=format_index(_age["index_most_older"]),
        ratio=f"{_age['income_65'] / _age['income_20_64'] * 100:.0f}",
        year=_age["model_year"],
        target=_age["target_year"],
        effect=f"{_age['age_effect_pct']:.1f}".replace(".", ","),
        dep_now=f"{_age['dependency_now']:.2f}".replace(".", ","),
        dep_then=f"{_age['dependency_then']:.2f}".replace(".", ","),
        oldest=f"{_age['change_pct']['oldest']:.0f}",
        work=f"{_age['change_pct']['work']:.0f}",
        fewer=_age["kommuner_fewer_working"],
        total=_age["n_kommuner"],
    )

    def _age_text(*keys: str) -> list[str]:
        return [SWEDISH_LABELS[f"age_method_{key}"].format(**_facts) for key in keys]

    with st.container(key="sec_age"):
        _model_col, _outlook_col = st.columns([7, 5], gap="large")
        with _model_col:
            st.html(
                section_header(
                    SWEDISH_LABELS["age_meaning_title"],
                    *_age_text("intro", "raw"),
                    help_terms=("framskrivning", "forsorjningskvot", "konfidensintervall"),
                )
                # A list and not a table: on a phone a table hides its last
                # column, and here the last column is the whole point.
                + facts_html(
                    [
                        (
                            SWEDISH_LABELS[f"age_method_row_{k}"],
                            SWEDISH_LABELS["age_method_value"].format(
                                effect=format_effect(_age[k]["effect"]),
                                interval=format_interval(_age[k]["low"], _age[k]["high"]),
                            ),
                        )
                        for k in ("raw", "adjusted")
                    ]
                )
                + text_html(*_age_text("unit", "verdict"))
            )
        with _outlook_col:
            st.html(text_html(*_age_text("income", "pressure", "limits")))

# ---------------------------------------------------------------------------
# From SCB to the page
# ---------------------------------------------------------------------------

with st.container(key="sec_pipeline"):
    st.html(
        section_header(
            SWEDISH_LABELS["landing_pipeline_title"],
            SWEDISH_LABELS["landing_pipeline_explanation"],
        )
    )
    st.html(
        steps_html(
            [
                (
                    SWEDISH_LABELS[f"landing_step_{i}"],
                    SWEDISH_LABELS[f"landing_step_{i}_text"].format(first_year=_FIRST_YEAR),
                )
                for i in range(1, 5)
            ]
        )
    )

with st.container(key="sec_sources"):
    _sources_col, _pages_col = st.columns([7, 5], gap="large")
    with _sources_col:
        st.html(
            section_header(
                SWEDISH_LABELS["landing_sources_title"],
                SWEDISH_LABELS["landing_sources_explanation"],
            )
        )
        st.html(
            terms_html(
                [
                    (code, SWEDISH_LABELS[f"source_{code.lower()}"])
                    for code in ("OE0101", "BE0101", "AA0003", "UF0506", "BE0401", "HE0110")
                ]
            )
            + text_html(
                f'{SWEDISH_LABELS["method_model_name"]}. {SWEDISH_LABELS["method_period"]}. '
                f'{SWEDISH_LABELS["method_units"]}'
            )
        )
    with _pages_col:
        st.html(section_header(SWEDISH_LABELS["landing_nav_title"]))
        for _page, _name, _what in (
            ("app.py", "nav_answer", "landing_nav_kommun_desc"),
            ("pages/01_Riksoversikt.py", "nav_national", "landing_nav_national_desc"),
        ):
            st.page_link(_page, label=SWEDISH_LABELS[_name])
            st.html(text_html(SWEDISH_LABELS[_what]))

st.html(footer_note(SWEDISH_LABELS["footer_source"], "v1.0", updated=data_date()))
