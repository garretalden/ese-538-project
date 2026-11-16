# Validation uncertainty

Paired moving-block bootstrap of saved, validation-selected forecasts; 2,000 replicates, seed 538. Blocks are sampled within consecutive eligible union-calendar sessions and never cross excluded gaps. The same sampled origins are used for every method and horizon. Intervals are 95% percentile intervals in VIX points.

Differences are first strategy minus second, so negative values favor the first strategy. These intervals condition on the selected models and do not account for model selection; they are not independent final-test evidence.

| Block | Horizon | Estimate | MAE or difference | 95% interval |
| ---: | ---: | --- | ---: | ---: |
| 20 | 5 | persistence MAE | 2.355185 | [1.861600, 2.971485] |
| 20 | 5 | recursive MAE | 2.349980 | [1.838943, 2.991412] |
| 20 | 5 | direct MAE | 2.348840 | [1.839271, 2.990645] |
| 20 | 5 | direct minus recursive | -0.001140 | [-0.003412, 0.000918] |
| 20 | 5 | direct minus persistence | -0.006345 | [-0.092958, 0.081186] |
| 20 | 5 | recursive minus persistence | -0.005205 | [-0.091963, 0.082538] |
| 20 | 10 | persistence MAE | 3.144306 | [2.356411, 4.095778] |
| 20 | 10 | recursive MAE | 3.077516 | [2.321162, 4.001610] |
| 20 | 10 | direct MAE | 3.078709 | [2.321227, 4.002866] |
| 20 | 10 | direct minus recursive | 0.001193 | [-0.001526, 0.003882] |
| 20 | 10 | direct minus persistence | -0.065597 | [-0.177015, 0.045601] |
| 20 | 10 | recursive minus persistence | -0.066790 | [-0.179093, 0.046550] |
| 20 | 20 | persistence MAE | 4.145597 | [3.010858, 5.650725] |
| 20 | 20 | recursive MAE | 4.039266 | [3.030180, 5.437467] |
| 20 | 20 | direct MAE | 4.033395 | [3.024342, 5.424415] |
| 20 | 20 | direct minus recursive | -0.005871 | [-0.017887, 0.008343] |
| 20 | 20 | direct minus persistence | -0.112202 | [-0.386191, 0.113021] |
| 20 | 20 | recursive minus persistence | -0.106331 | [-0.377872, 0.119750] |
| 40 | 5 | persistence MAE | 2.355185 | [1.770909, 3.134271] |
| 40 | 5 | recursive MAE | 2.349980 | [1.740435, 3.194086] |
| 40 | 5 | direct MAE | 2.348840 | [1.739602, 3.191792] |
| 40 | 5 | direct minus recursive | -0.001140 | [-0.003719, 0.001044] |
| 40 | 5 | direct minus persistence | -0.006345 | [-0.098110, 0.089006] |
| 40 | 5 | recursive minus persistence | -0.005205 | [-0.097280, 0.090660] |
| 40 | 10 | persistence MAE | 3.144306 | [2.197049, 4.451200] |
| 40 | 10 | recursive MAE | 3.077516 | [2.197155, 4.360498] |
| 40 | 10 | direct MAE | 3.078709 | [2.195686, 4.362812] |
| 40 | 10 | direct minus recursive | 0.001193 | [-0.001766, 0.003971] |
| 40 | 10 | direct minus persistence | -0.065597 | [-0.169125, 0.045723] |
| 40 | 10 | recursive minus persistence | -0.066790 | [-0.172310, 0.045318] |
| 40 | 20 | persistence MAE | 4.145597 | [2.783334, 6.185217] |
| 40 | 20 | recursive MAE | 4.039266 | [2.870439, 5.816333] |
| 40 | 20 | direct MAE | 4.033395 | [2.862480, 5.815270] |
| 40 | 20 | direct minus recursive | -0.005871 | [-0.015666, 0.004215] |
| 40 | 20 | direct minus persistence | -0.112202 | [-0.414845, 0.134358] |
| 40 | 20 | recursive minus persistence | -0.106331 | [-0.411029, 0.141860] |
| 60 | 5 | persistence MAE | 2.355185 | [1.692467, 3.097872] |
| 60 | 5 | recursive MAE | 2.349980 | [1.675570, 3.112885] |
| 60 | 5 | direct MAE | 2.348840 | [1.675969, 3.111132] |
| 60 | 5 | direct minus recursive | -0.001140 | [-0.003644, 0.001031] |
| 60 | 5 | direct minus persistence | -0.006345 | [-0.095970, 0.078672] |
| 60 | 5 | recursive minus persistence | -0.005205 | [-0.094429, 0.080032] |
| 60 | 10 | persistence MAE | 3.144306 | [2.118101, 4.426086] |
| 60 | 10 | recursive MAE | 3.077516 | [2.134287, 4.302972] |
| 60 | 10 | direct MAE | 3.078709 | [2.134094, 4.304773] |
| 60 | 10 | direct minus recursive | 0.001193 | [-0.001982, 0.004017] |
| 60 | 10 | direct minus persistence | -0.065597 | [-0.174691, 0.048073] |
| 60 | 10 | recursive minus persistence | -0.066790 | [-0.178007, 0.049481] |
| 60 | 20 | persistence MAE | 4.145597 | [2.660806, 6.196251] |
| 60 | 20 | recursive MAE | 4.039266 | [2.769327, 5.871235] |
| 60 | 20 | direct MAE | 4.033395 | [2.765730, 5.861754] |
| 60 | 20 | direct minus recursive | -0.005871 | [-0.014042, 0.003553] |
| 60 | 20 | direct minus persistence | -0.112202 | [-0.420237, 0.160371] |
| 60 | 20 | recursive minus persistence | -0.106331 | [-0.417128, 0.170538] |

Run `.venv/bin/python scripts/bootstrap_validation.py` from the project root. See `intervals.csv` and `run.json` for full precision and provenance.
