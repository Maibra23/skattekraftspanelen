"""The head shared by all pages, and the position filter.

There is no sidebar. A phone hides a sidebar and a desktop gives it a fifth of
the width, so the links sit in the yellow board at the top of every page and
the filter sits next to what it filters.

The filter cuts on observed position against the average kommun, never on the
forecast. See METHODOLOGY section 13.4. All wording comes from labels.py.
"""

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from src.ui.css import POSITION_SCALE
from src.ui.labels import POSITION_BANDS, SWEDISH_LABELS


# ---------------------------------------------------------------------------
# Navigation configuration
# ---------------------------------------------------------------------------

_NAV_ITEMS = [
    {"key": "answer", "label": SWEDISH_LABELS["nav_answer"], "page": "app"},
    {"key": "national", "label": SWEDISH_LABELS["nav_national"], "page": "pages/01_Riksoversikt"},
    {"key": "method", "label": SWEDISH_LABELS["nav_method"], "page": "pages/03_Metod"},
]

#: Highest band first, so the pills read top-down like the legend.
_BAND_OPTIONS = [band.label for band in reversed(POSITION_BANDS)]

#: Swatches taken from the map's position ramp, so a band pill and the
#: kommuner it selects are the same colour.  The indices are the ramp's own
#: band cuts: POSITION_SCALE is anchored at 80/90/100/110/130, so entry 4 is
#: the colour above 110, entry 2 the neutral at the mean, and entry 0 the colour
#: below 90.  The neutral is near-white, which is invisible on the page
#: so the swatch carries a hairline border.
_BAND_LEGEND = [
    (POSITION_SCALE[4], POSITION_BANDS[2].label),
    (POSITION_SCALE[2], POSITION_BANDS[1].label),
    (POSITION_SCALE[0], POSITION_BANDS[0].label),
]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def _links(page_key: str) -> DeltaGenerator:
    """Brand and page links. The open page is text, the others are links.

    Returns:
        The row, so that a page can put its own controls at the end of it.
    """
    top = st.container(horizontal=True, vertical_alignment="center", gap="medium", key="kb_top")
    with top:
        st.html(f'<span class="kb-brand">{SWEDISH_LABELS["brand_title"]}</span>')
        for item in _NAV_ITEMS:
            if item["key"] == page_key:
                st.html(f'<span class="kb-here" aria-current="page">{item["label"]}</span>')
            else:
                st.page_link(f'{item["page"]}.py', label=item["label"])
    return top


def render_top(page_key: str, title: str | None = None, lead: str | None = None) -> DeltaGenerator:
    """The yellow head of a page.

    Args:
        page_key: 'answer', 'national' or 'method'. Marks the open page.
        title: Page heading. Leave out on the answer page, which writes its own
            sentence inside the same board.
        lead: One or two sentences beside the heading.

    Returns:
        The row with the links.
    """
    if title is None:
        return _links(page_key)
    with st.container(key="kb_board"):
        top = _links(page_key)
        left, right = st.columns([8, 4], vertical_alignment="bottom", gap="large")
        left.html(f'<h1 class="kb-h1 kb-h1-page">{title}</h1>')
        if lead:
            right.html(f'<p class="kb-lead">{lead}</p>')
    return top


def render_band_filter() -> list[str]:
    """Position bands as pills, with the map's own colours as a legend.

    Returns:
        The chosen band labels. Choosing none means all, so that no page ever
        shows an empty map.
    """
    with st.container(key="kb_filter"):
        chosen = st.pills(
            SWEDISH_LABELS["label_position_filter"],
            options=_BAND_OPTIONS, default=_BAND_OPTIONS, selection_mode="multi",
        )
        st.html(
            '<ul class="kb-legend">'
            + "".join(f'<li><i style="background:{c}"></i>{t}</li>' for c, t in _BAND_LEGEND)
            + f'</ul><p class="kb-p">{SWEDISH_LABELS["band_legend_note"]}</p>'
        )
    return list(chosen or _BAND_OPTIONS)
