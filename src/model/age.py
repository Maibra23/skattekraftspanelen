"""Age and skattekraft: what the figures support and what they do not.

A common claim is that an older population erodes the tax base. This module
tests it in three steps and writes the result for the dashboard to read.

1. Kommuner with many older people do have a lower index. That is the raw link.
2. With education and unemployment in the same model, the link can no longer be
   told from zero. The raw link is mostly about who lives where, not about age.
3. If people of each age kept today's income, the age structure of the
   projection would raise income per inhabitant slightly, because there are
   fewer children. Children have no income and older people do.

Nothing here feeds the headline model. The variables and results of
``estimate_cross`` are untouched.
"""

import json
import logging
from pathlib import Path

import pandas as pd
import statsmodels.api as sm

from src.fetch.fetch_age import INCOME_BANDS, TARGET_YEAR, fetch_age_structure, fetch_income_by_age
from src.provenance import analysis_year

logger = logging.getLogger(__name__)

_ROOT = Path(__file__).resolve().parents[2]
_PANEL_PATH = _ROOT / "data" / "processed" / "panel.parquet"
_POSITION_PATH = _ROOT / "artifacts" / "position.parquet"
OUTPUT_PATH = _ROOT / "artifacts" / "age.parquet"
SUMMARY_PATH = _ROOT / "artifacts" / "age_summary.json"

#: (name, first age, last age). They cover every age once.
GROUPS: tuple[tuple[str, int, int], ...] = (
    ("young", 0, 19), ("work", 20, 64), ("older", 65, 79), ("oldest", 80, 200),
)


def group_ages(population: pd.DataFrame) -> pd.DataFrame:
    """People per age group, one row per kommun and year."""
    frame = population.copy()
    frame["group"] = ""
    for name, low, high in GROUPS:
        frame.loc[frame["age"].between(low, high), "group"] = name
    wide = frame.pivot_table(index=["kommun_kod", "year"], columns="group", values="population", aggfunc="sum")
    return wide[[name for name, _, _ in GROUPS]].fillna(0.0)


def build_age_table(population: pd.DataFrame) -> pd.DataFrame:
    """Shares now and in the projection, and the change of each group in percent."""
    wide = group_ages(population)
    now, then = sorted(wide.index.get_level_values("year").unique())
    first, last = wide.xs(now, level="year"), wide.xs(then, level="year")
    out = pd.DataFrame(index=first.index)
    for label, part in (("now", first), ("then", last)):
        total = part.sum(axis=1)
        out[f"share_65_{label}"] = (part["older"] + part["oldest"]) / total * 100
        out[f"share_80_{label}"] = part["oldest"] / total * 100
    for name, _, _ in GROUPS:
        out[f"change_{name}"] = (last[name] / first[name] - 1) * 100
    out["base_year"], out["target_year"] = int(now), int(then)
    return out.reset_index()


def _slope(frame: pd.DataFrame, controls: list[str]) -> dict:
    """Index points per standard deviation of the share aged 65 and over."""
    x = frame[["share_65_now", *controls]]
    x = (x - x.mean()) / x.std()
    fit = sm.OLS(frame["relative_position"], sm.add_constant(x)).fit(cov_type="HC3")
    low, high = fit.conf_int().loc["share_65_now"]
    return {"effect": float(fit.params["share_65_now"]), "low": float(low), "high": float(high)}


def income_per_inhabitant(population: pd.DataFrame, income: pd.DataFrame) -> dict[int, float]:
    """Income per inhabitant per year if every age keeps the given income."""
    by_band = income.set_index("band")["income_tkr"]

    def of(age: int) -> float:
        for band in INCOME_BANDS:
            low, high = (85, 200) if band == "85+" else map(int, band.split("-"))
            if low <= age <= high:
                return float(by_band[band])
        return 0.0

    ages = population.groupby(["year", "age"], as_index=False)["population"].sum()
    ages["sum"] = ages["age"].map(of) * ages["population"]
    totals = ages.groupby("year")[["sum", "population"]].sum()
    return {int(y): float(v) for y, v in (totals["sum"] / totals["population"]).items()}


def build_summary(table: pd.DataFrame, population: pd.DataFrame, income: pd.DataFrame, panel: pd.DataFrame, position: pd.DataFrame, year: int) -> dict:
    """The national figures and the two slopes that the texts quote."""
    frame = (
        table.merge(position.loc[position["year"] == year, ["kommun_kod", "relative_position"]], on="kommun_kod")
        .merge(panel.loc[panel["year"] == year, ["kommun_kod", "edu_share", "unemployment_rate", "population_growth_pct"]], on="kommun_kod")
        .dropna()
    )
    fifth = pd.qcut(frame["share_65_now"], 5, labels=False)
    means = frame.groupby(fifth)["relative_position"].mean()
    national = group_ages(population).groupby("year").sum()
    now, then = sorted(national.index)
    ratio = (national.sum(axis=1) - national["work"]) / national["work"]
    per_head = income_per_inhabitant(population, income)
    shown = income.set_index("band")["income_tkr"]
    return {
        "base_year": int(now), "target_year": int(then), "model_year": int(year), "n_kommuner": int(len(frame)),
        "index_fewest_older": float(means.iloc[0]), "index_most_older": float(means.iloc[-1]),
        "raw": _slope(frame, []),
        "adjusted": _slope(frame, ["edu_share", "unemployment_rate", "population_growth_pct"]),
        "change_pct": {n: float((national.loc[then, n] / national.loc[now, n] - 1) * 100) for n in national.columns},
        "dependency_now": float(ratio[now]), "dependency_then": float(ratio[then]),
        "kommuner_fewer_working": int((table["change_work"] < 0).sum()),
        "income_20_64": float(shown["20-64"]), "income_65": float(shown["65+"]),
        "age_effect_pct": (per_head[then] / per_head[now] - 1) * 100,
    }


def run_age(force_refresh: bool = False) -> pd.DataFrame:
    """Fetch, calculate and write both artifacts."""
    population = fetch_age_structure(force_refresh)
    year = analysis_year()
    income = fetch_income_by_age(year, force_refresh)
    table = build_age_table(population)
    summary = build_summary(
        table, population, income, pd.read_parquet(_PANEL_PATH), pd.read_parquet(_POSITION_PATH), year
    )
    table.to_parquet(OUTPUT_PATH, index=False)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    logger.info("Wrote %s and %s", OUTPUT_PATH.name, SUMMARY_PATH.name)
    return table


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_age()
