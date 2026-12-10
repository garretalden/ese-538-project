# Frozen design for final test evaluation

The design was frozen on 2026-11-25, before any 2021–2025 test forecast was generated or scored. All model-selection evidence comes from 2016–2020 validation. The sections below record the design used for the current paper and the status of the additional analyses discussed before test scoring.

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

`ridge_validation/recursive_selection_sensitivity.csv` compares three recursive selection rules on validation:

- Per-horizon (primary).
- Mean of 5 and 20 sessions (early-draft rule).
- Mean of 5, 10 and 20 sessions (reviewer's suggestion).

The rules differ only at 20 sessions (penalty 1 vs. 0), by 0.00002 VIX points.

## Declared deviation from the proposal

**Final decision (2026-11-25).** Both ridge strategies use 20 closes, including the origin close. The proposal's validation-based lag search was dropped before final scoring. The comparison and its conclusions apply to this fixed window.

## Calendar policy for the test period

The study drops observations dated on joint closures of the CBOE_Index_Options and NYSE calendars and omits those dates from the session timeline. The data audit found 27 such rows in the test period across exchange holidays from 2022-05-30 through 2025-11-27 and the 2025-01-09 national day of mourning. The same rule dropped the single training-period case (2004-06-11). The paper's calendar table reports the counts and gives examples. The reason for the source rows on exchange holidays remains unverified.

## Results reported in the current paper

Pooled test MAE and paired differences over all common origins are the primary results. The paper also reports test MAE by **target-date year**, 2021–2025, for every method and horizon alongside the pooled values. The yearly rows describe variation in the same saved forecasts.

## Final test procedure

1. Refit each selected model on training plus validation, using only labels dated on or before 2020-12-31. Refit the scalers on the same examples.
2. Hold coefficients and scalers fixed throughout 2021–2025. Update input windows only with observed closes.
3. Score all methods on the common 2021–2025 test origins under the same eligibility rules. Do not reselect penalties.
4. Report paired moving-block intervals using the same seed and block lengths.
5. Report the pooled test results and the descriptive yearly MAEs.

The frozen scoring run, fitted parameters, and predictions are in [final_test/](final_test/). The paired intervals and block-length sensitivity are in [test_uncertainty/](test_uncertainty/).

## Possible additions to the paper

### Volatility regimes

Before test scoring, the plan specified a regime breakdown for validation and test. An origin is **high** if its observed closing VIX is at least **24.562** and **normal** otherwise. The fixed cutoff is the 80th percentile of CLOSE, calculated by linear interpolation over the 6,550 training-period rows from 1990-01-02 through 2015-12-31. For each regime and horizon, the plan specified origin counts, MAE, pairwise MAE differences, and mean signed error (prediction − actual), with all errors measured in VIX points. The plan called for point estimates because high-volatility origins cluster in a few episodes.

The [regime breakdown](analysis_outputs/volatility_regimes.csv) was completed after inspection of the pooled test results and is exploratory. It applies the prespecified cutoff and metrics to the saved forecasts. Validation has 1,046 normal and 194 high origins. Test has 1,042 normal and 194 high origins, of which 137 high origins occurred in 2022.

### More detail on yearly results

The [yearly test CSV](analysis_outputs/test_mae_by_year.csv) already contains the three pairwise MAE differences and descriptive 95% intervals omitted from the paper's yearly table. Its intervals use paired 20-origin blocks sampled within each target year's origins, with 2,000 replicates and seed 538. The original plan also called for a matching yearly validation breakdown, which remains pending.

### Supporting notes on penalties and lag count

During validation, MAE changed by less than 0.0002 VIX points across penalties of 1 or less. The smallest eigenvalue of the standardized training XᵀX was about 57 (n = 6,429), so these penalties shrink each coefficient direction by less than 2%.

The original rationale for fixing 20 closes was to give both strategies the same inputs and focus tuning on the penalties. In the training fits, the original coefficient check put the origin-close coefficient at 0.60–0.88 in VIX units, with another 0.08–0.22 for lags 2–5 and at most 0.12 for lags 6–20 combined. This concentration motivated the choice. The effect of a shorter or longer window was left untested.

The pre-test plan limited subgroup reporting to year and regime. These descriptive breakdowns use the saved forecasts and leave the frozen fits and pooled comparison in place.
