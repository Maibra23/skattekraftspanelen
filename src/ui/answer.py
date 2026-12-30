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
    "rest": "#55585D",
}

_CSS = """
.stApp{--g:max(24px,calc((100vw - 1360px)/2))}
[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="stExpandSidebarButton"]{display:none}
[data-testid="stHeader"]{background:transparent;height:0;min-height:0}
.st-key-kb_filter{margin-block:8px 24px}
.st-key-kb_board:has(.kb-h1-page){margin-bottom:24px}
[data-testid="stMainBlockContainer"]{max-width:none;padding:0 var(--g) 64px}
.st-key-kb_board,.st-key-kb_body,.st-key-kb_foot{margin-inline:calc(-1*var(--g));width:calc(100%% + 2*var(--g));max-width:none}
[data-testid="stMain"]{overflow-x:clip}
.st-key-kb_board,.st-key-kb_body,.st-key-kb_foot{padding-inline:var(--g);box-sizing:border-box}
.st-key-kb_board{background:%(board)s;color:%(board_ink)s;padding-block:16px 40px}
.st-key-kb_body{padding-block:64px;gap:64px}
.stApp :is(.st-key-kb_board,.st-key-kb_body,.st-key-kb_foot) [data-testid="stHorizontalBlock"]:has(>[data-testid="stColumn"]){column-gap:40px}
.st-key-kb_foot{background:%(ink)s;padding-block:64px;margin-bottom:-64px}
.stApp .st-key-kb_top[data-testid="stHorizontalBlock"]{flex-direction:row!important;flex-wrap:wrap!important}
.st-key-kb_top>div{flex:0 0 auto!important;width:auto!important;min-width:0!important}
.st-key-kb_top>div:first-child{margin-right:auto}
.st-key-kb_top a{padding-inline:0}
.stApp .st-key-kb_top>div:has([data-testid="stSelectbox"]){width:min(100%%,420px)!important;margin-left:auto}
.kb-brand{font-weight:700;font-size:17px;letter-spacing:-.02em;color:%(board_ink)s}
.st-key-kb_board a,.st-key-kb_board a p{color:%(board_ink)s!important;font-weight:600}
.st-key-kb_board [data-testid="stSelectbox"] [role="group"]{min-height:52px;border:2px solid %(board_ink)s;border-radius:10px;background:%(paper)s}
.st-key-kb_board [data-testid="stSelectbox"] input{font-size:18px;letter-spacing:-.01em;font-weight:600;color:%(ink)s;text-overflow:ellipsis}
.st-key-kb_board button p,.st-key-kb_board button svg{color:%(board_ink)s;font-weight:600}
.kb-h1{font-size:clamp(2.3rem,5.6vw,5.1rem);font-weight:700;line-height:1;letter-spacing:-.05em;color:%(board_ink)s;margin:24px 0 0;max-width:15ch;text-wrap:balance}
.st-key-kb_board:has(.kb-h1-page){gap:32px}
.kb-h1-page{margin-top:0;font-size:clamp(32px,4.2vw,60px);max-width:22ch;letter-spacing:-.045em}
.kb-here{font-weight:600;font-size:14px;color:%(board_ink)s;text-decoration:underline;text-underline-offset:.35em;text-decoration-thickness:2px;white-space:nowrap}
.kb-lead{font-size:1.15rem;line-height:1.45;color:%(board_ink)s;max-width:34ch}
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
/* A peer is one button as large as its row, with the county and the number on top of it. */
.st-key-kb_peers{border-top:1px solid %(ink)s;margin-top:8px}
.st-key-kb_peers [data-testid="stVerticalBlock"]{position:relative;border-bottom:1px solid %(rule)s}
.st-key-kb_peers [data-testid="stElementContainer"]:has(button){position:absolute;inset:0;width:100%%!important}
.st-key-kb_peers :is(.stButton,.stTooltipIcon,button){width:100%%;height:100%%}
.st-key-kb_peers [data-testid="stElementContainer"]:has(.kb-peer){pointer-events:none}
.kb-peer{display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:64px;font-size:16px;color:%(ink)s}
.kb-peer>span:first-child{align-self:flex-end;padding-bottom:8px;font-size:15px;color:%(muted)s}
.stHtml .kb-list{list-style:none;margin:24px 0 0;padding:0;border-top:1px solid %(ink)s}
.stHtml .kb-list li{list-style:none;padding:0;display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:52px;border-bottom:1px solid %(rule)s;color:%(ink_2)s;font-size:16px;margin:0}
.kb-range{position:relative;height:96px;margin-top:16px;font-size:14px;color:%(ink)s}
.kb-range u{position:absolute;left:0;right:0;top:66px;height:1px;background:%(rule)s}
.kb-range s{position:absolute;left:50%%;top:20px;height:54px;width:1px;background:%(ink)s}
.kb-range i{position:absolute;top:34px;height:24px;background:%(board)s;border:1px solid %(board_ink)s;box-sizing:border-box}
.kb-range b{position:absolute;top:38px;width:16px;height:16px;margin-left:-8px;border-radius:50%%;background:%(board_ink)s}
.kb-range span{position:absolute;white-space:nowrap}
.kb-county{margin-top:24px;display:grid;gap:2px;font-size:15px;color:%(ink)s}
.kb-county div{display:grid;grid-template-columns:minmax(96px,150px) 1fr 52px;align-items:center;gap:12px;min-height:26px}
.kb-county p{position:relative;height:16px;margin:0}
.kb-county p u{position:absolute;left:0;top:8px;height:1px;background:%(rule)s}
.kb-county p i{position:absolute;top:3px;width:10px;height:10px;margin-left:-5px;border-radius:50%%;background:%(ink)s}
.kb-county p s{position:absolute;top:-6px;bottom:-6px;width:1px;background:%(muted)s}
/* Yellow marks the chosen kommun and the main result, as the board does. */
.kb-county .on,.kb-why .main,.stHtml .kb-list li.main{margin-inline:-8px;padding-inline:8px;background:%(board)s;color:%(board_ink)s;font-weight:700}
.kb-why .main{padding-block:4px}
.kb-county .on{min-height:34px}
.kb-county .on p u{height:3px;top:7px;background:%(board_ink)s}
.kb-county .on p i{width:16px;height:16px;top:0;margin-left:-8px;background:%(board_ink)s}
.kb-county div>span:last-child{text-align:right}
.st-key-kb_peers button{justify-content:flex-start;align-items:flex-start;padding:8px 0 0;min-height:44px}
.st-key-kb_peers button>div{justify-content:flex-start}
.st-key-kb_peers button p{font-size:17px;font-weight:600;text-decoration:underline;text-underline-offset:.2em;text-decoration-color:%(muted)s}
.st-key-kb_age a{padding-inline:0}.st-key-kb_age a p{color:%(ink)s;font-weight:600;text-decoration:underline;text-underline-offset:.2em}
.stHtml .kb-list li{flex-wrap:wrap;column-gap:16px;row-gap:0;padding-block:8px}
.kb-list li>span:last-child{flex:none;margin-left:auto;text-align:right}
.kb-foot-h{font-size:clamp(24px,2.4vw,34px);font-weight:700;line-height:1.08;letter-spacing:-.04em;color:%(paper)s;max-width:22ch;margin:0}
.kb-foot-p{font-size:17px;line-height:1.55;color:%(paper)s;max-width:56ch;margin:0}
.stHtml .kb-legend{display:flex;flex-wrap:wrap;gap:8px 24px;list-style:none;margin:8px 0 0;padding:0;font-size:15px;color:%(ink_2)s}
.stHtml .kb-legend li{display:flex;align-items:center;gap:8px;margin:0;padding:0;font-size:15px}
.kb-legend i{width:14px;height:14px;border:1px solid %(muted)s;box-sizing:border-box}
@media(max-width:960px){.st-key-kb_board [data-testid="stHorizontalBlock"]:has(>[data-testid="stColumn"]){flex-direction:column;align-items:stretch;gap:16px}.st-key-kb_board [data-testid="stColumn"]{width:100%%;flex:1 1 auto;min-width:0}.st-key-kb_body>[data-testid="stLayoutWrapper"]>[data-testid="stHorizontalBlock"]{flex-direction:column;gap:56px}.st-key-kb_body>[data-testid="stLayoutWrapper"]>[data-testid="stHorizontalBlock"]>[data-testid="stColumn"]{width:100%%;flex:1 1 auto;min-width:0}}
@media(max-width:640px){.st-key-kb_top{row-gap:0;column-gap:20px}.st-key-kb_top>div:first-child{flex:1 0 100%%!important}.kb-strip span:nth-of-type(odd){display:none}.kb-peer>span:first-child{overflow-wrap:anywhere}.stApp{--g:16px}.st-key-kb_body{padding-block:40px;gap:40px}.kb-h1{margin-top:8px}.kb-lead{font-size:1.05rem}.stApp .st-key-kb_top>div:has([data-testid="stSelectbox"]){width:100%%!important}.st-key-kb_board [data-testid="stSelectbox"] input{font-size:16px;letter-spacing:-.045em}.kb-county div{grid-template-columns:104px 1fr 48px;gap:8px}}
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
            f'<div class="t main"><span>{escape(total_label)}</span><span class="kb-num">{escape(total)}</span></div>'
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


def facts_html(rows: list[tuple[str, str]], main: str = "") -> str:
    """A plain list of label and value. ``main`` is the label of the row to mark."""
    return '<ul class="kb-list">' + "".join(
        f'<li class="{"main" if main and k == main else ""}"><span>{escape(k)}</span><span class="kb-num">{escape(v)}</span></li>'
        for k, v in rows
    ) + "</ul>"
