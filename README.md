# VIX forecasting — ESE 538

Compare persistence, recursive ridge, and direct ridge at 5-, 10-, and 20-trading-session horizons. Train on 1990–2015, select penalties on 2016–2020, and use 2021–2025 for the final test. Exclude 2026.

## Setup

Use Python 3.12 (the recorded run used 3.12.7). From this directory:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-modeling.txt
```

The modeling requirements also cover the audit and evaluation scripts. Dependencies are pinned; a fresh-environment reproduction has not yet been verified.

## Data access

Obtain the daily VIX historical CSV from [Cboe](https://www.cboe.com/tradable-products/vix/vix-historical-data/) and save it as `data/VIX_History.csv`. Required columns: DATE, OPEN, HIGH, LOW, CLOSE.

The recorded snapshot was downloaded October 16, 2026, and spans January 2, 1990–October 16, 2026. A current download may contain additions or revisions; check the checksum recorded by the audit. Raw data are excluded from Git.

## Reproduce

Run in order:

```sh
.venv/bin/python scripts/audit_vix.py
.venv/bin/python scripts/check_evaluation.py
.venv/bin/python scripts/train_ridge.py
.venv/bin/python scripts/plot_validation_errors.py
.venv/bin/python scripts/bootstrap_validation.py
.venv/bin/python -m unittest discover -s scripts -p 'test_*.py' -v
```

Run the held-out comparison as a separate step with the frozen source and saved evaluation and validation records:

```sh
.venv/bin/python scripts/score_final_test.py
```

The script checks the source checksum, calendar version, frozen penalties, and held-out dates. It refits the models and their scalers using labels through December 31, 2020, then scores each test origin with the fixed fits.

Audit the saved test outputs after scoring:

```sh
.venv/bin/python scripts/audit_final_test.py
```

The audit independently rebuilds the mature refit samples, recomputes the scalers and ridge coefficients, and replays every exported prediction from its saved parameters and origin closes. It checks the exact target date for each horizon and requires targets to fall within 2021–2025.

Bootstrap the saved test forecasts at block lengths 20, 40, and 60:

```sh
.venv/bin/python scripts/bootstrap_validation.py --final-test
```

Summarize validation and test errors by the observed VIX close at the forecast origin:

```sh
.venv/bin/python scripts/summarize_volatility_regimes.py
```

The script writes `reports/analysis_outputs/volatility_regimes.csv` from the saved forecasts and the checksum-matched Cboe snapshot. It verifies the frozen training cutoff and reconciles the subgroup MAEs with the pooled results.

## Outputs and interpretation

- `reports/data_audit/`: report, quality issues, and calendar comparisons.
- `reports/evaluation_design/`: timing example, label maturity, and eligible/excluded origins.
- `reports/ridge_validation/`: MAE report, candidate scores, predictions, plot, recursive trace, and fitted parameters/version metadata.
- `reports/validation_uncertainty/`: paired bootstrap intervals and block-length sensitivity.
- `reports/frozen_design.md`: settings frozen before final test scoring, including changes since the early draft.
- `reports/final_test/`: dated predictions, pooled test MAE in VIX points, and refit parameters and provenance.
- `reports/test_uncertainty/`: pooled paired test intervals and block-length sensitivity.

Scripts regenerate reports and evidence; saved `verification.txt` files document prior test runs and are not automatically refreshed by these commands. Calendar exclusions follow the documented chosen policy. Validation scores informed penalty selection; they are not final-test estimates. `archive/` preserves earlier feasibility work and is unnecessary for reproduction.
