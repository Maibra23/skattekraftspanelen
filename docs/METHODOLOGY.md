# METHODOLOGY.md - Methodology Bible

**Project:** Skattekraftspanelen

This document is both a development reference and the basis for the methodology section displayed in the dashboard. It documents the theoretical foundation, the exact regression specification, every formula, the evaluation criteria, and all known limitations.

For data sources and URLs, see `KRI_Dataset_Identification.md`. This document focuses on **why** and **how**, not **where the data lives**.

---

## 1. Theoretical Foundation

### 1.1 The economic question

Swedish kommuner finance their operations primarily through municipal income tax (kommunalskatt) levied on residents' taxable employment income. The tax base per inhabitant, *skattekraft*, is therefore the central determinant of a kommun's fiscal capacity.

Skattekraft varies enormously across the 290 kommuner: in 2024 the figure was about 481 000 SEK per inhabitant in Danderyd and about 185 000 SEK in Årjäng, the lowest. The Swedish kommunalekonomisk utjämningssystem partially offsets these differences through grants from high-skattekraft to low-skattekraft kommuner, but the underlying tax base remains a real constraint on each kommun's fiscal autonomy and creditworthiness.

### 1.2 Why study skattekraft *growth* rather than levels

Levels are dominated by structural, slow-moving differences (industry composition, geography, settlement history). The interesting analytical and policy question is the *direction* of change: which kommuner are seeing their tax base erode or expand, and what structural factors drive this?

Growth rates are also stationary, which is required for valid panel inference. Levels are non-stationary in nominal SEK due to inflation and real growth.

### 1.3 Why structural factors

Standard public-finance literature (e.g. Bergvall et al. on Nordic municipal finance; OECD reports on subnational fiscal sustainability) identifies four structural drivers of municipal tax base trajectories:

1. **Labor market conditions** (unemployment): direct effect on income tax collected
2. **Demographic composition** (dependency ratio): share of population in tax-paying ages
3. **Population dynamics** (growth or decline): net migration affects future tax base
4. **Human capital** (education levels): predicts wage growth and labor force participation

These are the four right-hand-side variables in our model.

### 1.4 What this model is NOT

* **Not a causal model.** The estimated coefficients describe associations within a panel, not causal effects. Reverse causality (low growth leads to unemployment) is plausible. The fixed-effects specification controls for time-invariant confounders but not for simultaneity.
* **Not a one-year forecast, as of 2026-09-07.** One-year growth is not recoverable from this data (§3.4). The forecast is five-year drift in relative position, scored out of sample before shipping, at Spearman +0.312 (§3.5).
* **Not a lever.** `edu_share` correlates +0.811 with the index and is by far the strongest cross-sectional driver. "Kommuner whose residents are more educated have a higher tax base" is robust and close to mechanical; it is a description of the same underlying fact, not an instrument a kommun can pull. See §7.15.
* **Not a substitute for the official utjämningssystem analysis.** That analysis uses confidential micro-data and richer covariates. This is a public-data, replicable analog.

---

## 2. Empirical Model Specification

### 2.1 Equation

For kommun *i* and year *t*:

$$
\Delta\text{TaxBase}_{it} = \alpha_i + \gamma_t + \beta_1 \text{Unemployment}_{it} + \beta_2 \text{DependencyRatio}_{it} + \beta_3 \text{PopGrowth}_{it} + \beta_4 \text{EduShare}_{it} + \varepsilon_{it}
$$

Where:
* `DeltaTaxBase_it` = year-over-year percent change in skattekraft per inhabitant, current SEK
* `alpha_i` = kommun fixed effect (290 dummies, one omitted)
* `gamma_t` = year fixed effect (one dummy per estimation year, one omitted)
* `beta_1, beta_2, beta_3, beta_4` = structural coefficients
* `epsilon_it` = idiosyncratic error

Since 2026-09-07 the **primary** version of this equation carries the RHS variables at *t−1*, not *t*. See §2.6 for the evidence and §2.7 for what this model is and is not used for.

### 2.2 Variable construction

| Variable | Construction |
|---|---|
| `tax_base_growth_pct` | `(skattekraft_t / skattekraft_{t-1} - 1) * 100` |
| `unemployment_rate` | Direct from SCB STATIV, percent |
| `dependency_ratio` | `(pop_0_19 + pop_65plus) / pop_20_64`, from BE0101 age cells — 5-year bands where the table offers them, single years otherwise |
| `population_growth_pct` | `(pop_total_t / pop_total_{t-1} - 1) * 100`, where `pop_total` is **SCB's published all-ages total**, not a sum of the age cells (§12.8) |
| `edu_share` | `100 × (SUN 6 + SUN 7) / (all SUN levels)`, ages 25–64, both sexes, from SCB UF0506 |

*The `edu_share` denominator was incomplete here until 2026-09-07 and is stated precisely now, because the choice moves the level materially.* The denominator is **every** person aged 25–64 including SUN level `US` — *uppgift om utbildningsnivå saknas*. Excluding the unknowns instead would raise Danderyd from 61.17 to 63.27 and Filipstad from 11.89 to 12.28 (2024), so the choice shifts levels by roughly 0.4–2.1 points and shifts them *unevenly*, more for high-education kommuner. It barely moves the ranking, but `edu_share` is the dominant cross-sectional driver (β × SD = +10.94), so any figure quoted from it depends on this convention. Verified live against SCB on 2026-09-07: the panel reproduces the with-`US` definition exactly (max abs diff 0.0).

### 2.3 Sample

* **Cross-sectional units:** 290 kommuner (all Swedish municipalities, 2024 boundaries)
* **Time period:** 2010 to 2027 (18 years, annual)
* **Total observations:** 5 220 (**unbalanced** — see 2.3.1)
* **Estimation sample:** 2010 to 2024, where all four structural variables exist
* **Lag for growth variables:** 2010 growth requires 2009 levels for skattekraft and population; ensure fetch covers 2009 even though 2009 is dropped from the regression sample.

#### 2.3.1 The panel is ragged at the top end

The four SCB sources refresh on different cadences and no longer share an end year:

| Source | Variables | Coverage |
|---|---|---|
| OE0101 skattekraft | `tax_base_per_capita`, `tax_base_growth_pct`, `tax_base_index_riket` | 2010–**2027** |
| BE0101 befolkning | `dependency_ratio`, `population`, `population_growth_pct` | 2010–**2025** |
| UF0506 utbildning | `edu_share` | 2010–**2025** |
| AA0003 arbetslöshet | `unemployment_rate` | 2010–**2024** |

Truncating every source to the shortest would discard the newest skattekraft, which is the point of maintaining current coverage. The panel is therefore anchored on skattekraft: every kommun-year with a skattekraft growth rate is a row, and shorter sources are null in the years they do not reach. All 290 kommuner are present in every year — the raggedness is across *variables*, never across municipalities.

`PanelOLS` tolerates unbalanced panels and the estimation `.dropna()` reduces the sample to complete cases, so the model is fit on 2010–2024 exactly as before.

**Any analysis needing all four structural variables must read `complete_case_max_year` from `artifacts/data_provenance.json` rather than assuming `max(panel.year)`.** That file records each source's coverage and is regenerated on every pipeline run. Assuming the panel's own maximum year would silently use 2027, where three of the four variables are null.

#### 2.3.2 Data status as of 2026-12-29, and when it changes

| Variables | Complete through | Constraint |
|---|---|---|
| skattekraft, growth, SCB index | **2027** | none — SCB publishes this two years ahead |
| dependency ratio, population, population growth | **2025** | 2026 population does not exist until Feb 2027 |
| education share | **2025** | 2026 education does not exist until 2027 |
| unemployment | **2024** | **the binding constraint** — see below |
| **all five together** | **2024** | `complete_case_max_year` |

**Why skattekraft is ahead is not an accident, and it is not a forecast.** Because of the t−2 rule (7.6), the tax base for year *t* is set from income in *t−2*: the 2027 figure reflects **2025 income**. It is a decided, published amount, not a projection. This also means pairing 2027 skattekraft with hypothetical 2027 values of the other variables would be pairing 2025 income with 2027 conditions — the ragged tail reflects the real structure of these statistics rather than a gap to be closed.

**The unemployment gap closes around February 2027.** `AA0003B/IntGr1KomUtbBAS` was last updated 2026-02-13 carrying 2022–2024, so the annual STATIV refresh appears to land in February. Until then no municipal open-unemployment figure for 2025 exists at SCB.

**Sources checked and ruled out for filling 2025 unemployment** (verified 2026-09-07 — recorded so this is not re-investigated):

| Source | Why not |
|---|---|
| `AA0003B/IntGr1KomUtbBAS` | the live STATIV table; `Tid` = 2022–2024, no 2025 |
| `AM0210D/ArRegArbStatus` (BAS) | municipal, but 2020–2024 and a different definition |
| `AM0401N/NAKUBefolkningLK` (AKU/LFS) | quarterly to 2026K2, but `Region` holds only **3 municipalities** (Stockholm, Malmö, Göteborg) out of 290. AKU is a sample survey — its own ContentsCodes include "Margin of error ±" — so municipal estimates for small kommuner are not producible |
| `AM0207` (RAMS) | municipal series end 2018/2021 |
| Kolada `N01720`, `N03937` | carry 2025, but at 0.72x and 3.65x our levels respectively; splicing puts a definitional break at the estimation year. See 12.6 |

**The cost of waiting is low.** Relative position is near-frozen: Spearman(position_t, position_t+1) = 0.991 and 0.929 at ten years. Moving the cross-section from 2024 to 2025 would move the median kommun **2 rank places out of 290**. The descriptive spine, which is what users see, is unaffected either way because it is computed from skattekraft alone and already runs to 2027.

### 2.4 Estimation

`linearmodels.PanelOLS` with `entity_effects=True, time_effects=True`. Standard errors clustered at kommun level (`cov_type='clustered', cluster_entity=True`).

### 2.5 Why two-way fixed effects

* `alpha_i` absorbs all time-invariant kommun characteristics: geography, industry mix, historical settlement, distance to Stockholm, language minority status, etc.
* `gamma_t` absorbs all aggregate annual shocks: national wage growth, federal policy changes, COVID, inflation surges, business cycle.
* What's left in `beta_1..beta_4` is the within-kommun, between-year association after both layers of fixed effects.

This is the standard specification in modern applied micro for panel data. It is not the only specification (random effects, between estimator, dynamic panel) but it is the most defensible default when both kommun and year heterogeneity matter.

### 2.6 Specifications: which one is primary

*Revised 2026-09-07. This section is what tells a reader which numbers to quote, so it was corrected ahead of the rest of the document.*

The **lagged specification is primary**. `X_it` is replaced by `X_{i,t-1}` on the RHS; the contemporaneous specification is retained as a robustness check.

**Why the lag is primary, not a robustness check.** Within-kommun correlation between `tax_base_growth_pct` and each regressor, by lag, on the 2010–2026 panel (entity-demeaned, N = 4 350 at lags 0–2):

| Lag | `unemployment_rate` | `dependency_ratio` | `population_growth_pct` | `edu_share` |
|---|---|---|---|---|
| t (contemporaneous) | −0.180 | +0.151 | −0.132 | +0.217 |
| **t−1** | **−0.500** | **+0.376** | −0.087 | **+0.481** |
| t−2 | −0.405 | +0.288 | **−0.287** | +0.380 |
| t−3 | −0.152 | +0.235 | +0.115 | +0.323 |

Every regressor's association peaks at t−1 or later — three of four at t−1, population growth at t−2. This is what the two-year publication lag on skattekraft (§7.6) implies: the income year underlying a given skattekraft figure precedes it, so pairing `X_it` with `Y_it` pairs each regressor with an outcome partly determined before it was measured. Closes audit finding F4.

The estimated specifications agree. Values below are from `artifacts/coefficients.parquet`, which now carries a `role` column (`primary` / `robustness`) plus `n_obs` and `r_squared_within` per spec:

| | contemporaneous (`main`) | **lagged (primary)** |
|---|---|---|
| `unemployment_rate` | −0.0586 (t = −3.77) | **−0.1063 (t = −7.32)** |
| `dependency_ratio` | −3.746 (t = −4.63) | −3.805 (t = −4.88) |
| `population_growth_pct` | −0.0798 (t = −2.64) | −0.0792 (t = −2.57) |
| `edu_share` | +0.0187 (t = +0.65) | −0.0071 (t = −0.29) |
| R²(within) | 0.0083 | **0.0364** |
| N | 4 350 | 4 350 |

The lagged spec is better identified on the variable that carries the signal and explains 4.4× more of the within-kommun variation. It is also the only version usable for forecasting, since it needs no contemporaneous data. `edu_share` is insignificant in both (|t| < 0.7) and its sign flip between them is noise, not a finding — education is a between-kommun variable, and the entity effects absorb it (§7.7).

**A naming caveat.** The `spec` values in `coefficients.parquet` are unchanged: the demoted contemporaneous spec is still called `main`, because artifacts are a published contract (§11.7). Primacy is carried by the `role` column, which is what the dashboard filters on.

| Remaining robustness spec | Specification | Why |
|---|---|---|
| Contemporaneous | `X_it` on RHS | The pre-2026-09 primary; retained to show the lag is what changes the result |
| Drop COVID | Exclude 2020 and 2021 | COVID may dominate year FE |
| Larger kommuner only | Subsample with 2024 population > 10 000 | Small kommuner have noisier growth |
| Without education | Drop beta_4 | Education stock varies slowly; check if it materially changes other betas |

If the primary coefficients are stable across these specifications, the model is robust. If they flip sign or change magnitude dramatically, document and discuss.

### 2.7 What this model is for, after the 2026-09 remediation

*Added 2026-09-07 (T2.4).*

The two-way FE model is the **within-time inference panel**: it answers "within a kommun over time, how do its structural conditions move with its tax base growth?" It is not the ranking engine and never was one. 98 % of the variation in relative position is *between* kommuner, and `alpha_i` absorbs exactly that variation. Ranking and the position decomposition come from the cross-sectional estimator (`src/model/estimate_cross.py`, `artifacts/coefficients_cross.parquet`).

The two models must be presented as separate findings under separate headings. The FE panel's heading is *"Samband inom kommuner över tid"* (`SWEDISH_LABELS["within_section_title"]`), and its accompanying caveat states that these coefficients cannot rank kommuner.

---

## 3. The forecast: what failed, and what replaced it

### 3.1 The retired vulnerability score (historical)

*Sections 3.2 and 3.3 described the score's standardisation and its quintile risk
classes. They were removed on 2026-09-09 together with the code, because a
methodology section that specifies a model nobody can run is a trap: the next
reader rebuilds it.*

The original Path A predicted 2025 growth per kommun from the fitted two-way FE
model — kommun fixed effect, plus the mean of the 2022–2024 year effects as a
proxy for the unobserved 2025 effect, plus the four structural variables at
their 2024 values. That prediction was standardised, sign-flipped into a
`vulnerability_score` where higher meant worse, and cut into quintiles giving
exactly 58 kommuner "hög risk" every year by construction.

Three properties of that design are worth keeping on the record, because each
is a mistake that is easy to repeat:

1. **The quintile cut was relative, so it could never report good news.** 58
   kommuner were "hög risk" in every year, including years when every tax base
   in the country grew. The label said fiscal distress; the arithmetic only
   ever said "lowest fifth of this ranking".
2. **The year-effect proxy assumed the future resembled the recent past** in a
   model whose year effects absorb the national business cycle — the single
   largest component of any one year's growth.
3. **Nothing scored it before it shipped.** The failure below was discoverable
   only because the horizon eventually closed. See §3.4.

`src/model/predict.py`, `artifacts/predictions.parquet` and
`artifacts/ranking.parquet` no longer exist. The numbers the model scored are
preserved in §3.4 and in `tests/fixtures/audit_baseline_2026-09-04.json`, which
`tests/test_copy_matches_artifacts.py` still checks the dashboard's account
against.

### 3.4 The standard was right. The model failed it, and here is the replacement.

*Rewritten 2026-09-07 (T4.1).*

This section used to argue that "prediction does not require causal identification … for a stress monitor rather than a policy counterfactual, predictive validity is the right standard." **The argument is sound and is kept.** The problem was never the standard; it was that the model was never held to it.

**What happened when it finally was.** The 2025 horizon has closed and SCB has published the outcome, so the forecast could be scored against reality:

| Metric | Result |
|---|---|
| Pearson r, predicted vs realised 2025 growth | **+0.016** |
| Spearman ρ | +0.033 |
| RMSE | 1.512 pp |
| RMSE, naive "guess the national mean" | **0.974 pp** |
| Predicted dispersion vs realised | 0.33 pp against 0.98 pp — three times too narrow |
| Realised growth by risk class | låg 4.74 %, medel 4.52 %, hög 4.68 % — not separated, not monotone |

The forecast lost to guessing the national mean by 55 %, and the risk classes did not order kommuner by what actually happened. Reproduced three times through independent code paths (the audit's ad-hoc scripts, the T0.3 fetch-layer fixture, and the committed panel) agreeing to four decimal places, so this is a property of the model rather than of how it was measured.

**Why one-year growth was never recoverable.** Year-demeaned autocorrelation of the growth rate is about **−0.05**: a kommun that grew unusually fast last year is very slightly *less* likely to do so again. That is a property of the data, and no estimator repairs it. The raw pooled figure looks positive (+0.15 to +0.29 depending on the window) only because national wage growth moves all 290 kommuner together — variation a two-way FE model removes by construction and therefore cannot exploit.

**What replaced it.** A five-year drift forecast, scored on every available origin before being shipped (§3.5). It clears the same standard this section always named:

| | RMSE | Spearman ρ |
|---|---|---|
| **drift model** | **2.092** | **+0.312** |
| naive constant mean | 2.294 | +0.005 |
| persistence ("the trend continues") | 2.943 | +0.147 |

### 3.5 The five-year drift forecast, and the harness that gates it

*Added 2026-09-07 (T3.1–T3.3, T4.1).*

**Target.** Movement in relative position over five years, in index points — not one-year growth, which is not recoverable, and not a level, which is nearly frozen.

**Estimation.** Drift over [t−5, t] regressed on the four structural variables as they stood at t−5, then applied to today's values. Fitted in `src/model/forecast.py`.

**Scoring.** `src/model/backtest.py` refits at every origin year on data truncated to that year, predicts five years ahead, and scores against the realised outcome. Eight origins (2015–2022), N = 2 320. Leakage is asserted by tests, not assumed: the training frame never extends past its origin, features come only from the origin year, and no outcome is read from the years in between.

**Benchmarks are mandatory in every report.** Two of them. The plan required the naive constant mean; for a *drift* target that benchmark is nearly vacuous, because drift averages to zero, so the naive prediction is zero and has no correlation with anything by construction. **Persistence** — assume the last five years repeat — is the benchmark that bites, at ρ = +0.147.

**Intervals come from the backtest's own errors**, never from the regression's nominal standard error. A nominal interval describes uncertainty about the fitted line; what a reader needs is uncertainty about an unseen kommun five years out. Nominal 80 % coverage, measured **82 %** at an origin whose errors did not set the quantiles.

**The gate is enforced in code.** `build_forecast` raises `ForecastRejected` and writes nothing when out-of-sample Spearman falls below 0.25. A project without a forward-looking number is a supported outcome, not a failure; leaving that decision to a reader's discipline is how the previous forecast shipped.

**Honest reading of the result.** ρ = 0.31 is modest. It means the ordering between kommuner remains largely unpredictable and the intervals are wide — Överkalix's five-year forecast is −1.30 index points with an interval of [−3.85, +0.93], which spans zero. The dashboard prints that interval beside the point estimate rather than hiding it.

---

## 4. Decomposition of the position gap

*Rewritten 2026-12-29. The earlier text described the growth decomposition that was removed on 2026-09-09 (§13.5).*

### 4.1 Construction

For each kommun *i* in the analysis year, 2024, the gap between its index and the average kommun is split across the variables of the cross-sectional model (`src/model/estimate_cross.py`):

$$
P_{i} - 100 = \hat{\beta}_{edu} (X_{edu,i} - \bar{X}_{edu}) + \hat{\beta}_{unemp} (X_{unemp,i} - \bar{X}_{unemp}) + r_i
$$

where *P* is `relative_position`, the unweighted index in which the average kommun is 100. It is the same index as the ranking, the map and the first page use, so the gap here is the headline index minus 100 for every kommun. `tests/test_decompose_cross.py` checks that for all 290.

Only the two variables that can be told apart from zero get a contribution of their own. The dependency ratio and population growth are in the fitted model as controls. Their contributions are part of the residual *r* and are written to the artifact as `control_*` columns.

*Until 2026-12-29 the model used SCB's population-weighted index as its outcome while the rest of the dashboard used ours. The two scales differ by about 8 points, so the same kommun showed two different gaps on one page. The change moved R² from 0.690 to 0.692 and left every conclusion standing.*

### 4.2 Display in dashboard

The first page shows one bar per contribution, one for the unexplained part and one for the sum, all in index points and all from the same zero line. The heading names the largest contribution, or says that the model explains only part of the position when the residual is the largest.

### 4.3 What the decomposition means

For Filipstad: "The kommun lies 17.8 index points below the average kommun. The model attributes 14.1 to education share and 4.3 to unemployment. Together that is 0.6 more than the whole gap, and the 0.6 is the unexplained part."

It is a description of how the kommun differs, not a forecast and not a list of levers (§7.2, §7.15).

---

## 5. Number Formatting Conventions

All user-facing numbers follow Swedish conventions, applied via helpers in `src/ui/labels.py`:

| Type | Format | Example |
|---|---|---|
| Currency (SEK) | Integer with `\u202f` thousands separator + " kr" suffix | `271\u202f000 kr` displayed as `271 000 kr` |
| Percentage | One decimal, comma decimal separator, " %" suffix | `2,3 %` |
| Signed percentage | Same with leading sign | `+2,3 %` or `-1,8 %` |
| Index points | One decimal, comma decimal, signed when it is a change or a gap | `+1,1` |
| Year | Bare integer | `2024` |

Never display SEK with the "SEK" code in user-facing text. Always "kr".

---

## 6. Sanity Checks (run automatically in pipeline)

The pipeline raises an error and stops if any of these fail. Failure indicates a data quality or join error, not a modeling problem.

### 6.1 Skattekraft level checks

| Check | Expected | Source |
|---|---|---|
| Highest 2024 skattekraft | Danderyd (kod 0162), approximately 481 000 kr | SCB OE0101 fetched data |
| Lowest 2024 skattekraft | Årjäng, approximately 185 000 kr. The five lowest are in the counties of Värmland, Kalmar and Skåne, not in Norrland | SCB OE0101 fetched data |
| National mean skattekraft 2024 | Unweighted mean approximately 231 000 kr (range 200 000-350 000 kr) | Pipeline computed; note: SCB's published "riksmedelvärde" (~251 000 kr) is population-weighted and therefore higher |
| All 290 kommuner present in every year | Yes | Implementation |

### 6.2 Population checks

| Check | Expected | Severity |
|---|---|---|
| National total 2024 | Approximately 10.55 million | hard |
| Stockholm kommun (0180) is largest | True | soft |
| Summed age groups vs **SCB's published total for that kommun** | Within 1.5 % per kommun | hard |
| Summed age groups vs SCB's published totals, nationally | Within 0.05 % | hard |

*Revised 2026-09-07.* The last two rows replace a check that read "sum of kommun populations approximates national total, within 0.1 %". That check was never implemented, and it would not have caught §12.8 if it had been: the error was 0.0015 % nationally while reaching 1 % in one kommun, so a national tolerance is structurally blind to it. The comparison is now against SCB's own published figure rather than an internal expectation, and it is bounded per kommun as well as nationally. Tolerances are measured, not guessed — see §12.8.

### 6.3 Growth rate sanity

| Check | Expected |
|---|---|
| Mean tax_base_growth_pct over 2010-2024 | Positive, between 2.5% and 5% annually (observed: 2.65 %) |
| No kommun has tax_base_growth_pct below -10% in any year | True (observed min: -4.9 %; extreme outliers indicate data error) |
| 2020 growth distribution | Lower than 2019 (COVID effect visible; observed: 2019 mean 3.2 %, 2020 mean 2.2 %) |
| Dependency ratio range | 0.5 to 1.3 across kommuner (observed: 0.508-1.241 through 2024, 1.277 in 2025) |

### 6.4 Model fit checks

*Measured values updated 2026-12-29 for the 2027 figures and the common index scale. Revised 2026-09-07 (T4.1). The old table judged the project on R²(within) of a specification that is no longer the headline. The checks below are the ones that decide whether this project ships.*

| Check | Bar | Measured | Status |
|---|---|---|---|
| **Cross-sectional R², analysis year** | > 0.60 | **0.692** (0.703 / 0.712 / 0.722 for 2021–2023) | Pass |
| **Decomposition residual variance share** | < 40 % | **31.0 %**, and 1 − that reproduces the estimator's R² to 0.002 | Pass |
| **Forecast, out-of-sample Spearman** | > 0.25 or do not ship | **+0.312** over 8 origins, N = 2 320 | Pass |
| **Forecast beats the naive mean** | RMSE lower | **2.09** against 2.29 | Pass |
| **Forecast beats persistence** | RMSE lower | 2.09 against **2.94** | Pass |
| **Interval calibration** | ≈ nominal coverage | **82 %** measured against 80 % nominal, out of sample | Pass |
| Max VIF, cross-sectional design | < 5 | **1.95** | Pass |

The legacy within-design checks are retained below for continuity, and are no longer what the project stands on:

| Check (within design) | Expected | Actual (2026-04-24 review) | Status |
|---|---|---|---|
| R2 (within), contemporaneous spec | Originally expected >0.10 | **0.0083** - see 7.10 | Note: Below prior expectation |
| R2 (within), lagged spec — now primary | — | **0.0364**, 4.4x the contemporaneous | See 2.6 |
| At least 2 of 4 betas statistically significant | At cluster-robust 5% level | 3 of 4 significant (unemployment p<0.001, dependency p<0.001, population p=0.008; education p=0.52 n.s.) | Pass |
| Sign of beta_1 (unemployment) | Negative | **-0.059** (p<0.001) | Pass |
| Sign of beta_3 (population growth) | Originally expected positive | **-0.080** (p=0.008) - negative after two-way demeaning; see 7.11 | Note: Sign reversal (explained) |
| beta_4 (edu_share) significance | May be insignificant (7.7) | **+0.019** (p=0.52) - confirmed insignificant | Pass - Expected |

**Note on 6.4 enforcement:** These model fit checks are **diagnostic, not blocking**. Unlike the data integrity checks in 6.1-6.3 (which halt the pipeline on failure), the model fit checks are informational - a low R2(within) or an unexpected coefficient sign indicates that the specification should be interpreted carefully, but does not indicate a data error. The pipeline logs these results but does not halt, because the findings are empirically valid (see 7.10 and 7.11 for detailed explanations).

---

## 7. Known Limitations

The ones a reader needs in order to trust the numbers are also stated on the page *Så räknas det*.

### 7.1 Open arbetslöshet is a register-based proxy, not AKU

The unemployment variable comes from Arbetsförmedlingen registrations, not from the AKU labor force survey. AKU is the official unemployment statistic but is unavailable at kommun level for small kommuner due to sampling. Register-based open arbetslöshet captures only those who have registered with Arbetsförmedlingen, so it underestimates true unemployment among groups less likely to register (young people not yet eligible for benefits, some immigrants, etc.). It is, however, the standard kommun-level measure used by SKR and Finansdepartementet for kommun-level analysis.

### 7.2 No causal identification claim

Two-way FE controls for time-invariant confounders and aggregate year shocks. It does not address simultaneity (low growth leads to unemployment), measurement error, or omitted time-varying variables. The model is descriptive and predictive, not causal.

### 7.3 The forecast assumes structural stability

The five-year forecast rests on how kommuner have moved since 2010. A shock unlike anything in that period, for instance a large industrial closure in a single kommun, is not captured. The interval comes from the errors the forecast has made before, so it is no wider than the past has been.

### 7.4 Year fixed effect proxy (historical)

The retired one-year prediction needed a year effect for a year not yet observed and used the mean of 2022-2024. The forecast that replaced it needs no year effect, because it targets movement relative to the other kommuner (§3.5).

### 7.5 No housing or migration variables

Migration flows (in/out flytting) and housing market variables (kommun-level house prices) could strengthen the model but were descoped to maintain the 5-day timeline. Easy extension if pursued further.

### 7.6 Skattekraft published with 2-year lag relative to income year

The skattekraft figure for year *t* reflects income earned in year *t-2*. The 2025 published number reflects 2023 income. The dashboard states this lag in the explanation of skattekraft on the first page.

**Corrected 2026-09-07 (T4.1).** This section used to say the lag "does not bias the analysis". That is true of the *growth rate calculation* — the lag is consistent across years, so a ratio of two lagged figures is unaffected — and **false of the pairing between X and Y**. Regressing skattekraft growth at *t* on structural variables at *t* pairs each regressor with an outcome that was substantially determined two years earlier.

The data says so plainly. Within-kommun correlation of growth with each regressor, by lag:

| Lag | `unemployment_rate` | `dependency_ratio` | `population_growth_pct` | `edu_share` |
|---|---|---|---|---|
| t (contemporaneous) | −0.180 | +0.151 | −0.132 | +0.217 |
| **t−1** | **−0.500** | **+0.376** | −0.087 | **+0.481** |
| t−2 | −0.405 | +0.288 | **−0.287** | +0.380 |
| t−3 | −0.152 | +0.235 | +0.115 | +0.323 |

Every regressor's association peaks at t−1 or later. This is why the lagged specification is now primary (§2.6), and it closes audit finding F4.

### 7.7 Education variable moves slowly

The within-kommun variation in education share across 15 years is modest. beta_4 may have a wide confidence interval and may not be statistically significant. This is a known feature of slow-moving demographic stocks, not a defect in the model. If beta_4 is insignificant, we report it honestly and discuss interpretation.

### 7.8 Definition change in unemployment series (2018)

SCB updated the methodology for "Andel öppet arbetslösa" in 2018, applied retroactively to 1997. Pre-2018 published values may differ slightly from current values. We use the current (post-2018) consistent series throughout.

### 7.9 Unemployment rate is the SCB-published total aggregate

The pipeline requests unemployment rates using the SCB-provided total-aggregate codes (`BakgrVar='TOT'`, `Kön='1+2'`, `UtbNiv='000'`). These codes select the already-aggregated "all backgrounds, both sexes, all education levels" series that SCB publishes directly. No client-side averaging across sub-categories is performed.

This approach was adopted during pipeline implementation when the SCB STATIV tables were restructured (see 12.2). Using the published total avoids the weighting ambiguity entirely and ensures the series matches the aggregate figures SCB publishes in its statistical news releases.

### 7.10 Low R2(within), and what the prediction was actually made of

The within R2 of 0.0083 means that the four structural variables explain only 0.83% of the residual variation **after removing entity and year fixed effects**. This does not mean the model is useless - it means the entity and year effects absorb the vast majority of variation, which is the point of two-way FE.

**Why this is expected:**
* Entity fixed effects absorb all time-invariant kommun differences (geography, industry mix, commuting patterns, historical settlement) - these explain most cross-sectional variation in tax base growth.
* Year fixed effects absorb all aggregate annual shocks (national wage growth, inflation, policy changes, COVID) - these explain most time-series variation in tax base growth.
* What remains after absorbing both layers is the **within-kommun, between-year deviation from trend** - a very small residual signal.
* The individual coefficients are still statistically significant and economically meaningful: a 1 pp increase in unemployment within a kommun is associated with a -0.059 pp decrease in tax base growth, holding all else constant.

**Implications for prediction — corrected 2026-09-07, the previous text was factually wrong.**

This section used to say that "the vulnerability score is dominated by the entity fixed effects (historical patterns), not by current structural conditions", and that claim was rendered to users in the dashboard. It is the opposite of what the artifact says. Decomposing the prediction's variance:

| Component | Share of prediction variance |
|---|---|
| Structural conditions (the four variables) | **≈ 91 %** |
| Entity fixed effects | **8.8 %** |

The score was dominated by the structural variables, not by the entity effects. What the entity effects absorb is the *variation used for estimation*, which is a different quantity from the variation in the *prediction*, and the two were conflated.

**The larger correction is what replaced the score entirely.** The dominance question is now moot: the vulnerability score was retired in Phase 2–3 because it did not work, not because its variance decomposed one way or the other. See §3.4.

**And the driver ordering inverts between designs.** The dashboard reported `dependency_ratio` as the largest contributor at 59.1 % of prediction variance. That figure is from the *within* design. Between kommuner — which is the question a reader of a kommun ranking is actually asking — `dependency_ratio` has a confidence interval spanning zero in every year 2021–2024 and adds **0.001** to R². The ordering that holds between kommuner is:

| Variable | Adds to cross-sectional R² | β × SD (index points) | 95 % CI |
|---|---|---|---|
| `edu_share` | 0.658 of 0.692 on its own | **+10.94** | [+6.93, +14.95] |
| `unemployment_rate` | +0.031 | **−2.93** | [−4.19, −1.67] |
| `dependency_ratio` | +0.001 | −0.71 | [−2.67, +1.26] |
| `population_growth_pct` | +0.001 | −0.59 | [−2.14, +0.95] |

**Two of the four variables are not separately identified between kommuner**, and the reason is scale rather than collinearity: `dependency_ratio` has a cross-kommun SD of 0.116, so it barely varies between kommuner at all. Its VIF is 1.93 — collinearity is not the problem (§7.14).

**In academic context:** Two-way FE specifications commonly show low within R2 in municipal-level panels (see Wooldridge 2010 ch. 10; Angrist & Pischke 2009 ch. 5). The R2 statistic is not the right criterion for assessing whether coefficients are informative - t-statistics and coefficient stability across robustness specifications are more relevant.

### 7.11 Population growth coefficient is negative after demeaning

The population growth coefficient beta_3 = -0.080 (p = 0.008) is negative, which contradicts the intuitive expectation (and the raw positive correlation) that growing populations should be associated with growing tax bases.

**Explanation:** After two-way demeaning:
* The raw (level) positive correlation between population growth and tax base growth reflects **between-kommun** differences: thriving kommuner have both growing populations and growing tax bases.
* The **within-entity** effect captures a different dynamic: when a specific kommun experiences above-trend population growth in a specific year (holding its time-invariant characteristics constant), the per-capita tax base may temporarily dilute. This happens because population inflows (especially young families, immigrants, or students) may initially contribute less to the per-capita tax base than the existing residents.
* This within-entity negative effect is consistent with findings in the municipal finance literature where rapid population growth creates a lag between population arrivals and tax base expansion.

**This is not a data error.** The "no_education" and "lagged" robustness specifications should be consulted to verify that the sign and magnitude are stable. If beta_3 flips sign in robustness checks, this finding should be treated with caution.

### 7.12 Nominal kronor, and where inflation does and does not matter

No series in this project is deflated. That matters far less than it sounds, because almost every published quantity is a ratio taken **within a single year**, so the price level cancels:

| Quantity | Construction | Inflation exposure |
|---|---|---|
| `relative_position`, drift | kommun ÷ the same year's cross-kommun mean × 100 | **none** |
| Cross-sectional model, decomposition | outcome is an index | **none** |
| Five-year drift forecast | forecasts a difference in index points | **none** |
| FE panel | nominal growth, but `time_effects=True` | **none in the betas**: gamma_t absorbs whatever is common to all kommuner in a year, inflation included |
| Skattekraft in kronor, on the trend chart | raw SEK per capita | **the only exposed surface** |

The trend chart is therefore the one place a reader can be misled: the unweighted national mean rose from 162 909 kr in 2010 to 257 176 kr in 2027, **+58 %**, and a kommun whose real tax base was flat still shows a rising line. `SWEDISH_LABELS["explain_trend_text"]` states this beside the chart, and points the reader at the index, which is inflation-neutral. The first page shows the two in separate tabs, with the index first.

Deflating was considered and not done. It would require a fifth SCB source (KPI, PR0101), a base-year choice, and a deflator column through the panel, to change one chart out of roughly a dozen surfaces while complicating the four-variable framing the rest of the project rests on. Disclosure is the proportionate treatment; if a real series is ever wanted, add it as a second line on that chart rather than replacing the nominal one, because kronor as published are what a kommun's accounts actually show.

An earlier version of this section warned that predicted 2025 growth carried an inflation component through its year-effect proxy. That prediction path was removed (13.4); the forecast that replaced it targets index drift and carries no price level at all.

### 7.13 Two indexes: ours and SCB's

The project's own statistics treat all 290 kommuner equally regardless of population size. Stockholm (~1 million) counts the same as Bjurholm (~2 400). This is the right frame for a ranking *of kommuner as fiscal entities*, and it is not the frame SCB uses.

**Expanded 2026-09-07 (T4.1): the project now carries both measures, and they must never be mixed.**

| | `relative_position` (ours) | `tax_base_index_riket` (SCB) |
|---|---|---|
| Denominator | unweighted mean of the 290 kommuner | population-weighted riksmedelvärde |
| Used by | ranking, map, drift, the cross-sectional model, the decomposition and the forecast | shown beside ours for comparison, used in no model |
| 2024 denominator | 230 660 SEK | 251 437 SEK |
| 2026 denominator | 248 378 SEK | 270 969 SEK |
| 2027 denominator | 257 176 SEK | see SCB, table SkatteKraft, region 00 |
| Rounding | unrounded | whole percent |
| Mean across the 290 kommuner | exactly 100 by construction | **91.7** (2024), **91.8** (2027) |

Because the weighted denominator is the larger one, **our index exceeds SCB's for every single kommun-year** — mean +7.1 index points across all years and +8.2 in 2027, minimum +4.5, maximum +17.8. Danderyd 2027 reads 211 on ours and 193 on SCB's. Neither is wrong; they answer different questions.

The two correlate at Pearson 0.997 and Spearman 0.991 across all years, and at 0.999 within 2027, so rankings barely differ — but a *level* quoted from one and compared to a level from the other is simply an error, and a reader who checks our figure against Regionfakta will find a discrepancy that has nothing to do with data quality. The dashboard therefore shows both, labels each with its denominator, states the offset in words, and plots all 290 kommuner against the 45° line so the systematic nature is visible rather than asserted.

SCB's rounding is also too coarse to measure drift over short windows: a kommun can move a whole index point on rounding alone, which is why `relative_position` is unrounded and is the measure drift is computed from.

### 7.14 Collinearity was measured, not assumed — and it is not the problem

*Added 2026-09-07 (T4.1). Closes audit finding F3.*

The audit flagged that three of six within-kommun variable pairs exceed |0.65| and that this had never been checked. It has been now, for both designs, and the result is not what the finding implied.

| Design | Max VIF | Pairs above \|0.65\| | Condition number |
|---|---|---|---|
| Within (entity-demeaned) | **2.55** | 3 — edu × unemployment −0.655, edu × dependency +0.714, unemployment × dependency −0.703 | 93 |
| Cross-sectional (analysis year) | **1.95** | 0 — strongest pair is edu × population growth at +0.567 | 510 |

Those three within-design correlations reproduce the audit's figures to three decimals from an independent implementation, so the finding is real where it was found. But a maximum VIF of 2.55 is **below the conventional warning threshold of 5**. F3 is therefore "moderate correlation, not severe collinearity": it inflates variance somewhat and was never the reason the old model failed. The estimand mismatch was.

**Collinearity is also not why two variables are unidentified between kommuner.** `dependency_ratio` has a cross-sectional VIF of 1.93 and is still not separable from zero — because its cross-kommun SD is 0.116. It barely varies between kommuner. That is a scale problem, and no amount of decorrelation fixes it.

### 7.15 The attribution is close to a restatement, and must be read that way

*Added 2026-09-07 (T4.1).*

`edu_share` correlates **+0.811** with the index and carries almost the whole cross-sectional fit: on its own it gives R² = 0.658 of a total 0.692. The decomposition therefore attributes most of a kommun's position to its education share.

That relationship is robust, and it is also close to mechanical. Taxable employment income and educational attainment are two measurements of substantially the same underlying thing — a local labour market's earning capacity. "Kommuner whose residents are more educated have a higher tax base" is a true and useful description. It is **not** a lever: a kommun cannot raise its tax base by raising its education share the way the bar chart's length might suggest, because the bar is largely restating the outcome in another unit.

This is the single most important caveat for a reader of the decomposition, and the dashboard says so rather than leaving the bar to speak for itself.

### 7.16 The decomposition is weakest exactly where the numbers are largest

*Added 2026-09-07 (T4.1).*

The model is linear, and the top of the distribution is not. Two worked cases from the analysis year:

| | Gap from the mean | Education | Unemployment | Residual |
|---|---|---|---|---|
| Filipstad | −17.8 | −14.1 | −4.3 | **+0.6** |
| Danderyd | +108.6 | +49.2 | +4.6 | **+54.8** |

Filipstad is explained almost exactly. For Danderyd, **half the gap is unexplained** — tax base concentrates at the top far faster than education share rises. The attribution is trustworthy in the body of the distribution and weak in the tail, so a decomposition shown for one of the handful of richest kommuner must say so. The first page does it in the heading of the section.

---

## 8. Reproducibility

Every step of the pipeline is deterministic given the source data. To reproduce:

1. Clone the repository
2. Install dependencies: `pip install -e .`
3. Run pipeline: `python pipeline.py`
4. Compare generated artifacts in `artifacts/` to the committed versions

If artifacts differ, document the cause (typically: SCB has refreshed underlying data, or you are using a different Python version).

The repository commits both the input parquet (`data/processed/panel.parquet`) and the output artifacts so that a reviewer can verify the model independently of SCB API availability.

### 8.1 One variable is no longer reproducible from SCB

**Unemployment for 2010–2021 is reproducible from this repository, not from SCB.** SCB withdrew the AA0003X archive group in 2026 (see 12.6); the table that served those years returns HTTP 400, as does every other path into the group, and no replacement municipality-level open-unemployment series with pre-2022 history exists anywhere in the SCB API. Those 3 480 observations are served from `data/lookup/unemployment_2010_2021.csv`, a committed snapshot of the values fetched on 2026-04-24 while the archive was still live. 2022 onwards is still fetched from SCB on every run.

This is a real reduction in the reproducibility guarantee and is stated here rather than left implicit. What can still be verified independently:

* **The snapshot is the series SCB publishes, not a divergent vintage.** The overlap years 2022–2024 exist in both the snapshot-era fetch and the live table. `scripts/freeze_unemployment_snapshot.py` re-fetches them and refuses to write the snapshot if they disagree by more than 0.05 pp. At the freeze on 2026-09-07 the maximum absolute difference across all 870 overlapping kommun-years was 0.000000 pp.
* **The snapshot is a copy, not a re-derivation.** `tests/test_fetch_unemployment.py::TestSnapshotFile::test_matches_the_committed_panel_exactly` asserts the snapshot equals the committed panel row for row, so a silent change to the historical series fails the suite.

The snapshot can only be copied forward, never regenerated from source. Treat it as a source of record with the same care as the committed artifacts.

---

## 9. Interpretation Guide for Non-Econometricians

The same explanations, shorter and in Swedish, stand in the dashboard: at each chart on the first page, and on *Så räknas det*.

*Rewritten 2026-09-07 (T4.1). The previous text explained a ranking that no longer exists and a prediction that had never been scored.*

**Where does my kommun stand?**
On an index where the unweighted average of all 290 kommuner is 100. Below 100 means a smaller tax base per inhabitant than the typical kommun. SCB publishes its own index with a population-weighted denominator, which runs about 8 points lower on average and lower for every kommun; both are shown, and a number from one should never be compared with a number from the other (§7.13).

**Which way is my kommun moving?**
Förflyttning is the change in that index over five or ten years, measured in index points. It is a statement about position *relative to the other kommuner*, not about the tax base shrinking: a kommun can grow in kronor every year and still fall on the index if others grow faster. One-year movement is mostly rounding and noise, which is why it is not shown.

**Why does the ranking barely change between years?**
Because the underlying fact barely changes. The correlation between one year's ordering and the next is 0.99, and 0.93 over ten years. 98 % of the variation in relative position is *between* kommuner rather than within them over time. That stability is the most reliable thing this project can tell you, and it is why the dashboard leads with position rather than with a forecast.

**What does the decomposition tell me?**
How far your kommun sits from the average kommun, split across the variables that can be told apart between kommuner. Only two can: education share and open unemployment. Dependency ratio and population growth are in the model as controls, but between kommuner their effect cannot be distinguished from zero, so they are shown as numbers rather than bars — a bar would claim a precision that is not there (§7.14).

**Is the education bar something we can act on?**
Not directly. Education share correlates +0.81 with the tax base, and the two are close to measurements of the same underlying thing. It is a strong description of why kommuner differ; it is not a lever whose length tells you how much tax base a training programme would buy (§7.15).

**Can I trust the forecast?**
It has been scored, which the previous one never was. Over eight origin years it achieves a rank correlation of 0.31 with what actually happened five years later, beating both "guess the average" and "assume the trend continues". That is real but modest: the ordering between kommuner stays largely unpredictable, and the published interval is wide for that reason. The dashboard shows the track record permanently, so if it degrades you will see it.

**What is the panel model on *Så räknas det* for?**
A different question: within a single kommun over time, how do its structural conditions move with its tax base growth? That is worth knowing, and it cannot rank kommuner — the ranking comes from the cross-sectional model instead (§2.7).

---

## 10. References

* Anderson, J. E. (2012). *Public Finance: Principles and Policy.* (general framework for tax base analysis)
* SCB (annual). *Kommunalskatterna* statistical news series.
* SCB. *Räkenskapssammandrag för kommuner och regioner* (background on kommun finance, not used in model).
* SKR (Sveriges Kommuner och Regioner). Annual *Ekonomirapporten* (context for kommun fiscal trends).
* Wooldridge, J. M. (2010). *Econometric Analysis of Cross Section and Panel Data*, Chapter 10 (panel methods).
* `linearmodels` documentation: https://bashtage.github.io/linearmodels/

---

## 11. Pipeline Implementation Decisions

This section documents technical decisions made during the implementation of the data fetching pipeline (Tasks 1.2-1.6) that affect data quality, reliability, or reproducibility. These decisions are recorded here so that future maintainers and reviewers understand the rationale.

### 11.1 Shared infrastructure in pxweb_client

All four fetcher modules (`fetch_skattekraft`, `fetch_population`, `fetch_unemployment`, `fetch_education`) share common infrastructure centralized in `src/fetch/pxweb_client.py`:

* **Cache helpers** (`is_cache_fresh`, `save_df_cache`, `load_df_cache`): standardized 7-day cache freshness check, JSON serialization/deserialization, and type casting. Centralizing these eliminates duplicated cache logic and ensures consistent behavior across all fetchers.
* **Metadata helpers** (`get_dimension_codes`, `extract_tid_years`): shared functions for inspecting PxWeb table metadata. Avoids duplicating lookup logic in each fetcher.
* **Retry logic**: both `fetch_metadata` (GET) and `query_pxweb` (POST) retry up to 3 times with exponential back-off (1 s, 2 s, 4 s) on HTTP 429 (rate-limit) and 5xx (server error) responses. Non-retryable 4xx errors fail immediately. This ensures consistent resilience to transient SCB API issues across all operations.

### 11.2 Deferred metadata calls

The `fetch_skattekraft` module defers its metadata call (to confirm the ContentsCode) until data actually needs to be fetched from the API. When loading from cache, no network requests are made. This avoids unnecessary latency and eliminates a failure point during cached reads.

### 11.3 Population chunking uses per-year caching

The `fetch_population` module implements its own per-year query loop with per-year cache files (`data/raw/population_{year}.json`) rather than using the generic `chunk_query_by_year` function from `pxweb_client`. This is a deliberate improvement: per-year cache files enable incremental re-fetching of individual years without re-downloading the full 16-year series. The `chunk_query_by_year` function remains available in `pxweb_client` for other use cases that do not require per-year caching.

### 11.4 Unemployment metric column identification

The `fetch_unemployment` module identifies the unemployment rate metric column using the PxWeb response column position convention: PxWeb always places key/dimension columns first (matching the `key` array in the JSON data), followed by value/content columns. When a single ContentsCode is requested, the last column in the response is always the metric value. This positional approach is more reliable than the previously considered unique-ratio heuristic (`unique_ratio < 0.05`), which could misclassify high-cardinality metric columns as disaggregation dimensions.

### 11.5 Education fetcher uses NamedTuple for table configuration

The `fetch_education` module uses a `TableConfig` named tuple to bundle the 8 parameters resolved during table discovery (table URL, contents code, education dimension code and values, age dimension code and values, sex dimension code and values). This improves readability and self-documentation compared to unpacking an anonymous 8-element tuple.

### 11.6 Verification check severity

All fetcher verification checks follow a consistent severity policy:

* **Hard checks** (raise `ValueError`): missing kommuner, implausible value ranges, structural data integrity failures (e.g. Danderyd not highest skattekraft, national mean outside expected range). These indicate a data integrity problem that would corrupt downstream artifacts.
* **Soft checks** (log warning): unexpected but non-fatal observations (e.g. Stockholm not the largest kommune, unemployment mean outside the narrow 3-8 % historical range but within the wider 1-15 % plausible range). These may indicate data quality issues worth investigating but do not block the pipeline.

### 11.7 Artifacts are a published contract, not build output

`pipeline.py` runs locally, never on Streamlit Cloud, and every artifact in `artifacts/` is committed to git. The deployed dashboard therefore reads whatever artifact files are on the branch — it does not regenerate them. Three consequences that are easy to miss:

1. **Committing a changed artifact changes the live site immediately.** There is no build step between the parquet and the user.
2. **Changing an artifact's *schema* breaks the live site**, because the pages name columns literally: `app.py` reads the decomposition columns, `pages/01_Riksoversikt.py` those of the ranking and `pages/03_Metod.py` the coefficient tables. A renamed or dropped column surfaces as a crash or, worse, a silently mislabelled chart.
3. **Artifact and UI changes must therefore land together, or the artifact must be additive.** When a model change is being staged over several commits, write the new result to a *new* file (`*_cross.parquet`) and leave the existing one untouched until the UI cuts over in one deliberate change. That is how `coefficients_cross.parquet` and `decomposition_cross.parquet` came to have their own files.

The same rule applies to `data/processed/panel.parquet`: the ragged rows after 2024 are safe only because every page asks `src/provenance.py` for the year it needs. `analysis_year()` is the last year with all variables, `panel_max_year()` the last year with skattekraft.

---

## 12. SCB API Structural Changes Discovered During Implementation

This section documents the SCB PxWeb API changes encountered and adapted to during pipeline implementation. Future maintainers should consult this section first if any fetcher fails with HTTP 400 or HTTP 403 errors.

### 12.1 Value-set filter `vs:RegionKommun07EjAggr` is no longer accepted

**Symptom:** All four fetchers returned HTTP 400 on POST queries that used `"filter": "vs:RegionKommun07EjAggr"` with an empty `"values": []` list.

**Root cause:** The SCB PxWeb v1 API no longer honours the `vs:` (value-set) filter syntax for the Region dimension. The documentation still lists this filter type, but the API rejects it.

**Fix applied (all four fetchers):** At fetch time, the pipeline first calls the metadata endpoint (`GET /api/v1/...`) to retrieve all Region dimension codes. It then filters to 4-digit all-numeric codes (`len(c) == 4 and c.isdigit()`) to isolate the 290 municipality codes (county codes are 2 digits; the national total is `"00"`). The POST query then uses `"filter": "item"` with the explicit list of 290 codes. This produces identical results to the value-set filter and is robust to future value-set changes.

### 12.2 SCB STATIV AA0003 unemployment table restructure

**Symptom:** Metadata GET for the old `AA0003B/IntGr1KomKonUtb` subtable returned HTTP 400 ("table not found").

**Root cause:** SCB reorganized the STATIV unemployment tables around 2023-2024. The old subtable `AA0003B/IntGr1KomKonUtb` (and its siblings `IntGr1KomKon`, `IntGr1Kom`) were moved to an archive path `AA0003X`. A new subtable `AA0003B/IntGr1KomUtbBAS` was introduced but only covers 2022 onwards.

**Fix applied:** The `fetch_unemployment` module uses a two-table strategy:

| Year range | Table URL | Coverage |
|---|---|---|
| 2010-2021 | `AA0003X/IntGr1KomKonUtb` | 1997-2021 (archived, still accessible) |
| 2022-2024 | `AA0003B/IntGr1KomUtbBAS` | 2022-present |

Results from both sources are concatenated to form the complete series. Constants `_SNAPSHOT_LAST_YEAR = 2021` and `_LIVE_TABLE_FIRST_YEAR = 2022` control the split. The archived table referenced here was subsequently withdrawn altogether; see 12.6 for what replaced it.

**Total-code optimization:** Both tables provide total-aggregate codes (`BakgrVar='TOT'`, `Kön='1+2'`, `UtbNiv='000'`). The pipeline selects these codes directly, reducing each POST to 290 x 1 x 1 x 1 x n_years cells (well within SCB's ~150 000-cell limit). This also avoids the unweighted-mean approximation described previously in 7.9.

### 12.3 SCB UF0506 education table renamed

**Symptom:** Metadata GET for candidate URLs `UF0506B/Utbildning4`, `UF0506B/Utbildning3`, and `UF0506B/Utbildning4C` all returned HTTP 400.

**Root cause:** SCB consolidated the UF0506 education disaggregation tables. The active subtable is now `UF0506B/Utbildning` (covering 1985-2024). A backup candidate `UF0506B/UtbBefRegionR` is tried if the primary fails.

**Fix applied:** Updated `_CANDIDATE_URLS` in `fetch_education.py` to the current table names.

### 12.4 Education fetcher: per-sex-year chunking to stay within cell limit

**Symptom:** POST queries to `UF0506B/Utbildning` returned HTTP 403 (cell limit exceeded).

**Root cause:** The new education table disaggregates by Kön (sex) using only individual codes `'1'` and `'2'` (no `'1+2'` total). With 290 municipalities x 40 age codes x 8 education levels x 2 sex codes = 185 600 cells per year, the SCB limit of ~150 000 cells is exceeded.

**Fix applied:** The pipeline detects this condition (`len(sex_codes) > 1 and '1+2' not in sex_codes and len(age_codes) > 5`) and switches to `_fetch_chunked_by_sex_year`: one POST per (year, sex) combination. Each POST covers 290 x 40 x 8 x 1 = 92 800 cells, well within the limit. The two sex-specific frames are concatenated before aggregation. The `edu_share` variable (share with tertiary education, SUN codes 6+7) is computed after aggregating across sex, yielding the correct population-level share.

### 12.5 2009 skattekraft baseline required for 2010 growth computation

**Background:** The `tax_base_growth_pct` variable for year *t* is computed as `(skattekraft_t / skattekraft_{t-1} - 1) x 100`. The first year in the analysis window is 2010, so 2009 values are needed as the lag baseline.

**Fix applied:** `build_panel.py` fetches skattekraft from 2009 (constant `_FETCH_YEARS_SKATTEKRAFT`). After computing growth rates, the 2009 rows are dropped (`df >= _PANEL_START_YEAR`). The skattekraft cache therefore begins in 2009 while the panel begins in 2010. The same logic applies to population: `_FETCH_YEARS_POPULATION` includes 2009 for the population growth computation.

### 12.6 SCB withdrew the AA0003X archive group entirely

**Symptom:** `GET .../AA/AA0003/AA0003X/IntGr1KomKonUtb` returns HTTP 400. So does the group URL `.../AA/AA0003/AA0003X` itself, and so do the sibling tables `IntGr1KomKon` and `IntGr1Kom`. The group is still *listed* in the `AA0003` directory response as "Äldre tabeller som inte uppdateras", but every path into it is unreachable.

**Root cause:** SCB retired the archive rather than the single table. Unlike 12.2, 12.3 and 12.4 — which were renames and reorganisations, recoverable by pointing the fetcher at the new URL — this is a withdrawal. Verified on 2026-09-06 and re-verified 2026-09-07.

**Impact:** Open unemployment for 2010–2021 (3 480 kommun-year observations) cannot be fetched from SCB by any route. Searched and ruled out: `AA0003B` (labour market, `Tid` = 2022–2024 only), `AA0003E` (demography), `AA0003H` (education), `AM0207` RAMS (municipal series end 2018/2021), and `AM0210D` BAS (kommun-level but 2020–2024 only, and a different unemployment definition).

**Fix applied:** Option A (see 13.1). `fetch_unemployment` now reads 2010–2021 from the committed snapshot `data/lookup/unemployment_2010_2021.csv` and 2022 onwards from the live `AA0003B/IntGr1KomUtbBAS`. The dead `_PRIMARY_TABLE_URL` constant was removed so no code path can request the withdrawn archive. See 8.1 for the reproducibility consequence and 13.1 for the decision record.

**Considered and rejected (unemployment):** re-sourcing the full history from Kolada or Arbetsförmedlingen. Both are live and carry a 2010-onwards municipal series, and both rank kommuner almost identically to the SCB series (Spearman +0.926 and +0.952 against our 2024 values), but neither matches its *level*: Kolada `N03937` runs 3.65x below our series, `N01720` 0.72x above. The gap is definitional, not an error in either series — ours is a **flow** measure (registered as openly unemployed at any point during the year, over population 20-64; see KRI §3), while `N03937` is a stock-like annual average over population 18-65, itself carrying an 18-64 → 18-65 age-band change at 2023. Splicing either onto 2010–2021 would put a step change at the 2021/2022 seam, inside the within-kommun time variation the FE model reads as signal — a series break disguised as continuity, which is worse than a documented snapshot. High rank agreement means these remain viable *fallbacks* if SCB withdraws more; it does not make them drop-in replacements.

### 12.7 SCB split the population table at 2024/2025

**Symptom:** `BE0101A/BefolkningNy` metadata still resolves, but its `Tid` dimension stops at 2024 (last updated 2025-02-21) even though SCB published 2025 population in February 2026. Nothing errors — the fetcher would simply have returned a series one year shorter than available and the panel would have looked complete.

**Root cause:** SCB froze the long historical table and published 2025 in a *new parallel table*, `BE0101A/BefolkningCKM` ("Folkmängden efter region, civilstånd, ålder och kön. År 2025"). The same pattern appears across BE0101A: `FolkmangdDecCKM`, `BefolkManadCKM`, `BefolkningR1860NCKM`. This is the fifth structural change this project has absorbed, and the first that fails *silently* rather than with an HTTP error.

**Three incompatibilities between the two tables**, each of which would corrupt the panel quietly rather than loudly:

| | BefolkningNy (≤2024) | BefolkningCKM (2025) |
|---|---|---|
| ContentsCode for Folkmängd | `BE0101N1` | `000007ME` |
| `Civilstand` | eliminates (auto-summed) | does **not** eliminate |
| Open-ended age code | `100+` | `100+1` |

The sibling ContentsCode in both tables is Folkökning (population *change*, not level), so a positional or first-code guess would have silently substituted the wrong metric. Because `Civilstand` no longer eliminates, omitting it returns one row per civil status — inflating every count — and the extra response column would otherwise have been read as the value column.

**Fix applied:** `fetch_population` now probes candidate tables and routes each requested year to whichever table's `Tid` declares it, so a future split needs a new candidate URL rather than new year logic. Every table-specific detail is resolved from that table's own metadata: `_contents_code` matches on the valueText "Folkmängd", `_age_codes` picks whichever open-ended code exists, and `_build_year_query` pins `Civilstand` to its total only when the dimension does not eliminate. `_aggregate_to_age_groups` drops `Civilstand` explicitly.

**Validated:** the 2025 fetch returns 290 kommuner and a national population of 10 605 366, against 10 587 710 for 2024 — a plausible +0.17 %. Age-group totals and per-kommun year-over-year changes are all in range.

> **A fourth incompatibility, found 2026-09-07 by a live review and not caught by the validation above.** That validation compared 2025 against 2024 and asked whether the change was plausible. It never compared 2025 against **SCB's own published total for 2025**, which is what would have caught this. See §12.8.

---

### 12.8 BefolkningCKM's cells are disclosure-protected; its parts no longer sum to its totals

*Found 2026-09-07 during a live review of Phase 0.*

**Symptom:** the project's 2025 population is **10 605 366**. SCB's published total for the same 290 kommuner (`Alder=TotSA`, `Kon=TotSa`, `Civilstand=SC`) is **10 605 520** — 154 people more. The discrepancy is not national rounding: 286 of 290 kommuner differ, in **both directions**, and it is proportionally worst in the smallest kommuner.

| | shortfall as % of published |
|---|---|
| Överkalix (3 183 inhabitants) | **+1.005 %** |
| Hällefors | +0.654 % |
| median kommun | 0.000 % |
| most over-counted kommun | −0.723 % |

**Root cause:** `BefolkningCKM` applies cell-level disclosure protection that `BefolkningNy` did not. Its marginal totals exceed the sum of the categories beneath them in *every* dimension — for Stockholm 2025, `Kon=TotSa` exceeds män+kvinnor by 7, `Alder=TotSA` exceeds the sum of single years by 2, and `Civilstand=SC` exceeds the four statuses by 4. Because `fetch_population` builds each kommun's population by summing roughly 200 cells (101 single-year ages × 2 sexes), it accumulates that perturbation. Reading the same year at 5-year bands gives a third answer again, differing from the single-age sum by up to 90 people.

For 2024 and earlier this cannot happen: a live re-fetch of `BefolkningNy` confirms the sum of single ages equals the published `Alder='tot'` aggregate **exactly**, for all 290 kommuner (max abs diff 0.0000).

**Consequences, measured:**

* `population` 2025 — off by up to ±1 % in the smallest kommuner.
* `population_growth_pct` 2025 — biased by that same amount. At Överkalix that is **1.005 pp against a variable whose SD is 1.013**: one full standard deviation.
* `dependency_ratio` 2025 — the perturbation partly cancels between numerator and denominator, but not fully: against a 5-year-band computation it differs by up to 0.036 (median 0.0015) on a variable whose SD is 0.101, so ~0.35 SD at worst, again in the smallest kommuner.
* **No model result is affected today.** `complete_case_max_year` is 2024, so 2025 enters no specification: not the FE panel, not the 2024 cross-section, not the decomposition. Relative position and drift come from skattekraft alone and are untouched.

**Fixed 2026-09-07**, in the same day's work that found it. Three changes:

1. **`population` comes from the publisher.** `fetch_population_total` requests each table's own all-ages aggregate — `Alder=TotSA, Kon=TotSa, Civilstand=SC` for CKM, `Alder='tot'` summed over both sexes for `BefolkningNy`, which has no sex total. The figure is exact by construction instead of assembled here.
2. **Age groups use 5-year bands where the table offers them.** That cuts the cells summed per kommun from ~202 to 21 and the worst-kommun residual from 1.005 % to 0.447 %. `BefolkningNy` offers no bands and needs none. Bands are all-or-nothing — a partial set would leave a hole — and `_age_code_to_group` **raises** on any band spanning 20 or 65, because a 10-year band such as `60-69` would put 65-69 year-olds into the working-age denominator and quietly deflate every dependency ratio.
3. **`_verify_against_published_totals` runs on every fetch**, comparing the summed groups against the published total and raising above 1.5 % for any kommun or 0.05 % nationally (§6.2). Per §11.6 this is a hard check.

Measured on the rebuilt panel: the national 2025 population is now **10 605 520**, matching SCB exactly; Överkalix reads 3 183 and −0.5623 %. The published-total check reports 0.0000 % for every year 2009–2024 and 0.0015 % nationally with a 0.4662 % worst kommun for 2025. 290 rows changed, all in 2025; every other panel value is unchanged and all eight artifacts are byte-identical.

**One hazard the fix introduced, and guarded.** Changing the age codes changes what a cached raw response contains while leaving it *fresh* by age. `_cache_matches_query` now compares a cache's age codes against the codes the current query would request and refetches on a mismatch — the same guard `_cache_shortfall` provides for skattekraft.

---

## 13. Decision Record

Departures from the original specification that a reader needs in order to
trust the numbers. This section absorbed `DEVIATIONS.md` when that file was
removed on 2026-09-09; the API changes it also logged are in 12, and the model
results that surprised us are in 7.

### 13.1 Unemployment 2010-2021 is served from a committed snapshot

**Specified:** every variable fetched from SCB on each run, so the panel is
reproducible from source by anyone who clones the repository.

**What happened:** SCB withdrew the whole `AA0003X` archive group (12.6). Open
unemployment for 2010-2021, 3 480 kommun-year observations, is not obtainable
from SCB by any route. `AA0003E`, `AA0003H`, `AM0207` (RAMS) and `AM0210D`
(BAS) were each checked and ruled out.

| | Option | Consequence |
|---|---|---|
| **A** *(chosen)* | Snapshot 2010-2021 from the committed panel, fetch 2022+ live | Panel intact; reproducibility becomes "from repo" for one variable |
| B | Truncate the panel to 2022+ | Tested: 80 % of observations lost, 3 years remain, no 5-year drift windows at all |
| C/E | Re-source from Arbetsförmedlingen or Kolada | Tested: ranks agree (Spearman +0.93 / +0.95) but levels differ by 3.65x and 0.72x, putting a step change at the 2021/2022 seam |
| D | Drop unemployment entirely | Loses the second-strongest variable |

Option A also preserves the audit baseline: C or E would have changed every
historical unemployment value at the same moment the specification changed,
making the before/after comparison uninterpretable. See 8.1 for the
reproducibility consequence.

### 13.2 The panel is ragged, not balanced

**Specified:** a balanced 290 x 15 = 4 350 panel, every variable populated in
every cell.

**What happened:** the four sources stopped sharing an end year. Skattekraft
reaches 2027, population and education 2025, unemployment 2024. Holding the
panel balanced would mean truncating everything to 2024 and discarding the
newest skattekraft.

**Resolution:** anchored on skattekraft and left ragged, 290 x 18 = 5 220 rows,
with shorter sources null where they do not reach. All 290 kommuner appear in
every year; the raggedness is across variables only. The estimation sample is
unchanged, because `PanelOLS` drops incomplete cases and still fits on
2010-2024. See 2.3.1 and `src/provenance.py`.

### 13.3 Population is read from SCB's published total

Summing single-year age cells disagreed with SCB's own published total. The
pipeline now reads the published total directly; the national 2025 figure
matches SCB exactly at 10 605 520. See 12.8.

### 13.4 The locked empirical model was deliberately unlocked

**Specified:** PRD 5 declared the model locked — a two-way FE panel regression
producing a vulnerability score, a quintile risk class and a one-year growth
forecast, not to be renegotiated during implementation.

**What forced the change:** an audit on 2026-09-04 scored the shipped forecast
against outcomes SCB had by then published.

| Metric | Result |
|---|---|
| Pearson r, predicted vs realised 2025 growth | **+0.016** |
| RMSE | 1.512 pp against 0.974 pp for guessing the national mean |
| Predicted dispersion | 0.33 pp against a realised 0.98 pp |
| Realised growth by risk class | låg 4.74 %, medel 4.52 %, hög 4.68 % — unseparated and non-monotone |

The forecast lost to the naive benchmark by 55 %, and the risk classes did not
order kommuner by what happened. Reproduced three times through independent
code paths agreeing to four decimal places, so this was a property of the
model, not of the measurement.

**The diagnosis was an estimand mismatch, not a bug.** The model was correctly
estimated; it answered a different question from the one the dashboard asked.
**98 % of the variation in relative position is between kommuner**, and
entity fixed effects absorb exactly that variation, so a two-way FE
specification was structurally incapable of ranking kommuner however well it
was fitted. Year-demeaned persistence of the growth rate is about -0.05, so the
one-year target was not recoverable either.

**Resolution, four changes each with its own evidence:**

1. **A descriptive spine that needs no model.** Relative position and drift
   over 1, 3, 5 and 10 years from skattekraft alone. Rank stability 0.99 at one
   year and 0.93 at ten — the most reliable thing the project can say, and it
   was absent from the dashboard entirely.
2. **A cross-sectional estimator for the ranking.** Same four variables, no
   entity effects, R2 = 0.692-0.722 across 2021-2024. Two of the four are not
   separately identified between kommuner and are reported as controls rather
   than drawn as bars; the judgement is a boolean in the artifact, not a rule
   someone has to remember.
3. **The FE model kept, demoted and relabelled.** It answers "within a kommun
   over time", under its own heading, with an explicit statement that it cannot
   rank kommuner. Its lagged specification is now primary.
4. **The forecast rebuilt on terms that make the failure hard to repeat.**
   Five-year drift rather than one-year growth; a rolling-origin backtest
   written *before* the forecaster; two mandatory benchmarks; intervals from the
   backtest's own errors; and a gate in code that writes nothing when
   out-of-sample Spearman falls below 0.25. Measured **+0.312** over eight
   origins with the 2027 figures (+0.329 over seven when it was built), beating
   both benchmarks, intervals calibrated at 82 % against a nominal 80 %.

**Two thresholds in the remediation plan itself proved arithmetically
impossible** and were corrected in place rather than quietly met: T2.2's "mean
|residual| < 40 % of the gap", unreachable given the R2 it was derived from,
and T3.2's "predicted dispersion within 30 % of realised", which requires
r >= 0.70 while the same definition of done asks only for rho > 0.25. Both were
replaced with criteria testing the same intent: residual *variance* share, and
interval *coverage*.

### 13.5 What was removed, and when

The retired model was deleted from the repository on 2026-09-09 once nothing
read it: `src/model/predict.py`, `src/model/decompose.py`, the artifacts
`predictions.parquet`, `ranking.parquet` and `decomposition.parquet`, their
tests, and `scripts/freeze_audit_baseline.py`. `docs/TASKS.md` and
`docs/REVIEW_2026-04-24.md` went with them: both described a codebase that no
longer exists in any part.

`tests/fixtures/audit_baseline_2026-09-04.json` is deliberately **kept**.
`tests/test_copy_matches_artifacts.py` checks the dashboard's account of what
the retired forecast scored against those frozen numbers, so the claim the app
makes about its own history cannot drift from the record.

### 13.6 The first page is the kommun page, and there is one index

*Added 2026-12-29.*

**What changed.** The dashboard opens on a kommun instead of on the method. `app.py` is the kommun page, *Din kommun*. The old start page became `pages/03_Metod.py`, *Så räknas det*. `pages/02_Kommunjamforelse.py` only forwards old addresses to the first page. *Riksöversikt* keeps its place and its content. The sidebar is gone, and its filter stands on the page it filters.

**Why.** Most visitors have one question, where their own kommun stands. The old order answered it on the third page.

**One index.** The model, the decomposition, the ranking, the map and the first page all use `relative_position` (§4.1, §7.13). SCB's index is shown for comparison and is used in no model.

---

## 14. Age and skattekraft

*Added 2026-12-29.*

**Question.** It is often said that an ageing population erodes the tax base. The dashboard tests how far the published figures support that, and says so where they do not.

**Data.** Both tables are fetched by `src/fetch/fetch_age.py`.

| Table | Used for | Years |
|---|---|---|
| `BE0401A/BefProgRegFakN` | Population by kommun and single year of age. The first year is observed, later years are SCB's projection | 2024 and 2040 |
| `HE0110A/SamForvInk1` | Mean earned income by age band, whole country | 2024 |

**Method** (`src/model/age.py`, artifacts `age.parquet` and `age_summary.json`).

1. *The raw link.* Relative position 2024 regressed on the share aged 65 and over. OLS with HC3 standard errors, effect per standard deviation.
2. *The adjusted link.* The same with education share, unemployment and population growth added.
3. *The composition effect.* Income by age is held at its 2024 level and only the age structure moves to 2040. Children below 16 have no income.

**Result.**

| | Effect, index points per SD | 95 % CI |
|---|---|---|
| Share aged 65+, alone | −6.8 | −8.4 to −5.2 |
| Share aged 65+, adjusted | −1.0 | −2.7 to +0.7 |

The raw link is clear. The adjusted one cannot be told from zero, which agrees with what the headline model says about the dependency ratio. The composition effect is +2.8 % to 2040: older people have 77 % of the income of those aged 20 to 64, children have none, and there will be fewer children. The dependency ratio moves only from 0.77 to 0.78. The change that is large is the number aged 80 and over, +40 %, against +3.5 % for ages 20 to 64. In 173 of 290 kommuner the group aged 20 to 64 shrinks.

**What this does not show.**

* *Taxable income.* The income is before deductions. Older people have a raised basic deduction, so the real composition effect is smaller than +2.8 %. How much smaller has not been calculated.
* *Later retirement.* A higher pension age would raise income at 65 and over. Holding income by age fixed ignores that.
* *Municipal finances.* Income equalisation guarantees 115 % of the average tax base, and cost equalisation has a component for elderly care (SCB, *Beskrivning av kommunalekonomisk utjämning*, OE0115). Neither is part of skattekraft, and neither is modelled here.
* *Cause.* Both regressions describe differences between kommuner in one year. They do not say what happens in a kommun that grows older.
* *Certainty of the projection.* It extends current patterns. Small kommuner are the least certain.

**Kept apart on purpose.** The variables of the headline model were not changed. Replacing the dependency ratio by the share aged 65 and over changes nothing that could be attributed, and would break the comparison with earlier versions.

**Claims that were tried and left out.** Pension as a share of final salary, political measures and staffing needs. They come from other sources than this panel and would have to be kept up to date by hand.

---

**End of METHODOLOGY.md**
