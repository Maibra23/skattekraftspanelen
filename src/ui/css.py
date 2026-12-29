"""Color tokens, global CSS string, and inject_css() helper for Streamlit pages.

Defines the COLORS dict (primary navy, accent gold, risk-level colors, and
neutral palette), the DIVERGING_SCALE, POSITION_SCALE and CHART_PALETTE
lists, and GLOBAL_CSS which imports Epilogue and IBM Plex Mono, served from
Google Fonts and applies the design system layout rules.  The inject_css()
function injects GLOBAL_CSS via st.html().

Note: CSS class names use the 'shai-' prefix for visual fidelity to the SHAI
reference design; only the brand mark is replaced with 'KSS'.
"""

import streamlit as st

# ---------------------------------------------------------------------------
# Color tokens (PRD §6.1, locked)
# ---------------------------------------------------------------------------

COLORS = {
    "primary": "#17181A",  # Ink
    "primary_light": "#3A3C40",  # Ink for running text
    "secondary": "#0F766E",  # Teal, the one accent
    "accent": "#0F766E",  # Same teal, a second name used by older rules
    "low_risk": "#2E7D5B",  # Green — låg risk
    "medium_risk": "#D4A03C",  # Amber — medel risk
    "high_risk": "#B94A48",  # Red — hög risk
    "bg": "#F6F6F3",
    "card_bg": "#FEFEFC",
    "text_primary": "#17181A",
    "text_secondary": "#3A3C40",
    "text_tertiary": "#5C5F64",
    "border": "#DEDED9",
    "grid": "#DEDED9",
    "hover": "#F6F6F3",
    # Sign encoding for bars and deltas.  Named for what they mean rather than
    # for risk: after the cutover the charts show contributions and effects,
    # not risk classes.  Endpoints of DIVERGING_SCALE.
    "negative": "#C2670A",
    "positive": "#2E75A8",
}

# Diverging scale, orange (low/negative) through neutral to blue (high/positive).
# Replaced a green-to-red ramp on 2026-09-07: red-green colour deficiency affects
# roughly 8 % of men, and after the T1.2 cutover this ramp encodes five-year
# drift, which is a headline layer rather than a decorative one.  Hues are taken
# from the Okabe-Ito colour-blind-safe set and muted to match the navy/gold
# brand.  Blue reads as "higher" here and on the sequential position ramp, so
# the two agree rather than competing.
DIVERGING_SCALE = [
    "#8C4A02",
    "#C2670A",
    "#E8A34A",
    "#F0F0EF",
    "#7FB3D5",
    "#2E75A8",
    "#12496F",
]

# Diverging scale for *position* — a kommun's index against the national mean.
# This replaced a single-hue sequential ramp on 2026-09-12.  The argument for
# the sequential ramp was that a diverging palette implies a meaningful
# midpoint and an index level has none; that was wrong about this index.
# The mean, 100, is a real midpoint, because the only thing the number says is
# whether a kommun sits above or below the average kommun.  What the ramp
# must not do is imply that below is *bad*, which is the retired
# vulnerability claim, so the endpoints are not red and green.
#
# ColorBrewer PRGn: purple below 100, green above, neutral at 100.  Purple and
# green stay separable under red-green colour deficiency, and the pair is
# distinct from DIVERGING_SCALE's orange-blue, so a reader can tell the two
# map layers apart at a glance while toggling between them.
#
# The five colours are anchored to explicit domain stops rather than stretched
# evenly, so the neutral lands on 100 exactly and the two outer steps fall on
# the POSITION_BANDS cuts.  See MAP_LAYERS in src/ui/choropleth.py.
POSITION_SCALE = [
    # Stop 80: deep purple.
    "#6A4C93",
    # Stop 90: light purple, the "under 90" band cut.
    "#B9A5D6",
    # Stop 100: neutral, the average kommun.
    "#EEF0F3",
    # Stop 110: sage, the "over 110" band cut.
    "#A8C4A4",
    # Stop 130: deep green.
    "#2E7D5B",
]

CHART_PALETTE = [
    "#4A6FA5",
    "#2E7D5B",
    "#C4A35A",
    "#B94A48",
    "#7B68A8",
    "#D4785A",
    "#3D8B6E",
    "#5A7FBD",
]

# ---------------------------------------------------------------------------
# Global CSS (PRD §6.2, §6.3)
# ---------------------------------------------------------------------------

GLOBAL_CSS = """
:root {
    --color-primary: %(primary)s;
    --color-primary-light: %(primary_light)s;
    --color-secondary: %(secondary)s;
    --color-accent: %(accent)s;
    --color-low-risk: %(low_risk)s;
    --color-medium-risk: %(medium_risk)s;
    --color-high-risk: %(high_risk)s;
    --color-bg: %(bg)s;
    --color-card-bg: %(card_bg)s;
    --color-text-primary: %(text_primary)s;
    --color-text-secondary: %(text_secondary)s;
    --color-text-tertiary: %(text_tertiary)s;
    --color-border: %(border)s;
    --color-grid: %(grid)s;
    --color-hover: %(hover)s;
    --font-sans: 'Epilogue', sans-serif;
    --font-mono: 'IBM Plex Mono', monospace;
}

/* ---- Hide Streamlit chrome ---- */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {display: none;}
div[data-testid="stDecoration"] {display: none;}
div[data-testid="stToolbar"] {display: none;}

/* ---- Hide auto-generated sidebar page navigation ---- */
div[data-testid="stSidebarNav"] {display: none !important;}
/* ---- Base layout ---- */
.main .block-container {
    padding: 32px 40px !important;
    max-width: 1480px !important;
}

/* ---- Typography ---- */
html, body, [class*="css"] {
    font-family: var(--font-sans) !important;
    color: var(--color-text-primary);
}

/* ---- Data vintage strip ---- */
/* The panel is ragged: position runs to a later year than the structural
   variables, so every page states which year each number comes from. */
.shai-vintage {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--color-text-tertiary);
    letter-spacing: 0.2px;
    margin: 4px 0 12px 0;
}

/* ---- KPI card ---- */
.shai-kpi {
    background: var(--color-card-bg);
    border: 1px solid var(--color-border);
    border-radius: 4px;
    padding: 18px 20px;
    position: relative;
    border-left: 3px solid var(--color-primary);
}

.shai-kpi.variant-danger {
    border-left-color: var(--color-high-risk);
}

.shai-kpi.variant-success {
    border-left-color: var(--color-low-risk);
}

.shai-kpi .shai-kpi-label {
    font-family: var(--font-sans);
    font-size: 10.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--color-text-secondary);
    margin-bottom: 6px;
}

.shai-kpi .shai-kpi-value {
    font-family: var(--font-sans);
    font-size: 32px;
    font-weight: 700;
    color: var(--color-text-primary);
    font-variant-numeric: tabular-nums;
    line-height: 1.1;
}

.shai-kpi .shai-kpi-delta {
    font-family: var(--font-mono);
    font-size: 12px;
    font-weight: 500;
    margin-top: 6px;
}

.shai-kpi .shai-kpi-delta.delta-up {
    color: var(--color-low-risk);
}

.shai-kpi .shai-kpi-delta.delta-down {
    color: var(--color-high-risk);
}

.shai-kpi .shai-kpi-delta.delta-flat {
    color: var(--color-text-tertiary);
}

/* ---- Card ---- */
.shai-card {
    background: var(--color-card-bg);
    border: 1px solid var(--color-border);
    border-radius: 4px;
    padding: 22px 24px;
    margin-bottom: 24px;
}

.shai-card-header {
    border-bottom: 1px solid var(--color-border);
    padding-bottom: 12px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.shai-card-header h3 {
    font-family: var(--font-sans);
    font-size: 15px;
    font-weight: 700;
    color: var(--color-text-primary);
    margin: 0;
}

.shai-card-header .shai-tag {
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 500;
    color: var(--color-text-tertiary);
    background: var(--color-bg);
    padding: 2px 8px;
    border-radius: 3px;
}

.shai-card-header .shai-subtitle {
    font-family: var(--font-sans);
    font-size: 12px;
    color: var(--color-text-secondary);
    margin-top: 2px;
}

/* ---- Contextual help: the '?' beside a card heading ----
   Replaces the one-page glossary expander. Pure CSS so it needs no rerun:
   revealed on hover and on keyboard focus, dismissed by moving away. The
   popup is absolutely positioned and sits above the card border, so nothing
   in the flow shifts when it opens. */
.shai-card-title-row {
    display: flex;
    align-items: center;
    gap: 6px;
}

.shai-help {
    position: relative;
    display: inline-flex;
    align-items: center;
    cursor: help;
    outline: none;
}

.shai-help-mark {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 15px;
    height: 15px;
    border-radius: 50%%;
    border: 1px solid var(--color-border);
    background: var(--color-bg);
    color: var(--color-text-tertiary);
    font-family: var(--font-sans);
    font-size: 10px;
    font-weight: 700;
    line-height: 1;
    transition: color 0.12s ease, border-color 0.12s ease;
}

.shai-help:hover .shai-help-mark,
.shai-help:focus-visible .shai-help-mark {
    color: var(--color-accent);
    border-color: var(--color-accent);
}

.shai-help-pop {
    visibility: hidden;
    opacity: 0;
    position: absolute;
    top: calc(100%% + 8px);
    left: 0;
    z-index: 999;
    width: 340px;
    max-width: 78vw;
    padding: 12px 14px;
    background: var(--color-card-bg);
    border: 1px solid var(--color-border);
    border-radius: 6px;
    box-shadow: 0 6px 20px rgba(26, 26, 46, 0.14);
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 400;
    line-height: 1.5;
    color: var(--color-text-secondary);
    text-align: left;
    white-space: normal;
    transition: opacity 0.12s ease;
}

.shai-help:hover .shai-help-pop,
.shai-help:focus-visible .shai-help-pop {
    visibility: visible;
    opacity: 1;
}

.shai-help-item {
    display: block;
}

.shai-help-item + .shai-help-item {
    margin-top: 8px;
}

.shai-help-item strong {
    color: var(--color-text-primary);
}

/* Near the right edge the popup would run off the card, so the last help in
   a row opens leftwards instead. */
.shai-help.align-right .shai-help-pop {
    left: auto;
    right: 0;
}

/* ---- Stat strip ---- */
.shai-stat-strip {
    display: flex;
    gap: 0;
    margin-bottom: 24px;
}

.shai-stat-cell {
    flex: 1;
    text-align: center;
    padding: 16px 12px;
    background: var(--color-card-bg);
    border: 1px solid var(--color-border);
    border-right: none;
}

.shai-stat-cell:first-child {
    border-radius: 4px 0 0 4px;
}

.shai-stat-cell:last-child {
    border-right: 1px solid var(--color-border);
    border-radius: 0 4px 4px 0;
}

.shai-stat-cell .shai-stat-value {
    font-family: var(--font-mono);
    font-size: 22px;
    font-weight: 500;
    color: var(--color-text-primary);
    display: block;
}

.shai-stat-cell .shai-stat-label {
    font-family: var(--font-sans);
    font-size: 10px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--color-text-tertiary);
    margin-top: 4px;
    display: block;
}

/* ---- Pipeline steps ---- */
.shai-pipeline {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0;
    margin: 24px 0;
    flex-wrap: wrap;
}

.shai-pipeline-step {
    text-align: center;
    padding: 14px 20px;
    background: var(--color-card-bg);
    border: 1px solid var(--color-border);
    border-radius: 4px;
    min-width: 140px;
}

.shai-pipeline-step .shai-step-num {
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--color-accent);
    display: block;
    margin-bottom: 4px;
}

.shai-pipeline-step .shai-step-label {
    font-family: var(--font-sans);
    font-size: 13px;
    font-weight: 600;
    color: var(--color-text-primary);
}

.shai-pipeline-arrow {
    font-size: 20px;
    color: var(--color-accent);
    padding: 0 8px;
}

/* ---- Navigation card ---- */
.shai-nav-card {
    background: var(--color-card-bg);
    border: 1px solid var(--color-border);
    border-radius: 4px;
    padding: 20px 24px;
    transition: border-color 0.2s;
    cursor: pointer;
}

.shai-nav-card:hover {
    border-color: var(--color-accent);
}

.shai-nav-card h4 {
    font-family: var(--font-sans);
    font-size: 15px;
    font-weight: 700;
    color: var(--color-text-primary);
    margin: 0 0 6px 0;
}

.shai-nav-card p {
    font-family: var(--font-sans);
    font-size: 13px;
    color: var(--color-text-secondary);
    margin: 0;
    line-height: 1.5;
}

/* ---- Source pills ---- */
.shai-source-pill {
    display: inline-block;
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 500;
    color: var(--color-text-secondary);
    background: var(--color-bg);
    border: 1px solid var(--color-border);
    padding: 4px 12px;
    border-radius: 12px;
    margin: 3px 4px;
}

/* ---- Footer ---- */
.shai-footer {
    text-align: center;
    padding: 20px 0 8px 0;
    margin-top: 32px;
    border-top: 1px solid var(--color-border);
}

.shai-footer .shai-footer-source {
    font-family: var(--font-sans);
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--color-text-tertiary);
}

.shai-footer .shai-footer-version {
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--color-text-tertiary);
    background: var(--color-bg);
    padding: 2px 8px;
    border-radius: 3px;
    margin-left: 8px;
}

/* ---- Table styling ---- */
div[data-testid="stDataFrame"] th {
    font-family: var(--font-sans) !important;
    font-size: 10.5px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
}

div[data-testid="stDataFrame"] td {
    font-family: var(--font-mono) !important;
    font-size: 12px !important;
}

/* ---- Coefficient bars ---- */
.shai-coef-bar-container {
    margin: 6px 0;
}

.shai-coef-bar-label {
    font-family: var(--font-sans);
    font-size: 12px;
    color: var(--color-text-primary);
    margin-bottom: 3px;
}

.shai-coef-bar-meta {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--color-text-secondary);
    margin-top: 2px;
}

/* ---- Download button styling ---- */
button[data-testid="stDownloadButton"] {
    font-family: var(--font-sans) !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    border: 1px solid var(--color-border) !important;
    border-radius: 4px !important;
}

/* ---- Selectbox on kommun page ---- */
div[data-testid="stSelectbox"] label {
    font-family: var(--font-sans) !important;
    font-size: 10.5px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
    color: var(--color-text-secondary) !important;
}

/* ---- Link button styling ---- */
a[data-testid="stLinkButton"] {
    font-family: var(--font-sans) !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

/* ---- Summary text box ---- */
.shai-summary {
    font-family: var(--font-sans);
    font-size: 14px;
    color: var(--color-text-secondary);
    background: var(--color-bg);
    border-left: 3px solid var(--color-accent);
    padding: 14px 20px;
    margin-bottom: 24px;
    border-radius: 0 4px 4px 0;
    line-height: 1.6;
}

/* ---- Explanation text ---- */
.shai-explanation {
    font-family: var(--font-sans);
    font-size: 13px;
    color: var(--color-text-secondary);
    margin-bottom: 12px;
    line-height: 1.5;
}

/* ---- Accessibility: reduced motion ---- */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
    }
}

/* ================================================================
   RESPONSIVE BREAKPOINTS
   ================================================================ */

/* ---- Tablet (≤ 1024px) ---- */
@media (max-width: 1024px) {
    .main .block-container {
        padding: 24px 24px !important;
    }
    .shai-kpi .shai-kpi-value {
        font-size: 26px !important;
    }
    .shai-pipeline-step {
        min-width: 100px;
        padding: 10px 14px;
    }
}

/* ---- Mobile (≤ 768px) ---- */
@media (max-width: 768px) {
    /* Full-width main content */
    .main .block-container {
        padding: 16px 14px !important;
        max-width: 100%% !important;
    }

    /* Stack all Streamlit columns vertically */
    div[data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        width: 100%% !important;
        flex: 0 0 100%% !important;
        min-width: 100%% !important;
    }

    /* Compact KPI cards */
    .shai-kpi .shai-kpi-value {
        font-size: 22px !important;
    }
    .shai-kpi {
        padding: 12px 14px;
    }

    /* Stat strip: wrap 2×2 */
    .shai-stat-strip {
        flex-wrap: wrap !important;
    }
    .shai-stat-cell {
        flex: 1 1 48%% !important;
        min-width: 0 !important;
    }

    /* Pipeline: compact and wrap */
    .shai-pipeline-step {
        min-width: 80px !important;
        padding: 8px 10px !important;
    }

}
""" % COLORS


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def inject_css() -> None:
    """Inject the global CSS stylesheet into the current Streamlit page.

    Must be called once at the top of every page, after st.set_page_config().
    Uses st.html() to write a <style> block.
    """
    st.html(f"<style>{GLOBAL_CSS}</style>")
