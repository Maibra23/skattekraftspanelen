"""Kommunbladet, the first page: search a kommun and read the answer.

The page answers in the order people ask. Where is my kommun, which way is it
moving, why, who is like us, what comes next, how do we stand in the county.
Everything is read from the committed artifacts. All wording lives in
src/ui/labels.py and all markup in src/ui/answer.py.
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Skattekraftspanelen",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={"Get Help": None, "Report a bug": None},
)

from src.provenance import analysis_year, data_date, panel_max_year  # noqa: E402
from src.ui import answer  # noqa: E402
from src.ui.chart_theme import get_chart_layout  # noqa: E402
from src.ui.css import CHART_PALETTE, inject_css  # noqa: E402
from src.ui.labels import (  # noqa: E402
    GLOSSARY,
    POSITION_BANDS,
    SWEDISH_LABELS,
    classify_position,
    format_change,
    format_index,
    format_index_fine,
    format_index_points,
    format_interval,
    format_pct,
    format_sek,
    number_word,
)
from src.ui.topbar import render_top  # noqa: E402

inject_css()
answer.inject_answer_css()

_ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
_PANEL_PATH = Path(__file__).resolve().parent / "data" / "processed" / "panel.parquet"
_YEAR = panel_max_year()
_MODEL_YEAR = analysis_year()
_WINDOW = 5
_SINCE = _YEAR - _WINDOW
_DEFAULT_KOD = "2380"  # Östersund, close to the middle of the line
_T = answer.TOKENS
L = SWEDISH_LABELS


@st.cache_data
def _load() -> dict[str, pd.DataFrame]:
    """The committed results this page reads, in one place."""
    panel = pd.read_parquet(_PANEL_PATH)
    coefs = pd.read_parquet(_ARTIFACTS_DIR / "coefficients_cross.parquet")
    forecast_path = _ARTIFACTS_DIR / "forecast.parquet"
    age_path = _ARTIFACTS_DIR / "age.parquet"
    return {
        "position": pd.read_parquet(_ARTIFACTS_DIR / "position.parquet"),
        "decomposition": pd.read_parquet(_ARTIFACTS_DIR / "decomposition_cross.parquet"),
        "coefficients": coefs[coefs["spec"] == f"year_{_MODEL_YEAR}"],
        "panel": panel,
        # Absent when the forecast failed its backtest, which is supported.
        "forecast": pd.read_parquet(forecast_path) if forecast_path.exists() else pd.DataFrame(),
        "age": pd.read_parquet(age_path) if age_path.exists() else pd.DataFrame(),
    }


data = _load()
panel = data["panel"]
names = panel[["kommun_kod", "kommun_name", "lan_name"]].drop_duplicates()
latest = (
    data["position"][data["position"]["year"] == _YEAR]
    .merge(names, on="kommun_kod", how="left")
    .sort_values("relative_position", ascending=False)
    .reset_index(drop=True)
)
latest["rank"] = latest.index + 1


def _short_lan(name: str) -> str:
    short = str(name).replace(" län", "")
    return short[:-1] if short.endswith("s") else short


def _option(row: pd.Series) -> str:
    return (
        f"{row['kommun_name']} ({_short_lan(row['lan_name'])}) "
        f"index {format_index(row['relative_position'])}"
    )


latest["option"] = latest.apply(_option, axis=1)


def _terms(*terms: str) -> None:
    """The words a section relies on, one click away."""
    with st.popover(L["answer_terms"], type="tertiary"):
        for term in terms:
            st.markdown(f"**{GLOSSARY[term].title}** {GLOSSARY[term].text}")


def _heading(title: str, text: str = "") -> None:
    st.html(
        f'<h2 class="kb-h2">{title}</h2>' + (f'<p class="kb-p">{text}</p>' if text else "")
    )


# --- Which kommun -----------------------------------------------------------

if "kommun" not in st.session_state:
    wanted = st.query_params.get("kommun", _DEFAULT_KOD)
    match = latest.loc[latest["kommun_kod"] == wanted, "option"]
    if match.empty:
        match = latest.loc[latest["kommun_kod"] == _DEFAULT_KOD, "option"]
    st.session_state["kommun"] = match.iloc[0]

with st.container(key="kb_board"):
    with render_top("answer"):
        with st.popover(L["answer_filter"], type="tertiary"):
            bands = st.pills(
                L["label_position_filter"],
                options=[b.label for b in reversed(POSITION_BANDS)],
                default=[b.label for b in POSITION_BANDS],
                selection_mode="multi",
                key="kb_bands",
            )
        keep = {b.key for b in POSITION_BANDS if b.label in bands} or {b.key for b in POSITION_BANDS}
        in_band = latest["relative_position"].map(lambda v: classify_position(v).key in keep)
        # The chosen kommun stays in the list even when the filter would drop it.
        listed = latest[in_band | (latest["option"] == st.session_state["kommun"])]
        # Lowest first: the kommuner furthest below are the ones people look for.
        st.selectbox(
            L["answer_search"],
            options=listed.sort_values("relative_position")["option"].tolist(),
            key="kommun",
            label_visibility="collapsed",
        )

    row = latest[latest["option"] == st.session_state["kommun"]].iloc[0]
    kod, name = row["kommun_kod"], row["kommun_name"]
    if st.query_params.get("kommun") != kod:
        st.query_params["kommun"] = kod
    index = float(row["relative_position"])
    own = panel[panel["kommun_kod"] == kod].sort_values("year")
    kronor = float(own.loc[own["year"] == _YEAR, "tax_base_per_capita"].iloc[0])

    gap = index - 100
    lead_key = "answer_lead_same" if abs(gap) < 0.5 else ("answer_lead_over" if gap > 0 else "answer_lead_under")
    left, right = st.columns([8, 4], vertical_alignment="bottom", gap="large")
    left.html(
        '<h1 class="kb-h1">'
        + L["answer_headline"].format(kommun=name, rank=int(row["rank"]), total=len(latest))
        + "</h1>"
    )
    right.html(
        '<p class="kb-lead">'
        + L[lead_key].format(kr=format_sek(kronor).removesuffix(" kr"), pct=f"{abs(gap):.0f} procent")
        + "</p>"
    )
    values = latest["relative_position"].tolist()
    st.html(
        answer.strip_html(
            values, index, f"{name} {format_index_fine(index)}",
            L["answer_strip_aria"].format(
                kommun=name, value=format_index_fine(index),
                low=format_index_fine(min(values)), high=format_index_fine(max(values)),
            ),
        )
    )

_AXIS_FONT = {"family": "Epilogue, sans-serif", "size": 14, "color": _T["muted"]}


def _layout(**extra) -> dict:
    layout = get_chart_layout(height=320, showlegend=False)
    layout["paper_bgcolor"] = layout["plot_bgcolor"] = "rgba(0,0,0,0)"
    layout["font"] = _AXIS_FONT
    layout["margin"] = {"l": 8, "r": 56, "t": 16, "b": 32}
    for axis in ("xaxis", "yaxis"):
        layout[axis] = {**layout.get(axis, {}), "title": None, "tickfont": _AXIS_FONT}
    layout["xaxis"]["showgrid"] = False
    layout["yaxis"]["gridcolor"] = _T["rule"]
    layout["separators"] = ", "
    layout.update(extra)
    return layout


with st.container(key="kb_body"):
    first, second = st.columns([7, 5], gap="large")

    # --- Which way is it moving --------------------------------------------
    with first:
        d5, d10 = row["drift_5y"], row["drift_10y"]
        moved = "same" if pd.isna(d5) or abs(d5) < 1 else ("up" if d5 > 0 else "down")
        _heading(
            L[f"answer_trend_{moved}"].format(since=_SINCE),
            L["answer_trend_text"].format(d5=format_index_points(d5), d10=format_index_points(d10)),
        )
        tab_index, tab_kronor = st.tabs([L["answer_tab_index"], L["answer_tab_kronor"]])
        with tab_index:
            history = data["position"][data["position"]["kommun_kod"] == kod].sort_values("year")
            fig = go.Figure(
                go.Scatter(
                    x=history["year"], y=history["relative_position"], mode="lines",
                    line={"color": _T["teal"], "width": 4}, name=name,
                    hovertemplate="%{x}<br>" + L["axis_index"] + " %{y:.1f}<extra></extra>",
                )
            )
            years, places = history["year"].tolist(), history["relative_position"].tolist()
            fig.add_trace(
                go.Scatter(
                    x=[years[-1]], y=[index], mode="markers", hoverinfo="skip", cliponaxis=False,
                    marker={"size": 14, "color": _T["teal"]},
                )
            )
            fig.add_hline(y=100, line_width=1, line_color=_T["muted"])
            # Room above the line for the first value, and the two names at the
            # right end kept apart when the kommun ends close to 100.
            low, high = min(*places, 100), max(*places, 100)
            pad = max(1.0, (high - low) * 0.15)
            low, high = low - pad, high + pad
            close = abs(index - 100) < 0.09 * (high - low)
            mean_shift = 0 if not close else (-24 if index >= 100 else 24)
            for x, y, label, colour, shift, ground in (
                (years[0], max(places[:2]), f"<b>{format_index_fine(places[0])}</b>", _T["ink"], (0, 18), None),
                (years[-1], index, f"<b>{format_index_fine(index)}</b>", _T["board_ink"], (12, 0), _T["board"]),
                (years[-1], 100, L["answer_trend_mean"], _T["muted"], (12, mean_shift), None),
            ):
                fig.add_annotation(
                    x=x, y=y, text=label, showarrow=False, xanchor="left", xshift=shift[0], yshift=shift[1],
                    font={**_AXIS_FONT, "color": colour}, bgcolor=ground, borderpad=3 if ground else 0,
                )
            fig.update_layout(**_layout(margin={"l": 16, "r": 80, "t": 8, "b": 32}))
            fig.update_xaxes(range=[years[0], years[-1]], tickangle=0, tickvals=[*range(years[0], years[-1] - 2, 5), years[-1]])
            fig.update_yaxes(range=[low, high], visible=False)
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, key="kb_index")
            with st.expander(L["explain_position_history_expander"]):
                st.markdown(L["explain_position_history_text"])
        with tab_kronor:
            compare = st.multiselect(
                L["compare_label"], options=[n for n in sorted(latest["kommun_name"]) if n != name],
                max_selections=4, placeholder=L["compare_placeholder"], key="kb_compare",
            )
            fig = go.Figure()
            mean = panel.groupby("year")["tax_base_per_capita"].mean()
            lines = [(name, own["year"], own["tax_base_per_capita"], _T["teal"], 4, "solid")]
            for i, other in enumerate(compare):
                part = panel[panel["kommun_name"] == other].sort_values("year")
                lines.append((other, part["year"], part["tax_base_per_capita"], CHART_PALETTE[(i + 2) % len(CHART_PALETTE)], 2, "solid"))
            lines.append((L["chart_national_avg"], mean.index, mean.values, _T["muted"], 1.5, "dash"))
            for label, x, y, colour, width, dash in lines:
                fig.add_trace(
                    go.Scatter(
                        x=x, y=y, name=label, mode="lines", line={"color": colour, "width": width, "dash": dash},
                        hovertemplate=f"<b>{label}</b><br>%{{x}}<br>%{{y:,.0f}} {L['unit_sek']}<extra></extra>",
                    )
                )
            fig.update_layout(
                **_layout(showlegend=True, legend={"orientation": "h", "y": -0.15, "font": _AXIS_FONT})
            )
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, key="kb_kronor")
            with st.expander(L["explain_trend_expander"]):
                st.markdown(
                    L["explain_trend_text"].format(first_year=int(panel["year"].min()), last_year=int(panel["year"].max()))
                )
        _terms("skattekraft", "index", "forflyttning", "tva_genomsnitt")

    # --- Why -----------------------------------------------------------------
    drivers = {
        "unemployment_rate": L["var_unemployment"],
        "dependency_ratio": L["var_dependency"],
        "population_growth_pct": L["var_population"],
        "edu_share": L["var_education"],
    }
    decomposition = data["decomposition"]
    parts = decomposition[decomposition["kommun_kod"] == kod].iloc[0]
    # Which variables may be drawn is the model layer's judgement: contrib_ are
    # identified, control_ are not and are only ever shown as numbers.
    contrib = [c for c in decomposition.columns if c.startswith("contrib_")]
    controls = [c for c in decomposition.columns if c.startswith("control_")]
    with second:
        bars = [
            (drivers[c.removeprefix("contrib_")], float(parts[c]), format_index_points(float(parts[c])), True)
            for c in contrib
        ]
        strongest = max(contrib, key=lambda c: abs(float(parts[c])))
        rest = float(parts["residual"])
        partial = abs(rest) > 0.8 * abs(float(parts[strongest]))
        _heading(
            L["answer_why_partial"] if partial else L["answer_why_top"].format(driver=L["driver_" + strongest.removeprefix("contrib_")]),
            L["answer_why_text"].format(year=_MODEL_YEAR),
        )
        st.html(
            answer.why_html(
                [*bars, (L["var_residual"], rest, format_index_points(rest), False)],
                L["answer_why_sum"], format_index_points(float(parts["total_gap"])),
            )
        )
        with st.expander(L["decomp_guide_expander"]):
            st.markdown(L["decomp_guide"])
            st.markdown(L["decomp_residual_note"])
        with st.expander(L["decomp_controls_title"]):
            st.markdown(L["decomp_controls_explanation"].format(year=_MODEL_YEAR))
            coefs = data["coefficients"].set_index("variable")
            st.dataframe(
                pd.DataFrame(
                    {
                        L["vars_table_variable"]: [drivers[c.removeprefix("control_")] for c in controls],
                        L["decomp_contribution_col"]: [format_index_points(float(parts[c])) for c in controls],
                        L["vars_table_ci"]: [
                            format_interval(
                                coefs.loc[c.removeprefix("control_"), "lower_ci_sd"],
                                coefs.loc[c.removeprefix("control_"), "upper_ci_sd"],
                            )
                            for c in controls
                        ],
                        L["vars_table_identified"]: [L["identified_no"]] * len(controls),
                    }
                ),
                width="stretch", hide_index=True,
            )
        _terms("standardavvikelse", "residual", "kontrollvariabel", "konfidensintervall", "forsorjningskvot", "befolkningstillvaxt")

    # --- Who is like us --------------------------------------------------------
    third, fourth = st.columns([5, 7], gap="large")
    peers = latest[latest["kommun_kod"] != kod].copy()
    peers["_gap"] = (peers["relative_position"] - index).abs()
    peers = peers.nsmallest(5, "_gap")

    def _choose(option: str) -> None:
        st.session_state["kommun"] = option

    with third:
        _heading(L["answer_peers"])
        with st.container(key="kb_peers", gap=None):
            for _, peer in peers.iterrows():
                with st.container(gap=None):
                    st.button(
                        peer["kommun_name"], key=f"kb_peer_{peer['kommun_kod']}", type="tertiary",
                        on_click=_choose, args=(peer["option"],),
                    )
                    st.html(
                        '<div class="kb-peer"><span>'
                        + L["answer_peer_row"].format(
                            lan=peer["lan_name"], drift=format_index_points(peer["drift_5y"]), since=_SINCE
                        )
                        + f'</span><span class="kb-num">{format_index_fine(peer["relative_position"])}</span></div>'
                    )
        with st.expander(L["answer_peers_table"]):
            structural = panel[panel["year"] == _MODEL_YEAR][["kommun_kod", "unemployment_rate", "edu_share"]]
            table = peers.merge(structural, on="kommun_kod", how="left")
            with_year = L["col_with_year"].format
            st.dataframe(
                pd.DataFrame(
                    {
                        L["th_kommun"]: table["kommun_name"],
                        L["th_lan"]: table["lan_name"],
                        with_year(label=L["position_index_short"], year=_YEAR): table["relative_position"].map(format_index),
                        L["drift_5y"]: table["drift_5y"].map(format_index_points),
                        with_year(label=L["th_unemployment"], year=_MODEL_YEAR): table["unemployment_rate"].map(format_pct),
                        with_year(label=L["th_education"], year=_MODEL_YEAR): table["edu_share"].map(format_pct),
                    }
                ),
                width="stretch", hide_index=True,
            )
            st.markdown(L["peers_guide"].format(position_year=_YEAR, analysis_year=_MODEL_YEAR))

    # --- What comes next -------------------------------------------------------
    with fourth:
        forecast = data["forecast"]
        if not forecast.empty:
            f = forecast[forecast["kommun_kod"] == kod].iloc[0]
            low, high, value = float(f["lower"]), float(f["upper"]), float(f["drift_forecast"])
            target = int(f["target_year"])
            way = "unsure" if low <= 0 <= high else ("up" if value > 0 else "down")
            text = L["answer_forecast_both_ways" if way == "unsure" else "answer_forecast_text"].format(
                value=format_index_points(value), origin=int(f["origin_year"]),
                coverage=round(float(f["interval_coverage"]) * 100), interval=format_interval(low, high),
            )
            _heading(L[f"answer_forecast_{way}"].format(target=target), text)
            st.html(
                answer.range_html(
                    value, low, high, format_index_points(low), format_index_points(high),
                    (L["answer_forecast_falls"], L["answer_forecast_flat"], L["answer_forecast_rises"]), text,
                )
            )
            with st.expander(L["forecast_guide_expander"]):
                st.markdown(L["forecast_guide"])
            _terms("prognos", "traffsakerhet", "rangkorrelation")

    # --- The county, and the plain numbers -------------------------------------
    fifth, sixth = st.columns([7, 5], gap="large")
    county = latest[latest["lan_name"] == row["lan_name"]]
    place = int((county["relative_position"] > index).sum()) + 1
    with fifth:
        above = int((county["relative_position"] >= 100).sum())
        if len(county) == 1:
            title, text = "answer_county_only", "answer_county_only_text"
        else:
            title = "answer_county_top" if place == 1 else "answer_county_last" if place == len(county) else "answer_county"
            text = "answer_county_none" if above == 0 else "answer_county_all" if above == len(county) else "answer_county_text"
        _heading(
            L[title].format(rank=place, total=len(county), lan=row["lan_name"]),
            L[text].format(above=number_word(above).capitalize()),
        )
        st.html(
            answer.county_html(
                [
                    (r["kommun_name"], float(r["relative_position"]), format_index_fine(r["relative_position"]), r["kommun_kod"] == kod)
                    for _, r in county.iterrows()
                ]
            )
        )
    with sixth:
        _heading(L["answer_facts"])
        model_row = own[own["year"] == _MODEL_YEAR].iloc[0]
        people = own.dropna(subset=["population"]).iloc[-1]
        st.html(
            answer.facts_html(
                [
                    (L["fact_kronor"].format(year=_YEAR), format_sek(kronor)),
                    (L["fact_population"].format(year=int(people["year"])), f"{int(people['population']):,}".replace(",", "\u202f")),
                    (L["fact_education"].format(year=_MODEL_YEAR), format_pct(model_row["edu_share"])),
                    (L["fact_unemployment"].format(year=_MODEL_YEAR), format_pct(model_row["unemployment_rate"])),
                    (L["fact_dependency"].format(year=_MODEL_YEAR), f"{model_row['dependency_ratio']:.2f}".replace(".", ",")),
                    (L["fact_index"].format(year=_YEAR), format_index_fine(index)),
                    (L["fact_index_scb"].format(year=_YEAR), f"{row['tax_base_index_riket']:.0f}"),
                ],
                main=L["fact_index"].format(year=_YEAR),
            )
        )
        _terms("arbetsloshet", "utbildning", "forsorjningskvot", "tva_genomsnitt")

    # --- Age, and what it does not say ---------------------------------------
    if not data["age"].empty:
        age = data["age"].set_index("kommun_kod").loc[kod]
        target = int(age["target_year"])
        seventh, eighth = st.columns([7, 5], gap="large")
        with seventh:
            work = round(age["change_work"])
            ending = "other" if age["change_oldest"] < 1 else ("fewer" if work < 0 else "more" if work > 0 else "same")
            _heading(
                L[f"age_title_{ending}"].format(target=target),
                L["age_text"].format(base=int(age["base_year"]), target=target),
            )
            st.html(
                answer.why_html(
                    [
                        (L[f"age_{group}"], float(age[f"change_{group}"]), format_change(age[f"change_{group}"]), True)
                        for group in ("young", "work", "older", "oldest")
                    ]
                )
            )
        with eighth:
            _heading(
                L["age_meaning_title"],
                L["age_meaning_share"].format(
                    now=f"{age['share_65_now']:.0f}", then=f"{age['share_65_then']:.0f}", target=target
                ),
            )
            st.html(f'<p class="kb-p">{L["age_meaning_text"]}</p>')
            with st.container(key="kb_age"):
                st.page_link("pages/03_Metod.py", label=L["age_more_link"])
            _terms("framskrivning", "forsorjningskvot")

with st.container(key="kb_foot"):
    left, right = st.columns([7, 5], gap="large")
    left.html(f'<h2 class="kb-foot-h">{L["answer_footer_title"]}</h2>')
    right.html(
        '<p class="kb-foot-p">'
        + L["answer_footer_text"].format(
            below=int((latest["relative_position"] < 100).sum()), total=len(latest),
            position_year=_YEAR, analysis_year=_MODEL_YEAR,
        )
        + f'<br><br>{L["footer_source_label"]} {L["footer_source"]}. {L["footer_updated"]} {data_date()}.</p>'
    )
