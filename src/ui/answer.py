"""Building blocks for Kommunbladet, the page that answers with a sentence.

Everything here returns HTML that survives ``st.html``: only div, span, ul and
li with classes and inline positions. ``st.html`` strips <svg>, so the strips
and bars are positioned boxes. Numbers and texts are passed in already
formatted; no wording lives here.
"""

import streamlit as st

#: The page's own colours. Contrast is measured in tests/test_answer.py.
TOKENS = {
    "paper": "#FEFEFC",
    "well": "#F6F6F3",
    "ink": "#17181A",
    "ink_2": "#3A3C40",
    "muted": "#5C5F64",
    "rule": "#DEDED9",
    "board": "#FBE070",
    "board_ink": "#1C1708",
    "teal": "#0F766E",
    "teal_soft": "#CFF3EE",
    "rest": "#55585D",
}

_CSS = """
.stApp{--g:max(24px,calc((100vw - 1360px)/2))}
[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="stExpandSidebarButton"]{display:none}
[data-testid="stHeader"]{background:transparent;height:0;min-height:0}
.st-key-kb_filter{margin-top:8px}
.st-key-kb_board:has(.kb-h1-page){margin-bottom:24px}
[data-testid="stMainBlockContainer"]{max-width:none;padding:0 var(--g) 64px}
.st-key-kb_board,.st-key-kb_body,.st-key-kb_foot{margin-inline:calc(-1*var(--g));width:calc(100%% + 2*var(--g));max-width:none}
[data-testid="stMain"]{overflow-x:clip}
.st-key-kb_board,.st-key-kb_body,.st-key-kb_foot{padding-inline:var(--g);box-sizing:border-box}
.st-key-kb_board{background:%(board)s;color:%(board_ink)s;padding-block:16px 40px}
.st-key-kb_body{padding-block:64px;gap:56px}
.st-key-kb_foot{background:%(ink)s;padding-block:64px;margin-bottom:-64px}
.stApp .st-key-kb_top[data-testid="stHorizontalBlock"]{flex-direction:row!important;flex-wrap:wrap!important}
.st-key-kb_top>div{flex:0 0 auto!important;width:auto!important;min-width:0!important}
.st-key-kb_top>div:first-child{margin-right:auto}
.st-key-kb_top a{padding-inline:0}
.kb-brand{font-weight:700;font-size:17px;letter-spacing:-.02em;color:%(board_ink)s}
.st-key-kb_board a,.st-key-kb_board a p{color:%(board_ink)s!important;font-weight:600}
.st-key-kb_board [data-testid="stSelectbox"] [role="group"]{min-height:52px;border:2px solid %(board_ink)s;border-radius:10px;background:%(paper)s}
.st-key-kb_board [data-testid="stSelectbox"] input{font-size:18px;font-weight:600;color:%(ink)s}
.st-key-kb_board button p,.st-key-kb_board button svg{color:%(board_ink)s;font-weight:600}
.kb-h1{font-size:clamp(36px,5.6vw,82px);font-weight:700;line-height:1;letter-spacing:-.05em;color:%(board_ink)s;margin:32px 0 0;max-width:15ch;text-wrap:balance}
.kb-h1-page{font-size:clamp(32px,4.2vw,60px);max-width:22ch;letter-spacing:-.045em}
.kb-here{font-weight:600;font-size:14px;color:%(board_ink)s;text-decoration:underline;text-underline-offset:.35em;text-decoration-thickness:2px;white-space:nowrap}
.kb-lead{font-size:19px;line-height:1.45;color:%(board_ink)s;max-width:34ch}
.kb-strip{position:relative;height:88px;margin-top:24px;border:0}
.kb-strip i{position:absolute;top:38px;height:24px;width:1px;background:%(board_ink)s;opacity:.42}
.kb-strip b{position:absolute;top:8px;height:54px;width:5px;margin-left:-2px;background:%(board_ink)s}
.kb-strip span{position:absolute;color:%(board_ink)s;font-size:14px;transform:translateX(-50%%);top:68px;white-space:nowrap}
.kb-strip em{position:absolute;top:6px;font-style:normal;font-weight:700;font-size:17px;white-space:nowrap;color:%(board_ink)s}
.kb-strip u{position:absolute;left:0;right:0;top:62px;height:1px;background:%(board_ink)s}
.kb-h2{font-size:clamp(24px,2.4vw,34px);font-weight:700;line-height:1.05;letter-spacing:-.04em;color:%(ink)s;margin:0;max-width:22ch;text-wrap:balance}
.kb-p{font-size:17px;line-height:1.55;color:%(ink_2)s;margin:12px 0 0;max-width:56ch}
.kb-why{display:grid;gap:16px;margin-top:24px}
.kb-why .t{display:flex;justify-content:space-between;gap:16px;font-weight:600;color:%(ink)s;font-size:16px}
.kb-num{font-family:"IBM Plex Mono",monospace;font-weight:500;font-variant-numeric:tabular-nums}
.kb-bar{position:relative;height:26px;background:%(well)s;margin-top:4px}
.kb-bar i{position:absolute;top:0;bottom:0}
.kb-bar u{position:absolute;left:50%%;top:-4px;bottom:-4px;width:1px;background:%(ink)s}
.st-key-kb_peers [data-testid="stElementContainer"]:last-child{flex:1 1 auto!important;width:auto!important;min-width:0!important}
.st-key-kb_peers [data-testid="stElementContainer"]:first-child{flex:0 0 auto!important;width:auto!important;min-width:0!important}
.kb-peer{display:flex;justify-content:space-between;gap:16px;font-size:16px;color:%(ink_2)s}
.stApp .st-key-kb_peers [data-testid="stHorizontalBlock"]{flex-direction:row!important;flex-wrap:nowrap!important;border-bottom:1px solid %(rule)s;padding-block:4px}
.stHtml .kb-list{list-style:none;margin:24px 0 0;padding:0;border-top:1px solid %(ink)s}
.stHtml .kb-list li{list-style:none;padding:0;display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:52px;border-bottom:1px solid %(rule)s;color:%(ink_2)s;font-size:16px;margin:0}
.kb-range{position:relative;height:96px;margin-top:16px;font-size:14px;color:%(ink)s}
.kb-range u{position:absolute;left:0;right:0;top:66px;height:1px;background:%(rule)s}
.kb-range s{position:absolute;left:50%%;top:20px;height:54px;width:1px;background:%(ink)s}
.kb-range i{position:absolute;top:34px;height:24px;background:%(teal_soft)s;border:1px solid %(teal)s;box-sizing:border-box}
.kb-range b{position:absolute;top:38px;width:16px;height:16px;margin-left:-8px;border-radius:50%%;background:%(teal)s}
.kb-range span{position:absolute;white-space:nowrap}
.kb-county{margin-top:24px;display:grid;gap:2px;font-size:15px;color:%(ink)s}
.kb-county div{display:grid;grid-template-columns:minmax(96px,150px) 1fr 52px;align-items:center;gap:12px;min-height:26px}
.kb-county p{position:relative;height:16px;margin:0}
.kb-county p u{position:absolute;left:0;top:8px;height:1px;background:%(rule)s}
.kb-county p i{position:absolute;top:3px;width:10px;height:10px;margin-left:-5px;border-radius:50%%;background:%(ink)s}
.kb-county p s{position:absolute;top:-6px;bottom:-6px;width:1px;background:%(muted)s}
.kb-county .on{font-weight:700}
.kb-county .on p u{height:3px;top:7px;background:%(teal)s}
.kb-county .on p i{width:16px;height:16px;top:0;margin-left:-8px;background:%(teal)s}
.kb-county div>span:last-child{text-align:right}
.st-key-kb_peers button{justify-content:flex-start;padding:0;min-height:44px}
.st-key-kb_peers button p{font-weight:600;text-decoration:underline;text-underline-offset:.2em;text-decoration-color:%(muted)s}
.st-key-kb_age a{padding-inline:0}.st-key-kb_age a p{color:%(ink)s;font-weight:600;text-decoration:underline;text-underline-offset:.2em}
.stHtml .kb-list li{flex-wrap:wrap;column-gap:16px;row-gap:0;padding-block:8px}
.kb-list li>span:last-child{flex:none;margin-left:auto;text-align:right}
.kb-foot-h{font-size:clamp(24px,2.4vw,34px);font-weight:700;line-height:1.08;letter-spacing:-.04em;color:%(paper)s;max-width:22ch;margin:0}
.kb-foot-p{font-size:17px;line-height:1.55;color:%(paper)s;max-width:56ch;margin:0}
.kb-legend{display:flex;flex-wrap:wrap;gap:8px 24px;list-style:none;margin:8px 0 0;padding:0;font-size:15px;color:%(ink_2)s}
.stHtml .kb-legend li{display:flex;align-items:center;gap:8px;margin:0;padding:0;font-size:15px}
.kb-legend i{width:14px;height:14px;border:1px solid %(muted)s;box-sizing:border-box}
.shai-card,.shai-summary,.shai-kpi{border:0;border-radius:0;box-shadow:none;background:none;padding:0}
.shai-summary{font-size:17px;line-height:1.55;max-width:75ch}
.shai-kpi{border-top:2px solid %(ink)s;padding-top:12px}
.shai-kpi .shai-kpi-label{font-size:15px;font-weight:600;letter-spacing:0;text-transform:none;color:%(ink_2)s;min-height:0}
.shai-kpi .shai-kpi-value{font-size:clamp(22px,2vw,30px);letter-spacing:-.03em;line-height:1.1}
.shai-card-header h3{font-size:clamp(22px,2vw,28px);letter-spacing:-.035em;line-height:1.1}
.shai-card-header .shai-subtitle,.shai-explanation,.shai-nav-card p,.shai-vintage{font-size:15px;line-height:1.55;max-width:75ch;font-family:inherit;color:%(ink_2)s}
.shai-card-header .shai-tag,.shai-source-pill{font-size:14px;font-family:inherit;background:none;border:0;padding:0;color:%(muted)s;white-space:normal}
.shai-stat-cell .shai-stat-label,.shai-pipeline-step .shai-step-num,.shai-footer .shai-footer-source,.shai-footer .shai-footer-version{font-size:14px;letter-spacing:0;text-transform:none;color:%(muted)s}
.shai-help{min-width:28px;min-height:28px;justify-content:center}.shai-help-mark{width:22px;height:22px;font-size:14px;color:%(ink)s;border-color:%(muted)s}
.shai-help-pop{display:none;font-size:15px}.shai-help:hover .shai-help-pop,.shai-help:focus .shai-help-pop{display:block;visibility:visible;opacity:1}
.kb-body-wide [data-testid="stVerticalBlockBorderWrapper"]{border:0}
@media(max-width:900px){.shai-help-pop{position:fixed;inset:auto 16px 16px;width:auto;max-width:none;top:auto}.st-key-kb_body>[data-testid="stLayoutWrapper"]>[data-testid="stHorizontalBlock"]{flex-direction:column;gap:56px}.st-key-kb_body>[data-testid="stLayoutWrapper"]>[data-testid="stHorizontalBlock"]>[data-testid="stColumn"]{width:100%%;flex:1 1 auto;min-width:0}}
@media(max-width:640px){.st-key-kb_top{row-gap:0;column-gap:20px}.st-key-kb_top>div:first-child{flex:1 0 100%%!important}.kb-strip span:nth-of-type(odd){display:none}.kb-peer{font-size:15px}.kb-peer>span:first-child{overflow-wrap:anywhere}.stApp{--g:16px}.st-key-kb_body{padding-block:40px;gap:40px}.kb-h1{margin-top:12px}.kb-county div{grid-template-columns:104px 1fr 48px;gap:8px}}
""" % TOKENS


def escape(text: str) -> str:
    """Make text safe between tags and inside a quoted attribute."""
    for char, entity in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ('"', "&quot;")):
        text = str(text).replace(char, entity)
    return text


def inject_answer_css() -> None:
    """Styles for this page only. Call once, after ``inject_css``."""
    st.html(f"<style>{_CSS}</style>")


def strip_html(
    values: list[float], current: float, label: str, aria: str,
    ticks: tuple[int, ...] = (80, 100, 125, 150, 175, 200),
) -> str:
    """Every kommun as a mark on one line, the chosen one named."""
    low, high = min(values) - 2, max(values) + 2
    span = high - low

    def at(value: float) -> float:
        return round((value - low) / span * 100, 2)

    marks = "".join(f'<i style="left:{at(v)}%"></i>' for v in values)
    axis = "".join(
        f'<span style="left:{at(t)}%">{t}</span>' for t in ticks if low <= t <= high
    )
    x = at(current)
    side = f"right:{100 - x}%;margin-right:12px" if x > 70 else f"left:{x}%;margin-left:12px"
    return (
        f'<div class="kb-strip" role="img" aria-label="{escape(aria)}">{marks}<u></u>{axis}'
        f'<b style="left:{x}%"></b><em style="{side}">{escape(label)}</em></div>'
    )


def why_html(rows: list[tuple[str, float, str, bool]], total_label: str = "", total: str = "") -> str:
    """Diverging bars. Rows are (name, value, formatted value, identified)."""
    top = max(1.0, *(abs(value) for _, value, _, _ in rows))
    out = []
    for name, value, shown, identified in rows:
        width = abs(value) / top * 48
        left = 50 - width if value < 0 else 50
        colour = TOKENS["teal"] if identified else TOKENS["rest"]
        out.append(
            f'<div><div class="t"><span>{escape(name)}</span><span class="kb-num">{escape(shown)}</span></div>'
            f'<div class="kb-bar"><i style="left:{left:.1f}%;width:{width:.1f}%;background:{colour}"></i><u></u></div></div>'
        )
    if total_label:
        out.append(
            f'<div class="t"><span>{escape(total_label)}</span><span class="kb-num">{escape(total)}</span></div>'
        )
    return f'<div class="kb-why">{"".join(out)}</div>'


def range_html(
    value: float, low: float, high: float, shown_low: str, shown_high: str,
    labels: tuple[str, str, str], aria: str, reach: float = 9.0,
) -> str:
    """A forecast as a range around no change. ``labels`` are left, middle, right."""
    reach = max(reach, abs(low), abs(high))

    def at(v: float) -> float:
        return round(50 + v / reach * 47, 1)

    left, middle, right = (escape(t) for t in labels)
    return (
        f'<div class="kb-range" role="img" aria-label="{escape(aria)}"><u></u><s></s>'
        f'<i style="left:{at(low)}%;width:{at(high) - at(low):.1f}%"></i><b style="left:{at(value)}%"></b>'
        f'<span style="right:{100 - at(low):.1f}%;top:8px">{escape(shown_low)}</span>'
        f'<span style="left:{at(high)}%;top:8px">{escape(shown_high)}</span>'
        f'<span style="left:0;top:78px">{left}</span><span style="left:50%;top:78px;transform:translateX(-50%)">{middle}</span>'
        f'<span style="right:0;top:78px">{right}</span></div>'
    )


def county_html(rows: list[tuple[str, float, str, bool]], floor: float = 70.0) -> str:
    """The kommuner of a county in order. Rows are (name, index, shown, chosen)."""
    top = max(100.0, *(value for _, value, _, _ in rows))

    def at(v: float) -> float:
        return round((v - floor) / (top - floor) * 97, 1)

    return '<div class="kb-county">' + "".join(
        f'<div class="{"on" if chosen else ""}"><span>{escape(name)}</span><p><s style="left:{at(100)}%"></s>'
        f'<u style="width:{at(value)}%"></u><i style="left:{at(value)}%"></i></p><span>{escape(shown)}</span></div>'
        for name, value, shown, chosen in rows
    ) + "</div>"


def facts_html(rows: list[tuple[str, str]]) -> str:
    """A plain list of label and value."""
    return '<ul class="kb-list">' + "".join(
        f'<li><span>{escape(k)}</span><span class="kb-num">{escape(v)}</span></li>' for k, v in rows
    ) + "</ul>"
