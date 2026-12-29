"""Streamlit entry point, Landing page (Startsida).

Configures the page with st.set_page_config (title 'Skattekraftspanelen
Startsida', layout='wide'), injects the global CSS, and renders the sidebar.
Page sections (in order):
  1. Hero block with navy gradient and gold accent border
  2. Concept expander; the glossary now travels to the cards that use its
     terms, behind the '?' in each card heading
  3. Stat strip, counts read from the artifacts, with an explanation beneath
  4. Modelloversikt: SVG flow diagram with explanation
  5. Variabler och koefficienter: dot-and-whisker chart, table, reading guide
  6. Samband inom kommuner over tid: the FE panel, which cannot rank kommuner
  7. Pipeline steps: Datainsamling, Rensning, Estimering, Foerklaring
  8. Navigation cards linking to Riksoversikt and Kommunjaemfoerelse
  9. Kaellor och metod credibility block

All Swedish strings come from SWEDISH_LABELS in src/ui/labels.py.
"""

import json
from datetime import datetime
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

import streamlit.components.v1 as components  # noqa: E402

from src.provenance import (  # noqa: E402
    analysis_year,
    load_provenance,
    panel_max_year,
)
from src.ui.chart_theme import get_chart_layout  # noqa: E402
from src.ui.components import (  # noqa: E402
    card_header,
    footer_note,
)
from src.ui.css import COLORS, inject_css  # noqa: E402
from src.ui.labels import (  # noqa: E402
    SWEDISH_LABELS,
    format_effect,
    format_index,
    format_interval,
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

# The stat strip used to print 290, 17, 4 and 2 as literals in the HTML.  The
# panel gained two years of skattekraft without anyone noticing the strip, so
# the counts are read from the provenance artifact and the coefficient table.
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

_UPDATED_DATE = ""
if (_ARTIFACTS_DIR / "position.parquet").exists():
    _UPDATED_DATE = datetime.fromtimestamp(
        (_ARTIFACTS_DIR / "position.parquet").stat().st_mtime
    ).strftime("%Y-%m-%d")

# What the measure is and how to read the dashboard, in one place: they were
# two expanders asking the reader to open both to get one answer. The glossary
# that used to sit beside them now travels to the sections that use its terms,
# behind the '?' in each card heading.
with st.expander(SWEDISH_LABELS["concept_skattekraft_expander"]):
    st.markdown(SWEDISH_LABELS["concept_skattekraft_text"])

# ---------------------------------------------------------------------------
# Section 2: Stat strip
# ---------------------------------------------------------------------------

_N_VARS = len(cross_df)
_N_IDENTIFIED = int(cross_df["identified"].sum())

st.html(f"""
<div class="shai-stat-strip">
    <div class="shai-stat-cell">
        <span class="shai-stat-value">{_N_KOMMUNER}</span>
        <span class="shai-stat-label">{SWEDISH_LABELS["landing_stat_kommuner"]}</span>
    </div>
    <div class="shai-stat-cell">
        <span class="shai-stat-value">{_N_YEARS}</span>
        <span class="shai-stat-label">{SWEDISH_LABELS["landing_stat_panel"]}</span>
    </div>
    <div class="shai-stat-cell">
        <span class="shai-stat-value">{_N_VARS}</span>
        <span class="shai-stat-label">{SWEDISH_LABELS["landing_stat_vars"]}</span>
    </div>
    <div class="shai-stat-cell">
        <span class="shai-stat-value">{_N_IDENTIFIED}</span>
        <span class="shai-stat-label">{SWEDISH_LABELS["landing_stat_identified"]}</span>
    </div>
</div>
""")

# Four numbers under four one-word labels said nothing on their own.  The one
# that matters most is the last: two of the four variables carry the model.
st.html(
    '<div class="shai-explanation">'
    + SWEDISH_LABELS["landing_stats_explanation"].format(
        kommuner=_N_KOMMUNER,
        years=_N_YEARS,
        first_year=_FIRST_YEAR,
        last_year=_PANEL_YEAR,
        n_vars=_N_VARS,
        n_identified=_N_IDENTIFIED,
    )
    + "</div>"
)

# ---------------------------------------------------------------------------
# Section 3: Modellöversikt (SVG flow diagram)
# ---------------------------------------------------------------------------

st.html(f"""
<div class="shai-card" style="margin-bottom:0;border-bottom:none;
                              border-radius:4px 4px 0 0;padding-bottom:0;">
    <div class="shai-card-header">
        <div><h3>{SWEDISH_LABELS["landing_model_title"]}</h3></div>
        <span class="shai-tag">{SWEDISH_LABELS["method_model_name"]}</span>
    </div>
</div>
""")

# Rendered through components.html rather than st.html: st.html sanitises
# the <svg> element away, keeping only its text nodes, so the diagram
# silently did not appear at all.  Verified 2026-09-07 by screenshot.
components.html(
    f"""
    <style>body {{ margin: 0; background: #FFFFFF;
                   font-family: system-ui, sans-serif; }}</style>
    <svg viewBox="0 0 800 170" xmlns="http://www.w3.org/2000/svg"
         style="width:100%;max-width:800px;margin:12px auto;display:block;"
         aria-hidden="true">
        <!-- Identified drivers: solid, full weight.  These two separate
             kommuner from each other; the model can tell them apart. -->
        <text x="10" y="18" font-family="system-ui, sans-serif" font-size="10"
              font-weight="700" fill="{COLORS['text_secondary']}"
              letter-spacing="0.5">{SWEDISH_LABELS["svg_identified_heading"]}</text>

        <rect x="10" y="26" width="180" height="34" rx="4"
              fill="{COLORS['bg']}" stroke="{COLORS['primary']}" stroke-width="1.5" />
        <text x="100" y="48" text-anchor="middle"
              font-family="system-ui, sans-serif" font-size="11" fill="{COLORS['text_primary']}">
            {SWEDISH_LABELS["var_education"]}</text>

        <rect x="10" y="66" width="180" height="34" rx="4"
              fill="{COLORS['bg']}" stroke="{COLORS['primary']}" stroke-width="1.5" />
        <text x="100" y="88" text-anchor="middle"
              font-family="system-ui, sans-serif" font-size="11" fill="{COLORS['text_primary']}">
            {SWEDISH_LABELS["var_unemployment"]}</text>

        <!-- Controls: dashed and muted.  They are in the model, but between
             kommuner their effect cannot be told from zero. -->
        <text x="10" y="122" font-family="system-ui, sans-serif" font-size="10"
              font-weight="700" fill="{COLORS['text_tertiary']}"
              letter-spacing="0.5">{SWEDISH_LABELS["svg_controls_heading"]}</text>

        <rect x="10" y="130" width="88" height="28" rx="4"
              fill="none" stroke="{COLORS['text_tertiary']}" stroke-width="1"
              stroke-dasharray="3 3" />
        <text x="54" y="148" text-anchor="middle"
              font-family="system-ui, sans-serif" font-size="9" fill="{COLORS['text_tertiary']}">
            {SWEDISH_LABELS["var_dependency"]}</text>

        <rect x="102" y="130" width="88" height="28" rx="4"
              fill="none" stroke="{COLORS['text_tertiary']}" stroke-width="1"
              stroke-dasharray="3 3" />
        <text x="146" y="148" text-anchor="middle"
              font-family="system-ui, sans-serif" font-size="9" fill="{COLORS['text_tertiary']}">
            {SWEDISH_LABELS["var_population"]}</text>

        <!-- Arrows: solid from the drivers, dashed from the controls -->
        <line x1="192" y1="43" x2="316" y2="62" stroke="{COLORS['accent']}"
              stroke-width="1.8" marker-end="url(#arrow)" />
        <line x1="192" y1="83" x2="316" y2="72" stroke="{COLORS['accent']}"
              stroke-width="1.8" marker-end="url(#arrow)" />
        <line x1="192" y1="144" x2="316" y2="88" stroke="{COLORS['text_tertiary']}"
              stroke-width="1" stroke-dasharray="3 3" marker-end="url(#arrow-muted)" />

        <!-- Model -->
        <rect x="320" y="46" width="170" height="52" rx="4"
              fill="{COLORS['primary']}" stroke="none" />
        <text x="405" y="68" text-anchor="middle"
              font-family="system-ui, sans-serif" font-size="12" font-weight="700"
              fill="#FFFFFF">{SWEDISH_LABELS["svg_regression_model"]}</text>
        <text x="405" y="86" text-anchor="middle"
              font-family="IBM Plex Mono" font-size="9" fill="{COLORS['accent']}">
            {SWEDISH_LABELS["svg_cross_section"]}</text>

        <!-- Outputs: an explanation of position, not a forecast -->
        <line x1="490" y1="62" x2="600" y2="45" stroke="{COLORS['accent']}"
              stroke-width="1.8" marker-end="url(#arrow)" />
        <line x1="490" y1="82" x2="600" y2="99" stroke="{COLORS['accent']}"
              stroke-width="1.8" marker-end="url(#arrow)" />

        <rect x="604" y="28" width="186" height="34" rx="4"
              fill="{COLORS['bg']}" stroke="{COLORS['border']}" />
        <text x="697" y="50" text-anchor="middle"
              font-family="system-ui, sans-serif" font-size="11" fill="{COLORS['text_primary']}">
            {SWEDISH_LABELS["svg_position"]}</text>

        <rect x="604" y="82" width="186" height="34" rx="4"
              fill="{COLORS['bg']}" stroke="{COLORS['border']}" />
        <text x="697" y="104" text-anchor="middle"
              font-family="system-ui, sans-serif" font-size="11" fill="{COLORS['text_primary']}">
            {SWEDISH_LABELS["svg_decomposition"]}</text>

        <defs>
            <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5"
                    markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" fill="{COLORS['accent']}" />
            </marker>
            <marker id="arrow-muted" viewBox="0 0 10 10" refX="9" refY="5"
                    markerWidth="5" markerHeight="5" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" fill="{COLORS['text_tertiary']}" />
            </marker>
        </defs>
    </svg>
    """,
    height=190,
)

st.html(f"""
<div class="shai-card" style="margin-top:0;border-top:none;
                              border-radius:0 0 4px 4px;padding-top:0;">
    <p style="font-family: system-ui, sans-serif; font-size: 14px;
              color: {COLORS['text_secondary']}; margin: 12px 20px 4px 20px;
              line-height: 1.6;">
        {SWEDISH_LABELS["landing_model_explanation"]}
    </p>
</div>
""")

# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Section 4: Variabler & koefficienter (effect per standard deviation)
# ---------------------------------------------------------------------------

_VAR_LABEL_MAP = {
    "unemployment_rate": SWEDISH_LABELS["var_unemployment"],
    "dependency_ratio": SWEDISH_LABELS["var_dependency"],
    "population_growth_pct": SWEDISH_LABELS["var_population"],
    "edu_share": SWEDISH_LABELS["var_education"],
}

# Effects are shown per standard deviation, with intervals.  Raw coefficients
# are not comparable across variables measured in different units: the
# dependency ratio's raw coefficient is the largest of the four and its actual
# effect the smallest but one, so a bar chart of raw betas inverts the ranking.
plot_df = cross_df.copy()
plot_df["label"] = plot_df["variable"].map(_VAR_LABEL_MAP)
plot_df = plot_df.sort_values("beta_sd")

# A dot-and-whisker, not a bar chart.  A bar encodes accumulation from zero and
# fills the space the interval needs: for education the CI runs +6.9 to +15.0,
# so a 0-to-11 bar hid its entire lower half behind the fill.  A point with a
# whisker shows the estimate and the whole interval, and makes "crosses zero"
# — the thing that decides whether a variable is identified — readable at a
# glance.  It replaced a bar chart, whose fill hid the lower half of the
# education interval entirely.
_IDENTIFIED_COLOR = {True: None, False: COLORS["text_secondary"]}


def _mark_color(value: float, identified: bool) -> str:
    """Colour by sign when the effect is real, de-emphasis grey when it is not."""
    if not identified:
        return COLORS["text_secondary"]
    return COLORS["positive"] if value >= 0 else COLORS["negative"]


plot_df = plot_df.reset_index(drop=True)
fig_coefs = go.Figure()

for _, row in plot_df.iterrows():
    colour = _mark_color(row["beta_sd"], bool(row["identified"]))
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
            "size": 12,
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
    xaxis_title=SWEDISH_LABELS["axis_beta_sd"],
    showlegend=False,
)
layout["yaxis"]["tickfont"] = {
    "family": "Epilogue, sans-serif",
    "size": 13,
    "color": COLORS["text_primary"],
}
layout["yaxis"]["tickvals"] = plot_df["label"].tolist()
layout["yaxis"]["ticktext"] = [
    "<br>".join(t.rsplit(" ", 1)) if len(t) > 22 else t for t in plot_df["label"]
]
layout["yaxis"]["showgrid"] = False
layout["xaxis"]["zeroline"] = False
layout["xaxis"]["dtick"] = 5
layout["xaxis"]["tickangle"] = 0
# Names break into two lines so that a phone keeps room for the intervals.
layout["margin"]["l"] = 148
layout["margin"]["r"] = 48
# Breathing room so the outermost whisker and its label are never clipped.
layout["xaxis"]["range"] = [
    float(plot_df["lower_ci_sd"].min()) - _span * 0.08,
    float(plot_df["upper_ci_sd"].max()) + _span * 0.16,
]
fig_coefs.update_layout(**layout)

with st.container(border=True):
    st.html(
        card_header(
            SWEDISH_LABELS["landing_vars_title"],
            tag=SWEDISH_LABELS["method_period"],
            help_terms=(
                "standardavvikelse",
                "konfidensintervall",
                "kontrollvariabel",
                "korrelation",
            ),
        )
    )
    st.html(f'<div class="shai-explanation">{SWEDISH_LABELS["landing_vars_explanation"]}</div>')
    st.plotly_chart(fig_coefs, use_container_width=True, config={"displayModeBar": False})
    st.html(f'<div class="shai-explanation">{SWEDISH_LABELS["landing_vars_scale_note"]}</div>')

    coef_table = pd.DataFrame(
        {
            SWEDISH_LABELS["vars_table_variable"]: plot_df["label"].values,
            SWEDISH_LABELS["vars_table_effect_sd"]: [
                format_effect(v) for v in plot_df["beta_sd"]
            ],
            SWEDISH_LABELS["vars_table_ci"]: [
                format_interval(lo, hi)
                for lo, hi in zip(plot_df["lower_ci_sd"], plot_df["upper_ci_sd"])
            ],
            SWEDISH_LABELS["vars_table_identified"]: [
                SWEDISH_LABELS["identified_yes"]
                if ident
                else SWEDISH_LABELS["identified_no"]
                for ident in plot_df["identified"]
            ],
        }
    )
    st.dataframe(coef_table, use_container_width=True, hide_index=True)

    # One guide rather than three. The scenario, the reading rules, the
    # worked example and the caveat were spread over two cards and three
    # expanders, so a reader had to assemble them; the example even sat under
    # the model diagram, two cards above the chart it explains.
    with st.expander(SWEDISH_LABELS["landing_vars_expander"]):
        st.markdown(SWEDISH_LABELS["landing_vars_example"])

# ---------------------------------------------------------------------------
# Section 4b: Samband inom kommuner över tid (the FE panel, T2.4)
# ---------------------------------------------------------------------------

# Physically separated from everything above, because it answers a different
# question and cannot rank kommuner.
with st.container(border=True):
    st.html(
        card_header(
            SWEDISH_LABELS["within_section_title"],
            help_terms=("skattekraft", "arbetsloshet", "forsorjningskvot"),
        )
    )
    st.html(f'<div class="shai-explanation">{SWEDISH_LABELS["within_section_lead"]}</div>')
    st.html(f'<div class="shai-explanation">{SWEDISH_LABELS["within_section_spec"]}</div>')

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

    st.dataframe(
        pd.DataFrame(
            {
                SWEDISH_LABELS["vars_table_variable"]: within_table["label"].values,
                SWEDISH_LABELS["vars_table_coef"]: [
                    f"{v:+.3f}".replace(".", ",") for v in within_table["coefficient"]
                ],
                SWEDISH_LABELS["vars_table_sig"]: [
                    _sig_label(p) for p in within_table["p_value"]
                ],
            }
        ),
        use_container_width=True,
        hide_index=True,
    )
    st.html(f'<div class="shai-explanation">{SWEDISH_LABELS["within_section_caveat"]}</div>')

    with st.expander(SWEDISH_LABELS["within_section_guide_expander"]):
        st.markdown(SWEDISH_LABELS["within_section_guide"])

# ---------------------------------------------------------------------------
# Section 4b: Age and skattekraft
# ---------------------------------------------------------------------------

_AGE_PATH = _ARTIFACTS_DIR / "age_summary.json"
if _AGE_PATH.exists():
    _age = json.loads(_AGE_PATH.read_text(encoding="utf-8"))
    with st.container(border=True):
        st.html(
            card_header(
                SWEDISH_LABELS["age_method_title"],
                help_terms=("framskrivning", "forsorjningskvot", "konfidensintervall"),
            )
        )
        for _key in ("age_method_intro", "age_method_raw"):
            _text = SWEDISH_LABELS[_key].format(
                few=format_index(_age["index_fewest_older"]), many=format_index(_age["index_most_older"])
            )
            st.html(f'<div class="shai-explanation">{_text}</div>')
        # A list and not a table: on a phone a table hides its last column,
        # and here the last column is the whole point.
        st.html(
            facts_html(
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
        )
        st.html(f'<div class="shai-explanation">{SWEDISH_LABELS["age_method_unit"]}</div>')
        for _key in ("age_method_verdict", "age_method_income", "age_method_pressure", "age_method_limits"):
            _text = SWEDISH_LABELS[_key].format(
                ratio=f"{_age['income_65'] / _age['income_20_64'] * 100:.0f}",
                year=_age["model_year"], target=_age["target_year"],
                effect=f"{_age['age_effect_pct']:.1f}".replace(".", ","),
                dep_now=f"{_age['dependency_now']:.2f}".replace(".", ","),
                dep_then=f"{_age['dependency_then']:.2f}".replace(".", ","),
                oldest=f"{_age['change_pct']['oldest']:.0f}", work=f"{_age['change_pct']['work']:.0f}",
                fewer=_age["kommuner_fewer_working"], total=_age["n_kommuner"],
            )
            st.html(f'<div class="shai-explanation">{_text}</div>')

# ---------------------------------------------------------------------------
# Section 5: Pipeline steps
# ---------------------------------------------------------------------------

steps = [
    ("01", SWEDISH_LABELS["landing_step_1"]),
    ("02", SWEDISH_LABELS["landing_step_2"]),
    ("03", SWEDISH_LABELS["landing_step_3"]),
    ("04", SWEDISH_LABELS["landing_step_4"]),
]

pipeline_html = '<div class="shai-pipeline">'
for i, (num, label) in enumerate(steps):
    pipeline_html += f"""
    <div class="shai-pipeline-step">
        <span class="shai-step-num">{num}</span>
        <span class="shai-step-label">{label}</span>
    </div>
    """
    if i < len(steps) - 1:
        pipeline_html += '<span class="shai-pipeline-arrow">&gt;</span>'
pipeline_html += '</div>'

# The four boxes shipped with no heading and no explanation, so "Rensning"
# and "Estimering" were words a reader had to guess at.
st.html(f"""
<div style="margin-top: 32px; margin-bottom: 4px;">
    <h3 style="font-family: system-ui, sans-serif; font-size: 18px;
               font-weight: 700; color: {COLORS['text_primary']}; margin: 0;">
        {SWEDISH_LABELS["landing_pipeline_title"]}
    </h3>
</div>
""")
st.html(pipeline_html)
st.html(
    '<div class="shai-explanation">'
    + SWEDISH_LABELS["landing_pipeline_explanation"].format(first_year=_FIRST_YEAR)
    + "</div>"
)

# ---------------------------------------------------------------------------
# Section 6: Navigation cards
# ---------------------------------------------------------------------------

st.html(f"""
<div style="margin-top: 32px; margin-bottom: 8px;">
    <h3 style="font-family: system-ui, sans-serif; font-size: 18px;
               font-weight: 700; color: {COLORS['text_primary']}; margin: 0;">
        {SWEDISH_LABELS["landing_nav_title"]}
    </h3>
    <p style="font-family: system-ui, sans-serif; font-size: 14px;
              color: {COLORS['text_secondary']}; margin: 4px 0 0 0;">
        {SWEDISH_LABELS["landing_nav_explanation"]}
    </p>
</div>
""")

col1, col2 = st.columns(2)

with col1:
    st.html(f"""
    <div class="shai-nav-card">
        <h4>{SWEDISH_LABELS["nav_national"]}</h4>
        <p>{SWEDISH_LABELS["landing_nav_national_desc"]}</p>
    </div>
    """)
    st.page_link("pages/01_Riksoversikt.py", label=SWEDISH_LABELS['nav_national'])

with col2:
    st.html(f"""
    <div class="shai-nav-card">
        <h4>{SWEDISH_LABELS["nav_answer"]}</h4>
        <p>{SWEDISH_LABELS["landing_nav_kommun_desc"]}</p>
    </div>
    """)
    st.page_link("app.py", label=SWEDISH_LABELS["nav_answer"])

# ---------------------------------------------------------------------------
# Section 7: Källor & metod
# ---------------------------------------------------------------------------

source_pills = [
    "SCB OE0101",
    "SCB BE0101",
    "SCB AA0003",
    "SCB UF0506",
]

pills_html = " ".join(
    f'<span class="shai-source-pill">{s}</span>' for s in source_pills
)

st.html(f"""
<div class="shai-card" style="text-align:center;">
    <div class="shai-card-header" style="justify-content:center;">
        <div><h3>{SWEDISH_LABELS["landing_sources_title"]}</h3></div>
    </div>
    <div style="margin-top:8px;">
        {pills_html}
    </div>
    <p style="font-size:13px;color:{COLORS['text_secondary']};margin-top:12px;
              line-height:1.5;text-align:left;">
        {SWEDISH_LABELS["landing_sources_explanation"]}
    </p>
    <p style="font-size:12px;color:{COLORS['text_secondary']};margin-top:12px;">
        {SWEDISH_LABELS["method_model_name"]},
        {SWEDISH_LABELS["method_period"]},
        {SWEDISH_LABELS["method_units"]}
    </p>
</div>
""")

# ---------------------------------------------------------------------------
# Section 8: Footer
# ---------------------------------------------------------------------------

st.html(footer_note(SWEDISH_LABELS["footer_source"], "v1.0", updated=_UPDATED_DATE))
