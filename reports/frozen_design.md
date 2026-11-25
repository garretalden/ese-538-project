# Frozen design for final test evaluation

Declared 2026-11-25, before any 2021–2025 test-period forecast was generated or scored. All selection evidence below comes from the 2016–2020 validation period only (`run.json`: `final_test_evaluated: false`).

## Changes since the early paper draft (2026-11-16)

1. **Penalty grid extended** from {0.1, 1, 10, 100} to {0, 0.01, 0.1, 1, 10, 100}. A penalty of 0 is unpenalized least squares.
   - *Reason:* every model previously selected 0.1, the grid's lower boundary.
2. **Recursive penalty selected per horizon.** The draft chose one recursive penalty by the mean validation MAE at 5 and 20 sessions. Recursive ridge now selects its penalty separately at 5, 10 and 20 sessions, using the validation MAE of the one-session model rolled out to that horizon. Every recursive forecast still iterates a one-session model; only its penalty may differ by horizon.
   - *Reason:* both strategies now get identical tuning effort (six candidates, each selected by own-horizon validation MAE). This answers the reviewer's point that the earlier rule left 10 sessions out of selection.

Exact ties still go to the larger penalty. All other settings are unchanged: data snapshot, calendar and eligibility rules, the 20-close input window, training-only standardization, common origins, and the bootstrap settings (2,000 replicates, seed 538, block lengths 20/40/60).

## Selected settings (validation)

| Strategy | 5 sessions | 10 sessions | 20 sessions |
| --- | ---: | ---: | ---: |
| Recursive ridge (one-session model) | 0 | 0 | 1 |
| Direct ridge | 0 | 0 | 0 |

Validation MAE moves by less than 0.0002 VIX points across penalties of 1 or less. The smallest eigenvalue of the standardized training XᵀX is about 57 (n = 6,429), so these penalties shrink every direction by under 2%: the fits are effectively ordinary least squares. Selecting among small penalties is therefore immaterial to the conclusions.

`ridge_validation/recursive_selection_sensitivity.csv` compares three recursive selection rules on validation:
- per-horizon (primary);
- mean of 5 and 20 sessions (early-draft rule);
- mean of 5, 10 and 20 sessions (reviewer's suggestion).

The rules differ only at 20 sessions (penalty 1 vs. 0), by 0.00002 VIX points.

## Declared deviation from the proposal

**Final decision (2026-11-25): the lag count is fixed at 20 closes, including the origin close, for all remaining work.** The proposal's validation-based lag search will not be run, and no lag count will be compared or selected on validation or test data.

Rationale. The fitted training coefficients concentrate on recent closes. Converted to VIX units, the origin close carries 0.60–0.88 of the weight and lags 2–5 another 0.08–0.22, while lags 6–20 together carry at most 0.12. A longer window is therefore unlikely to add information, and a shorter one would barely change the fits. The fixed window also keeps both strategies on identical inputs and saves tuning effort for the penalty and the test evaluation.

Conclusions apply to ridge strategies with a 20-close input window. A shorter window could make the one-session model more misspecified, which is where direct forecasting is expected to gain; this is stated as a limitation, not tested.

## Calendar policy for the test period

Observations dated on days when both the CBOE_Index_Options and NYSE calendars are closed are **dropped**: they are not sessions, are never used as inputs or targets, and do not count toward horizons. The data audit found 27 such rows in the test period, all exchange holidays from 2022-05-30 through 2025-11-27 plus the 2025-01-09 national day of mourning. The same rule already dropped the single training-period case (2004-06-11) and applies unchanged. Why Cboe began publishing values on exchange holidays has not been verified. The paper's calendar audit table will report these rows.

## Prespecified reporting breakdowns

The pooled test MAE over all common origins remains the primary result. The breakdowns below are reported for every method and horizon on the same origins and forecasts. They are descriptive: they are not used to select, refit or rank models, and no other subgroups will be added after test scoring.

1. **Yearly.** MAE and pairwise MAE differences (direct − recursive, direct − persistence, recursive − persistence) by **target-date year**, 2021–2025.
2. **Regime.** Each origin is labeled **high** if its origin close is ≥ **24.562** and **normal** otherwise. The threshold is the 80th percentile (linear interpolation) of CLOSE over all 6,550 training-period rows, 1990-01-02 to 2015-12-31. It uses only training data, stays fixed for validation and test, and depends only on information available at the origin. For each regime, report the number of origins, MAE, pairwise MAE differences and mean signed error (prediction − actual) in VIX points.

High-regime origins cluster in a few volatility episodes, so the breakdowns describe heterogeneity rather than support formal inference:
- **Yearly differences** get descriptive 95% intervals from the same paired moving-block bootstrap (block length 20, 2,000 replicates, seed 538), with blocks resampled within each year's origins.
- **Regime results** are point estimates only. High-regime origins are non-contiguous and come from too few episodes for meaningful block resampling.

The same breakdowns will also be reported for validation, for comparison.

## Final test procedure (to be run once)

1. Refit each selected model on training plus validation, using only labels dated on or before 2020-12-31. Refit the scalers on the same examples.
2. Hold coefficients and scalers fixed throughout 2021–2025. Update input windows only with observed closes.
3. Score all methods on the common 2021–2025 test origins under the same eligibility rules. Do not reselect penalties.
4. Report paired moving-block intervals using the same seed and block lengths.
5. Report the prespecified yearly and regime breakdowns above.
