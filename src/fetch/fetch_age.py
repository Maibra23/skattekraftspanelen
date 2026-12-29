"""Fetch age structure, the population projection and income by age from SCB.

Three questions need three tables:

* how many are young, of working age and old in each kommun, today and in the
  projection (``BefProgRegFakN``, whose first year is the observed population),
* what people of each age earn (``SamForvInk1``, whole country).

One request per year keeps each query under SCB's cell limit. Responses are
cached in ``data/raw`` in the same way as the other fetchers.
"""

import logging
from pathlib import Path

import pandas as pd

from src.fetch.pxweb_client import (
    extract_tid_years,
    fetch_metadata,
    get_dimension_codes,
    is_cache_fresh,
    load_df_cache,
    query_pxweb,
    save_df_cache,
)

logger = logging.getLogger(__name__)

_BASE = "https://api.scb.se/OV0104/v1/doris/sv/ssd/START"
PROJECTION_URL = f"{_BASE}/BE/BE0401/BE0401A/BefProgRegFakN"
INCOME_URL = f"{_BASE}/HE/HE0110/HE0110A/SamForvInk1"

_CACHE_DIR: Path = Path(__file__).parents[2] / "data" / "raw"
_EXPECTED_KOMMUNER = 290

#: The year the projection is read at. Far enough for the large cohorts born in
#: the 1940s to 1960s to have passed 80, near enough that everyone who will be
#: of working age is already born.
TARGET_YEAR = 2040

#: SCB's own bands for income. Children below 16 have no row and no income.
INCOME_BANDS: tuple[str, ...] = (
    "16-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54",
    "55-59", "60-64", "65-69", "70-74", "75-79", "80-84", "85+",
)
#: Wider bands that are shown to the reader.
SHOWN_BANDS: tuple[str, ...] = ("20-64", "65+")


def _select(code: str, values: list[str]) -> dict:
    return {"code": code, "selection": {"filter": "item", "values": values}}


def fetch_age_structure(force_refresh: bool = False) -> pd.DataFrame:
    """Population by kommun, year and single year of age, both sexes together.

    Returns:
        Columns kommun_kod, year, age, population. Holds the projection's first
        year, which is observed, and ``TARGET_YEAR``.
    """
    cache = _CACHE_DIR / "age_structure.json"
    if not force_refresh and is_cache_fresh(cache):
        return load_df_cache(cache, {"kommun_kod": "str_zfill4", "year": "int", "age": "int", "population": "float"})

    meta = fetch_metadata(PROJECTION_URL)
    kommuner = [c for c in get_dimension_codes(meta, "Region") if len(c) == 4 and c.isdigit()]
    if len(kommuner) != _EXPECTED_KOMMUNER:
        raise ValueError(f"expected {_EXPECTED_KOMMUNER} kommuner in the projection, got {len(kommuner)}")
    years = extract_tid_years(meta)
    if TARGET_YEAR not in years:
        raise ValueError(f"the projection covers {years[0]} to {years[-1]}, not {TARGET_YEAR}")

    frames = []
    for year in (min(years), TARGET_YEAR):
        raw = query_pxweb(
            PROJECTION_URL,
            {
                "query": [
                    _select("Region", kommuner),
                    _select("InrikesUtrikes", ["83"]),  # born in Sweden and abroad together
                    _select("Kon", ["1", "2"]),
                    _select("Alder", get_dimension_codes(meta, "Alder")),
                    _select("Tid", [str(year)]),
                ],
                "response": {"format": "json"},
            },
        )
        frames.append(raw)
    raw = pd.concat(frames, ignore_index=True)
    out = pd.DataFrame(
        {
            "kommun_kod": raw["Region"].astype(str).str.zfill(4),
            "year": raw["Tid"].astype(int),
            "age": raw["Alder"].astype(str).str.rstrip("+").astype(int),
            "population": pd.to_numeric(raw.iloc[:, -1]),
        }
    )
    out = out.groupby(["kommun_kod", "year", "age"], as_index=False)["population"].sum()
    save_df_cache(out, cache)
    return out


def fetch_income_by_age(year: int, force_refresh: bool = False) -> pd.DataFrame:
    """Mean earned income by age for the whole country, in thousand kronor.

    Earned income here is before deductions, so it is not the tax base itself.

    Returns:
        Columns band, income_tkr.
    """
    cache = _CACHE_DIR / f"income_by_age_{year}.json"
    if not force_refresh and is_cache_fresh(cache):
        return load_df_cache(cache, {"income_tkr": "float"})
    raw = query_pxweb(
        INCOME_URL,
        {
            "query": [
                _select("Region", ["00"]),
                _select("Kon", ["1+2"]),
                _select("Alder", [*INCOME_BANDS, *SHOWN_BANDS]),
                _select("Inkomstklass", ["TOT"]),
                _select("ContentsCode", ["HE0110J7"]),
                _select("Tid", [str(year)]),
            ],
            "response": {"format": "json"},
        },
    )
    out = pd.DataFrame({"band": raw["Alder"].astype(str), "income_tkr": pd.to_numeric(raw.iloc[:, -1])})
    missing = set((*INCOME_BANDS, *SHOWN_BANDS)) - set(out["band"])
    if missing:
        raise ValueError(f"SCB returned no income for {sorted(missing)}")
    save_df_cache(out, cache)
    return out
