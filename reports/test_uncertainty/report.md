# Final-test uncertainty

Paired moving-block bootstrap of saved held-out 2021–2025 forecasts; 2,000 replicates, seed 538. Blocks are sampled within consecutive eligible union-calendar sessions and never cross excluded gaps. The same sampled origins are used for every method and horizon. Intervals are 95% percentile intervals in VIX points.

Differences are first strategy minus second, so negative values favor the first strategy. These intervals condition on the frozen fitted models. An interval spanning zero leaves the direction of the MAE difference uncertain.

| Block | Horizon | Estimate | MAE or difference | 95% interval |
| ---: | ---: | --- | ---: | ---: |
| 20 | 5 | persistence MAE | 2.297201 | [1.912861, 2.676008] |
| 20 | 5 | recursive MAE | 2.236275 | [1.871273, 2.600845] |
| 20 | 5 | direct MAE | 2.238755 | [1.873981, 2.602340] |
| 20 | 5 | direct minus recursive | 0.002480 | [-0.003767, 0.009021] |
| 20 | 5 | direct minus persistence | -0.058446 | [-0.107876, -0.005496] |
| 20 | 5 | recursive minus persistence | -0.060926 | [-0.110175, -0.007830] |
| 20 | 10 | persistence MAE | 2.960526 | [2.457437, 3.456980] |
| 20 | 10 | recursive MAE | 2.815720 | [2.341752, 3.274943] |
| 20 | 10 | direct MAE | 2.807899 | [2.348035, 3.272891] |
| 20 | 10 | direct minus recursive | -0.007822 | [-0.021741, 0.006463] |
| 20 | 10 | direct minus persistence | -0.152627 | [-0.234430, -0.076348] |
| 20 | 10 | recursive minus persistence | -0.144805 | [-0.224164, -0.070381] |
| 20 | 20 | persistence MAE | 3.544571 | [2.987602, 4.105502] |
| 20 | 20 | recursive MAE | 3.271669 | [2.782003, 3.783549] |
| 20 | 20 | direct MAE | 3.250374 | [2.777031, 3.750199] |
| 20 | 20 | direct minus recursive | -0.021295 | [-0.055952, 0.012534] |
| 20 | 20 | direct minus persistence | -0.294197 | [-0.466654, -0.135912] |
| 20 | 20 | recursive minus persistence | -0.272902 | [-0.435537, -0.121886] |
| 40 | 5 | persistence MAE | 2.297201 | [1.851198, 2.678978] |
| 40 | 5 | recursive MAE | 2.236275 | [1.797301, 2.609774] |
| 40 | 5 | direct MAE | 2.238755 | [1.799348, 2.612802] |
| 40 | 5 | direct minus recursive | 0.002480 | [-0.003941, 0.008655] |
| 40 | 5 | direct minus persistence | -0.058446 | [-0.110723, -0.003548] |
| 40 | 5 | recursive minus persistence | -0.060926 | [-0.114128, -0.007031] |
| 40 | 10 | persistence MAE | 2.960526 | [2.365670, 3.533793] |
| 40 | 10 | recursive MAE | 2.815720 | [2.256610, 3.345939] |
| 40 | 10 | direct MAE | 2.807899 | [2.252835, 3.332514] |
| 40 | 10 | direct minus recursive | -0.007822 | [-0.023950, 0.005511] |
| 40 | 10 | direct minus persistence | -0.152627 | [-0.231739, -0.069131] |
| 40 | 10 | recursive minus persistence | -0.144805 | [-0.221587, -0.061381] |
| 40 | 20 | persistence MAE | 3.544571 | [2.895396, 4.278416] |
| 40 | 20 | recursive MAE | 3.271669 | [2.678359, 3.942597] |
| 40 | 20 | direct MAE | 3.250374 | [2.665500, 3.913266] |
| 40 | 20 | direct minus recursive | -0.021295 | [-0.053047, 0.011954] |
| 40 | 20 | direct minus persistence | -0.294197 | [-0.449307, -0.123604] |
| 40 | 20 | recursive minus persistence | -0.272902 | [-0.416282, -0.111112] |
| 60 | 5 | persistence MAE | 2.297201 | [1.833719, 2.733972] |
| 60 | 5 | recursive MAE | 2.236275 | [1.777002, 2.660968] |
| 60 | 5 | direct MAE | 2.238755 | [1.780263, 2.657376] |
| 60 | 5 | direct minus recursive | 0.002480 | [-0.004053, 0.008522] |
| 60 | 5 | direct minus persistence | -0.058446 | [-0.106836, -0.009047] |
| 60 | 5 | recursive minus persistence | -0.060926 | [-0.110215, -0.010691] |
| 60 | 10 | persistence MAE | 2.960526 | [2.330826, 3.587238] |
| 60 | 10 | recursive MAE | 2.815720 | [2.235722, 3.416299] |
| 60 | 10 | direct MAE | 2.807899 | [2.231678, 3.400593] |
| 60 | 10 | direct minus recursive | -0.007822 | [-0.024961, 0.005421] |
| 60 | 10 | direct minus persistence | -0.152627 | [-0.240682, -0.069107] |
| 60 | 10 | recursive minus persistence | -0.144805 | [-0.226566, -0.063597] |
| 60 | 20 | persistence MAE | 3.544571 | [2.831201, 4.345025] |
| 60 | 20 | recursive MAE | 3.271669 | [2.640916, 4.025209] |
| 60 | 20 | direct MAE | 3.250374 | [2.634305, 3.987273] |
| 60 | 20 | direct minus recursive | -0.021295 | [-0.054967, 0.008140] |
| 60 | 20 | direct minus persistence | -0.294197 | [-0.442940, -0.140162] |
| 60 | 20 | recursive minus persistence | -0.272902 | [-0.410932, -0.121485] |

Run `.venv/bin/python scripts/bootstrap_validation.py --final-test` from the project root. See `intervals.csv` and `run.json` for full precision and provenance.
