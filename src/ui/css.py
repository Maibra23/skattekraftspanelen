"""Colour tokens, the shared style sheet, and inject_css() for every page.

Defines the COLORS dict, the DIVERGING_SCALE, POSITION_SCALE and COMPARE_LINES
lists, and GLOBAL_CSS with the rules all pages share. Epilogue and IBM Plex
Mono are served by the app itself, see .streamlit/config.toml. The rules for
the yellow board and the first page are in src/ui/answer.py.
"""

import streamlit as st

from src.ui.answer import TOKENS

# ---------------------------------------------------------------------------
# Colour tokens
# ---------------------------------------------------------------------------

COLORS = {
    "primary": "#17181A",  # Ink
    "secondary": "#0F766E",  # Teal, the one accent
    "accent": "#0F766E",  # Same teal, a second name used by older rules
    "bg": "#F6F6F3",
    "card_bg": "#FEFEFC",
    "text_primary": "#17181A",
    "text_secondary": "#3A3C40",
    "text_tertiary": "#5C5F64",
    "border": "#DEDED9",
    "grid": "#DEDED9",
    "board": TOKENS["board"],  # Yellow, only ever a ground behind dark text
    "board_ink": TOKENS["board_ink"],
}

# Diverging scale, orange (low/negative) through neutral to blue (high/positive).
# Replaced a green-to-red ramp on 2026-09-07: red-green colour deficiency affects
# roughly 8 % of men, and after the T1.2 cutover this ramp encodes five-year
# drift, which is a headline layer rather than a decorative one.  Hues are taken
# from the Okabe-Ito colour-blind-safe set and muted to match the
# page.  Blue reads as "higher" here and on the sequential position ramp, so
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

# Colour and line style for each kommun the reader adds to the kronor chart.
# At least 4.5:1 on the page, and apart from each other and from the teal of the
# chosen kommun under red-green colour deficiency.  The style repeats what the
# colour says.  "dash" is left out because it marks the average.
COMPARE_LINES = [
    ("#17181A", "solid"),
    ("#8A5A00", "dot"),
    ("#7B5EA7", "dashdot"),
    ("#12496F", "12px,3px"),
]

# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------

GLOBAL_CSS = """
:root {
    --color-ink: %(primary)s;
    --color-text: %(text_secondary)s;
    --color-muted: %(text_tertiary)s;
    --color-accent: %(accent)s;
    --color-well: %(bg)s;
    --color-paper: %(card_bg)s;
    --color-rule: %(border)s;
    --color-board: %(board)s;
    --color-board-ink: %(board_ink)s;
}

/* ---- Hide Streamlit chrome ---- */
#MainMenu, footer {visibility: hidden;}
header[data-testid="stHeader"],
div[data-testid="stDecoration"],
div[data-testid="stToolbar"] {display: none;}

/* ---- Sections ----
   A section is one thin line and space above it. No box, no shadow. */
[class*="st-key-sec_"] {
    border-top: 1px solid var(--color-rule);
    padding-top: 40px;
    margin-top: 40px;
}

/* A link to another page, in running text. */
[class*="st-key-sec_"] a[data-testid="stPageLink-NavLink"] {padding-inline: 0;}
[class*="st-key-sec_"] a[data-testid="stPageLink-NavLink"] p {
    font-size: 17px;
    font-weight: 600;
    text-decoration: underline;
    text-underline-offset: .2em;
}
[class*="st-key-sec_"] [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) + div .kb-p {margin-top: -8px;}

/* ---- Section heading, with the '?' that explains its words ----
   Pure CSS so it needs no rerun: revealed on hover and on keyboard focus.
   The heading runs inline so that the '?' follows its last word. */
.kb-head {
    position: relative;
    max-width: 22ch;
    font-size: clamp(24px, 2.4vw, 34px);
    font-weight: 700;
    line-height: 1.05;
    letter-spacing: -.04em;
    text-wrap: balance;
}

.stHtml .kb-head h2 {display: inline;}

.kb-help {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: none;
    width: 44px;
    height: 44px;
    margin: -10px 0;
    vertical-align: middle;
    letter-spacing: 0;
    cursor: help;
}

.kb-help-mark {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    border-radius: 50%%;
    border: 1px solid var(--color-muted);
    color: var(--color-ink);
    font-size: 14px;
    font-weight: 700;
    line-height: 1;
}

.kb-help:focus-visible {
    outline: 2px solid var(--color-accent);
    outline-offset: -4px;
}

.kb-help-pop {
    display: none;
    position: absolute;
    top: 100%%;
    left: 0;
    z-index: 999;
    width: min(420px, 90vw);
    padding: 16px;
    background: var(--color-paper);
    border: 1px solid var(--color-ink);
    font-size: 15px;
    font-weight: 400;
    line-height: 1.5;
    text-wrap: wrap;
    color: var(--color-text);
}

.kb-help:hover .kb-help-pop,
.kb-help:focus .kb-help-pop {display: block;}
.kb-help-item {display: block;}
.kb-help-item + .kb-help-item {margin-top: 8px;}
.kb-help-item strong {color: var(--color-ink);}

/* ---- A heading under a section heading ---- */
.kb-h3 {margin: 0; font-size: 17px; font-weight: 700; line-height: 1.3; color: var(--color-ink);}

/* ---- A row of figures ---- */
.stHtml .kb-figs {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 24px 40px;
    list-style: none;
    margin: 0;
    padding: 0;
}

.stHtml .kb-figs li {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 8px;
    margin: 0;
    padding: 12px 0;
    border-top: 2px solid var(--color-ink);
    font-size: 15px;
    line-height: 1.35;
    color: var(--color-text);
}

.kb-figs b {
    font-size: clamp(22px, 2vw, 30px);
    font-weight: 700;
    line-height: 1.1;
    letter-spacing: -.03em;
    color: var(--color-ink);
}

/* The figure that answers, on the yellow of the board. */
.stHtml .kb-figs li.main {
    padding-inline: 12px;
    background: var(--color-board);
    font-weight: 600;
    color: var(--color-board-ink);
}

/* ---- A small table that wraps instead of hiding its last column ---- */
.kb-table {
    width: 100%%;
    margin: 0;
    border-collapse: collapse;
    font-size: 16px;
    line-height: 1.4;
    color: var(--color-text);
}

.kb-table th, .kb-table td {
    border: 0;
    border-bottom: 1px solid var(--color-rule);
    padding: 12px 16px 12px 0;
    text-align: left;
    vertical-align: baseline;
}

.kb-table thead th {
    border-bottom-color: var(--color-ink);
    font-size: 15px;
    font-weight: 600;
    color: var(--color-ink);
}

.kb-table tbody th {font-weight: 600; color: var(--color-ink);}
.kb-table th:last-child, .kb-table td:last-child {padding-right: 0;}
.kb-table tr.main > * {background: var(--color-board); color: var(--color-board-ink); font-weight: 600;}
.kb-table tr.main > :first-child {box-shadow: -8px 0 0 var(--color-board);}
.kb-table tr.main > :last-child {box-shadow: 8px 0 0 var(--color-board);}

/* ---- The model as a flow: what goes in, the model, what comes out ---- */
.kb-flow {
    display: grid;
    grid-template-columns: minmax(0, 5fr) 56px minmax(0, 4fr) 56px minmax(0, 4fr);
    align-items: center;
    font-size: 16px;
    color: var(--color-ink);
}

.kb-flow p {margin: 0 0 8px; font-size: 15px; line-height: 1.4; color: var(--color-text);}
.kb-flow p:not(:first-child) {margin-top: 24px;}

.stHtml .kb-flow ul {list-style: none; margin: 0; padding: 0; display: grid; gap: 8px;}

.stHtml .kb-flow li {
    margin: 0;
    padding: 12px 16px;
    border: 2px solid var(--color-ink);
    font-size: 16px;
    font-weight: 600;
    line-height: 1.3;
}

.stHtml .kb-flow li.sure {background: var(--color-board); color: var(--color-board-ink);}
.stHtml .kb-flow li.unsure {border: 1px dashed var(--color-muted); font-weight: 400; color: var(--color-text);}
.stHtml .kb-flow li.out {border: 1px solid var(--color-muted); background: var(--color-well);}

.kb-flow-model {
    padding: 24px 16px;
    background: var(--color-ink);
    color: var(--color-paper);
    font-weight: 700;
    text-align: center;
}

.kb-flow-model span {display: block; font-size: 15px; font-weight: 400;}

/* The arrow is a line and a head drawn with borders. */
.kb-flow-arrow {position: relative; height: 16px;}
.kb-flow-arrow::before {
    content: "";
    position: absolute;
    left: 8px;
    right: 9px;
    top: 7px;
    height: 2px;
    background: var(--color-accent);
}
.kb-flow-arrow::after {
    content: "";
    position: absolute;
    right: 9px;
    top: 3px;
    width: 8px;
    height: 8px;
    border: solid var(--color-accent);
    border-width: 2px 2px 0 0;
    transform: rotate(45deg);
    box-sizing: content-box;
}

/* ---- Numbered steps ---- */
.stHtml .kb-steps {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 24px 40px;
    list-style: none;
    counter-reset: step;
    margin: 0;
    padding: 0;
}

.stHtml .kb-steps li {
    counter-increment: step;
    margin: 0;
    padding: 0;
    font-size: 16px;
    line-height: 1.5;
    color: var(--color-text);
}

.kb-steps b {display: block; margin-bottom: 4px; font-size: 17px; color: var(--color-ink);}
.kb-steps b::before {content: counter(step) ". ";}

/* ---- Terms and what they mean ---- */
.stHtml .kb-defs {
    display: grid;
    grid-template-columns: max-content minmax(0, 1fr);
    margin: 0;
    padding: 0;
    border-top: 1px solid var(--color-ink);
    font-size: 16px;
    line-height: 1.5;
}

.stHtml .kb-defs dt, .stHtml .kb-defs dd {margin: 0; padding: 12px 0; border-bottom: 1px solid var(--color-rule);}
.stHtml .kb-defs dt {padding-right: 24px; font-weight: 600; color: var(--color-ink);}
.kb-defs dd {color: var(--color-text);}

/* ---- Last line of a page ---- */
.kb-note {
    margin: 40px 0 0;
    padding-top: 24px;
    border-top: 1px solid var(--color-rule);
    font-size: 15px;
    line-height: 1.5;
    color: var(--color-muted);
}

/* ---- Accessibility: the keyboard focus is always seen ----
   Streamlit marks links and the search field with nothing at all, so every
   control gets the same dark line. */
.stApp a:focus-visible,
.stApp button:focus-visible,
.stApp summary:focus-visible,
.stApp [role="tab"]:focus-visible,
.stApp [data-testid="stRadio"] label:has(input:focus-visible),
.stApp [data-testid="stSelectbox"] div:has(> input:focus-visible),
.stApp [data-testid="stMultiSelect"] div:has(> input:focus-visible) {
    outline: 2px solid var(--color-ink) !important;
    outline-offset: 2px;
}
/* The tab row cuts what stands outside it. */
.stApp [role="tab"]:focus-visible {outline-offset: -2px;}

/* ---- Accessibility: reduced motion ---- */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
    }
}

/* ---- Tablet: columns stack, figures stand two and two ---- */
@media (max-width: 960px) {
    [class*="st-key-sec_"] div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]) {
        flex-direction: column;
        align-items: stretch;
        gap: 24px;
    }
    [class*="st-key-sec_"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        width: 100%%;
        flex: 1 1 auto;
        min-width: 0;
    }
    .stHtml .kb-figs, .stHtml .kb-steps {grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px;}
    .kb-help-pop {position: fixed; inset: auto 16px 16px; width: auto;}
}

/* ---- Phone: the flow runs downwards, tables get tighter ---- */
@media (max-width: 640px) {
    .kb-flow {grid-template-columns: minmax(0, 1fr);}
    .kb-flow-arrow {width: 40px; height: 40px; justify-self: center; transform: rotate(90deg);}
    .kb-flow-arrow::before {top: 19px;}
    .kb-flow-arrow::after {top: 15px;}
    .kb-table {font-size: 15px;}
    .kb-table thead th {font-size: 14px;}
    .kb-table th, .kb-table td {padding-right: 8px;}
    .stHtml .kb-steps {grid-template-columns: minmax(0, 1fr);}
    .stHtml .kb-defs {grid-template-columns: minmax(0, 1fr);}
    .stHtml .kb-defs dt {padding: 12px 0 0; border: 0;}
    .stHtml .kb-defs dd {padding-top: 0;}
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
