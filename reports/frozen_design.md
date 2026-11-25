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

The lag count stays fixed at 20 closes, including the origin close. The proposal's validation-based lag search was not carried out. Conclusions therefore apply to ridge strategies with a 20-close input window.

## Final test procedure (to be run once)

1. Refit each selected model on training plus validation, using only labels dated on or before 2020-12-31. Refit the scalers on the same examples.
2. Hold coefficients and scalers fixed throughout 2021–2025. Update input windows only with observed closes.
3. Score all methods on the common 2021–2025 test origins under the same eligibility rules. Do not reselect penalties.
4. Report paired moving-block intervals using the same seed and block lengths.
