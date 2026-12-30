# PRD.md - Product Requirements Document

**Project:** Skattekraftspanelen
**Status:** Current. Describes the product as built.
**Last rewritten:** 2026-12-30

> **This document was rewritten, not amended.** The original PRD specified a
> *Kommunal Skattekraft Stress Monitor*: a dashboard ranking kommuner by a
> predicted 2025 growth figure, expressed as a vulnerability score and quintile
> risk classes. That forecast was scored against the realised outcome and
> failed (Pearson r = +0.016, losing to a constant-mean benchmark by 55 %),
> and the model layer was rebuilt over 2026-09. Keeping the old spec on file
> would have meant keeping a specification for a product that was deliberately
> abandoned, which is a trap for the next reader rather than a record. The
> evidence, the diagnosis and the four replacements are in METHODOLOGY 13.4.

---

## Purpose of This Document

The master reference for what the product *is*. If a design decision is not
here, in METHODOLOGY, or in the code, it is not part of the project.

Two things this document deliberately does **not** contain:

* **The Swedish label dictionary.** It lives in `src/ui/labels.py`, which is
  the single source of truth. The original PRD duplicated all of it here, and
  the copy drifted.
* **The econometric method.** That is METHODOLOGY's job. This document says
  what the product shows; METHODOLOGY says why the numbers are what they are.

---

## 1. Project Identity

| | |
|---|---|
| **Name** | Skattekraftspanelen |
| **Repository** | `skattekraftspanelen` |
| **Language** | All user-facing text in Swedish. Code, comments and docs in English. |

**What it does.** Shows where each of Sweden's 290 kommuner stands in
skattekraft against the average kommun, which way it has moved over 5 and 10
years, and what structural factors explain the difference.

**What it is not.** It is not a risk ranking, a distress monitor, or a
one-year forecast. It is descriptive first: the model explains differences
between kommuner, it does not predict them. The one forward-looking number it
carries, a five-year drift forecast, is published only alongside its own
backtest score, and the pipeline writes nothing if that score falls below its
gate.

---

## 2. Tech Stack

Python 3.11 (`requires-python = ">=3.11,<3.12"`).

**Two dependency lists, deliberately different.** `requirements.txt` is what
Streamlit Community Cloud installs and lists only what the dashboard imports at
runtime. `pyproject.toml` carries the full set including the econometrics stack,
which `pipeline.py` needs and the deployed app never reaches. Re-syncing them
would put ~175 MB of linearmodels, statsmodels and scipy into every cold start
for code that does not run there. `tests/test_requirements.py` enforces the
direction of the split.

| Layer | Library |
|---|---|
| Data | `requests`, `pandas`, `pyarrow` |
| Econometrics | `linearmodels` (PanelOLS), `statsmodels` (OLS, HC3) |
| Dashboard | `streamlit==1.68.0` |
| Charts | `plotly` |
| Map | `folium`, `branca`, `streamlit-folium` |
| Tests | `pytest` |

Theme, fonts and static file serving are set in `.streamlit/config.toml`.
`showSidebarNavigation = false` because the pages are linked from the row at the
top of every page. Streamlit is pinned to an exact version because the CSS leans
on its markup.

---

## 3. Folder Structure

In outline:

```
app.py              Din kommun, the first page
pages/              Riksöversikt, Så räknas det, and a forwarder for old links
pipeline.py         fetch → clean → estimate → decompose → forecast → age
src/provenance.py   which year has which variables; never hardcode a year
src/fetch/          SCB PxWeb clients, one per source
src/clean/          harmonisation, derived variables, panel build
src/model/          position, estimate, estimate_cross, decompose_cross,
                    diagnostics, forecast, backtest, age
src/ui/             css, components, answer, topbar, filters,
                    chart_theme, choropleth, labels
static/fonts/       Epilogue and IBM Plex Mono
artifacts/          precomputed parquet the dashboard reads directly
data/               raw cache, processed panel, geojson, lookups
docs/               METHODOLOGY, KRI_Dataset_Identification, this file
tests/              pytest
```

---

## 4. Core Data Variables

Outcome and four structural variables, all per kommun-year.

| Variable | Meaning | Source |
|---|---|---|
| `tax_base_per_capita` | Skattekraft, SEK per inhabitant | SCB OE0101 |
| `tax_base_index_riket` | SCB's own published index, riket = 100, population-weighted | SCB OE0101 |
| `relative_position` | Our index: kommun ÷ unweighted mean of the 290 × 100 | derived |
| `unemployment_rate` | Öppen arbetslöshet, % | SCB AA0003 |
| `dependency_ratio` | (under 20 + over 64) ÷ 20-64 | derived from SCB BE0101 |
| `population_growth_pct` | % change in population on the year before | derived from SCB BE0101 |
| `edu_share` | Share aged 25-64 with 3+ years post-secondary, % | SCB UF0506 |

**The two index measures must never be mixed.** They differ in denominator,
not in quality: ours weights every kommun equally, SCB's weights every
inhabitant equally, so ours reads ~8 index points higher for all 290. Rank
correlation between them is 0.999. See METHODOLOGY 7.13.

**The panel is ragged.** Sources end in different years — skattekraft 2027,
population and education 2025, unemployment 2024. Anything needing all four
must read `artifacts/data_provenance.json` through `src/provenance.py`, never
`max(panel.year)`. See METHODOLOGY 13.2.

---

## 5. Empirical Model

Two models answering two different questions, plus one forecast. Full
specification in METHODOLOGY 2 and 3; this is the product-level summary.

**Cross-section, the headline.** Why does a kommun sit where it sits? OLS of
relative position on the four structural variables for the latest complete-case
year, no entity effects. R² ≈ 0.69. Of the four variables, only `edu_share` and
`unemployment_rate` are separately identified; the other two are reported as
controls and **never drawn as bars**, because their confidence intervals span
zero. The identification judgement is a boolean column in the artifact, not a
rule anyone has to remember.

**Panel, two-way fixed effects, secondary.** What moves growth within a kommun
over time? Presented under its own heading with an explicit statement that it
**cannot rank kommuner**: 98 % of the variation in relative position is between
kommuner, which is exactly what entity effects remove.

**Forecast.** Five-year drift in relative position, never one-year growth.
Gated in code by a rolling-origin backtest written before the forecaster;
intervals come from the backtest's own errors, not from nominal standard
errors. Published together with its Spearman, its RMSE and two benchmarks.

**Age.** A separate, descriptive section outside the models above. See section 7
and METHODOLOGY 14.

---

## 6. Design System

The page is an answer, not a dashboard of cards. The rules:

* **One yellow board** at the top of every page holds the answer. The dark foot
  of the first page is the only other large field of colour.
* **Yellow means the answer.** Below the board it marks only the chosen kommun
  and the main result: one figure per row, one row per list, and the variables
  with a certain effect. It is always a ground behind dark, bold text.
* **Ink on paper** for the rest. Teal draws a measured value or effect. Grey
  marks what the model cannot tell apart.
* **Colour never carries meaning alone.** A label, a sign or a line style says
  the same thing. Text contrast is at least 4.5:1.
* **Headings are findings**, written as a short sentence.
* **Sections are separated by space and one thin line.** No cards, shadows,
  gradients, icons or small uppercase labels.
* **Epilogue for all text**, IBM Plex Mono only for numbers in columns. Both
  are served from `static/fonts/`, so no font is fetched from a third party.
* **No text below 14 px.** Touch targets are at least 44 px.

Palette and CSS live in `src/ui/css.py`, the parts of the first page in
`src/ui/answer.py`, and the Plotly theme in `src/ui/chart_theme.py`.

CSS class names use the `kb-` prefix. The map legend classes and the
`kss_choropleth` widget key keep `kss-` from before the project was renamed.
They are internal and no user sees them.

**Number formatting is a single policy**, implemented in `src/ui/labels.py`:
decimal comma throughout, one decimal for movements and effects, whole numbers
for index values, explicit sign where direction is the point, and no sign at
all on a value that rounds to zero. Charts and the tables beside them must
agree to the last digit.

---

## 7. Page Structure

There is no sidebar. The row at the top of every page links the three pages.

**Din kommun (`app.py`)** is one kommun in depth, and the first page. Search
with all 290, lowest position first; the answer as a sentence, with rank, index,
kronor and movement; a strip with all 290; index and kronor over time with
optional comparison kommuner; what the model explains of the gap, with controls
shown as numbers rather than bars; five kommuner on the same level; the
five-year direction; the highest in the same län; the structural values and
SCB's own index; age (below); the glossary. `?kommun=2380` in the address opens
a chosen kommun.

**Riksöversikt (`pages/01_Riksoversikt.py`)** is all 290 at once. Key figures;
a map with a position/movement choice beside a histogram of the same quantity;
the two index measures against each other; the forecast with its backtest; the
full sortable table with CSV download.

**Så räknas det (`pages/03_Metod.py`)** is what the measure is, and what the
models can and cannot separate. The model as a flow; the coefficient chart with
a reading guide; the within-kommun panel under its own heading; age; pipeline
steps; sources.

**`pages/02_Kommunjamforelse.py`** has no content. It forwards old addresses to
the first page.

**Age section.** Shows how the number of young, working-age, older and oldest
inhabitants is expected to change in the kommun to 2040, and what age says about
position. Its limits are part of the specification:

* The effect of age is 6.8 index points per standard deviation alone and 1.0
  with controls, and that interval holds zero. The page says that no certain
  effect is found. It never says that age has no effect.
* The national income figure (+2.8 %) is always shown with the note that it is
  before deductions and that the real figure is lower.
* A projection is written as what is expected, never as what will happen.
* No advice on taxes, grants or pension age.
* Age never enters the headline model. See METHODOLOGY 14.

Every chart carries a reading guide with a worked example, and every term the
dashboard uses is defined in the glossary.

---

## 8. Acceptance Criteria

1. All pages render against the committed artifacts with no exception
   and no unresolved `{placeholder}`, enforced by `tests/test_pages_render.py`.
2. Every `SWEDISH_LABELS` key a page references exists, enforced by
   `tests/test_labels.py`, matching both quote styles.
3. Every number quoted in the UI copy matches the artifacts, enforced by
   `tests/test_copy_matches_artifacts.py`. A pipeline rerun that changes a
   result fails the suite until the copy is updated.
4. No rendered string describes the retired model, and no rendered string uses
   the "tappa mark" idiom, both enforced in `tests/test_labels.py`.
5. No typographic dashes in user-facing Swedish text.
6. The forecast artifact is absent rather than wrong when the backtest gate
   fails, and the dashboard renders correctly without it. The same holds for the age
   artifact.
7. No year is hardcoded where `src/provenance.py` can supply it.

---

## 9. Two Layer Language Rule

**Every user-facing string is Swedish and comes from `SWEDISH_LABELS` in
`src/ui/labels.py`.** Swedish text hardcoded in component logic is rejected in
review. Code, comments, docstrings, commit messages and documentation are
English.

This is the most violated rule in projects of this kind. The check is
mechanical: if a Swedish word appears inside a `.py` file outside
`labels.py`, it is a bug.

---

## 10. Deployment

Streamlit Community Cloud, serving the branch directly with no build step.

**This is why `artifacts/` is committed and is a published contract**
(METHODOLOGY 11.7). `pipeline.py` runs locally only; the deployed app reads
the parquet files straight from git. An artifact whose schema changes in the
same commit as the page that reads it is fine; changing one without the other
breaks the live site.

---

## 11. Out of Scope

* Real (inflation-adjusted) skattekraft
* Causal identification of any kind; the decomposition is descriptive
* One-year growth forecasting; the data does not support it
* Kommun-level policy recommendations
* Any ranking by predicted distress

---

## 12. Document Cross-References

| Document | Contents |
|---|---|
| `METHODOLOGY.md` | Model specification, formulas, limitations, decision record |
| `KRI_Dataset_Identification.md` | SCB tables, API queries, data audit |
| `README.md` | Orientation, screenshots, install |
