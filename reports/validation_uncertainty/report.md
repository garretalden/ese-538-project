# Validation uncertainty

Paired moving-block bootstrap of saved, validation-selected forecasts; 2,000 replicates, seed 538. Blocks are sampled within consecutive eligible union-calendar sessions and never cross excluded gaps. The same sampled origins are used for every method and horizon. Intervals are 95% percentile intervals in VIX points.

Differences are first strategy minus second, so negative values favor the first strategy. These intervals condition on the selected models and do not account for model selection; they are not independent final-test evidence.

| Block | Horizon | Estimate | MAE or difference | 95% interval |
| ---: | ---: | --- | ---: | ---: |
| 20 | 5 | persistence MAE | 2.355185 | [1.861600, 2.971485] |
| 20 | 5 | recursive MAE | 2.349965 | [1.838940, 2.991409] |
| 20 | 5 | direct MAE | 2.348823 | [1.839272, 2.990635] |
| 20 | 5 | direct minus recursive | -0.001143 | [-0.003428, 0.000921] |
| 20 | 5 | direct minus persistence | -0.006363 | [-0.092954, 0.081130] |
| 20 | 5 | recursive minus persistence | -0.005220 | [-0.091958, 0.082500] |
| 20 | 10 | persistence MAE | 3.144306 | [2.356411, 4.095778] |
| 20 | 10 | recursive MAE | 3.077508 | [2.321139, 4.001600] |
| 20 | 10 | direct MAE | 3.078697 | [2.321206, 4.002848] |
| 20 | 10 | direct minus recursive | 0.001189 | [-0.001532, 0.003892] |
| 20 | 10 | direct minus persistence | -0.065609 | [-0.177008, 0.045588] |
| 20 | 10 | recursive minus persistence | -0.066799 | [-0.179076, 0.046543] |
| 20 | 20 | persistence MAE | 4.145597 | [3.010858, 5.650725] |
| 20 | 20 | recursive MAE | 4.039247 | [3.030186, 5.438011] |
| 20 | 20 | direct MAE | 4.033393 | [3.024344, 5.424409] |
| 20 | 20 | direct minus recursive | -0.005854 | [-0.017781, 0.008358] |
| 20 | 20 | direct minus persistence | -0.112204 | [-0.386188, 0.113010] |
| 20 | 20 | recursive minus persistence | -0.106350 | [-0.377997, 0.119952] |
| 40 | 5 | persistence MAE | 2.355185 | [1.770909, 3.134271] |
| 40 | 5 | recursive MAE | 2.349965 | [1.740425, 3.194066] |
| 40 | 5 | direct MAE | 2.348823 | [1.739592, 3.191755] |
| 40 | 5 | direct minus recursive | -0.001143 | [-0.003730, 0.001048] |
| 40 | 5 | direct minus persistence | -0.006363 | [-0.098107, 0.088959] |
| 40 | 5 | recursive minus persistence | -0.005220 | [-0.097277, 0.090622] |
| 40 | 10 | persistence MAE | 3.144306 | [2.197049, 4.451200] |
| 40 | 10 | recursive MAE | 3.077508 | [2.197159, 4.360490] |
| 40 | 10 | direct MAE | 3.078697 | [2.195665, 4.362792] |
| 40 | 10 | direct minus recursive | 0.001189 | [-0.001770, 0.003968] |
| 40 | 10 | direct minus persistence | -0.065609 | [-0.169151, 0.045700] |
| 40 | 10 | recursive minus persistence | -0.066799 | [-0.172346, 0.045315] |
| 40 | 20 | persistence MAE | 4.145597 | [2.783334, 6.185217] |
| 40 | 20 | recursive MAE | 4.039247 | [2.870526, 5.816883] |
| 40 | 20 | direct MAE | 4.033393 | [2.862465, 5.815252] |
| 40 | 20 | direct minus recursive | -0.005854 | [-0.015661, 0.004171] |
| 40 | 20 | direct minus persistence | -0.112204 | [-0.414860, 0.134367] |
| 40 | 20 | recursive minus persistence | -0.106350 | [-0.411226, 0.141659] |
| 60 | 5 | persistence MAE | 2.355185 | [1.692467, 3.097872] |
| 60 | 5 | recursive MAE | 2.349965 | [1.675559, 3.112901] |
| 60 | 5 | direct MAE | 2.348823 | [1.675963, 3.111121] |
| 60 | 5 | direct minus recursive | -0.001143 | [-0.003656, 0.001037] |
| 60 | 5 | direct minus persistence | -0.006363 | [-0.095965, 0.078629] |
| 60 | 5 | recursive minus persistence | -0.005220 | [-0.094422, 0.080007] |
| 60 | 10 | persistence MAE | 3.144306 | [2.118101, 4.426086] |
| 60 | 10 | recursive MAE | 3.077508 | [2.134261, 4.302965] |
| 60 | 10 | direct MAE | 3.078697 | [2.134092, 4.304757] |
| 60 | 10 | direct minus recursive | 0.001189 | [-0.001990, 0.004014] |
| 60 | 10 | direct minus persistence | -0.065609 | [-0.174712, 0.048061] |
| 60 | 10 | recursive minus persistence | -0.066799 | [-0.178042, 0.049464] |
| 60 | 20 | persistence MAE | 4.145597 | [2.660806, 6.196251] |
| 60 | 20 | recursive MAE | 4.039247 | [2.769279, 5.871356] |
| 60 | 20 | direct MAE | 4.033393 | [2.765730, 5.861761] |
| 60 | 20 | direct minus recursive | -0.005854 | [-0.013975, 0.003554] |
| 60 | 20 | direct minus persistence | -0.112204 | [-0.420241, 0.160362] |
| 60 | 20 | recursive minus persistence | -0.106350 | [-0.416790, 0.170450] |

Run `.venv/bin/python scripts/bootstrap_validation.py` from the project root. See `intervals.csv` and `run.json` for full precision and provenance.
