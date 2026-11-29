# Figure and table captions

## Test MAE by forecast horizon

`test_mae_by_horizon.pdf` is a vector figure ready to include in the report.

**Caption.** Mean absolute error (MAE) in VIX points for persistence, recursive ridge, and direct ridge at 5, 10, and 20 trading sessions on the 2021–2025 test set. Each method and horizon uses the same 1,236 forecast origins. Whiskers show 95% percentile intervals from a paired moving-block bootstrap with 20-origin blocks and 2,000 replicates. Markers are slightly offset horizontally for legibility. Errors increase with the horizon, and both ridge strategies have lower MAE than persistence at each horizon.

## Pooled test MAE and pairwise differences

`test_mae_and_differences.csv` contains the three MAEs and three pairwise differences at each horizon. For a compact report table, use one row per method or comparison and one column per horizon. Report each estimate with its interval in brackets and keep three decimal places.

**Caption.** Pooled 2021–2025 test MAE and paired MAE differences in VIX points on 1,236 common origins. Differences subtract the second method from the first. Negative values favor the first method. The 95% percentile intervals use 20-origin moving blocks, 2,000 replicates, and seed 538. At block lengths 20, 40, and 60, all ridge-versus-persistence intervals fall below zero and all direct-versus-recursive intervals span zero. Full-precision sensitivity results are in `../test_uncertainty/intervals.csv`.

## Test MAE by target year

`test_mae_by_year.csv` puts the pooled rows first, followed by one row per year and horizon. Use the three MAE columns for a compact display. Pairwise differences and their interval endpoints are included for a fuller table.

**Caption.** Annual and pooled test MAE and pairwise MAE differences in VIX points. Annual rows group forecasts by the year of the target close, so the same origin can contribute to different years at different horizons. Within each year and horizon, all methods use the same origins. The descriptive 95% intervals for differences use paired 20-origin blocks sampled within the corresponding target year, with 2,000 replicates and seed 538. The pooled rows use all 1,236 origins at each horizon. Test MAE varies by year, with the largest 20-session errors for all three methods in 2022.

## Calendar audit and origin eligibility

`calendar_audit.csv` gives the counts. `calendar_exception_dates.csv` gives the dated evidence, including each of the 27 joint-closure rows in 2022–2025. Blank origin counts for historical training rows indicate that the evaluation-origin tally applies only to validation and test.

**Caption.** Missing and disputed sessions, rows recorded on joint calendar closures, and forecast-origin eligibility. The session timeline is the union of the Cboe Index Options and NYSE calendars. Eligible evaluation windows require agreement and an observed VIX close throughout the 20-close input window and through the 20-session target. Evaluation counts are grouped by origin year. Each period includes the previous December 31 forecast origin as a separate boundary row. Twenty candidate origins at the end of each evaluation period were excluded because their 20-session targets would lie beyond the period. No evaluation windows were excluded for missing or disputed sessions. This left 1,240 validation and 1,236 test origins.

**Calendar examples.** Both calendars expected a session on 1991-03-01, but the source has no row. The calendars disagree on 2001-09-11 through 2001-09-14. The frozen policy drops the observed 2004-06-11 joint-closure row and all 27 such test-period rows, including Memorial Day on 2022-05-30 and the national day of mourning on 2025-01-09. Joint-closure dates are omitted from horizon counts. Those rows therefore do not create missing-session windows.

## Source files

- Pooled statistics and the figure use `../test_uncertainty/intervals.csv`.
- Annual results use the frozen `../final_test/predictions.csv`.
- Calendar classifications come from `../data_audit/calendar_audit.csv`. Origin counts come from `../evaluation_design/eligible_origins.csv` and `../evaluation_design/excluded_origins.csv`.
