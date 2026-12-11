# Ridge validation

Validation MAE in VIX points over 1,240 common origins per horizon.

| Model | 5-session horizon | 10-session horizon | 20-session horizon |
| --- | ---: | ---: | ---: |
| Persistence | 2.355185 | 3.144306 | 4.145597 |
| Recursive ridge | 2.349965 | 3.077508 | 4.039247 |
| Direct ridge | 2.348823 | 3.078697 | 4.033393 |

Selected penalties at 5, 10, and 20 sessions were 0, 0, 1 for recursion and 0, 0, 0 for direct forecasting. Each penalty was selected by validation MAE at its own horizon.

[Candidate scores](candidate_scores.csv) · [Selection sensitivity](recursive_selection_sensitivity.csv) · [Recursive rollout trace](recursive_trace.csv) · [Forecasts](predictions.csv) · [Fitted parameters](run.json)

*AI-generated summary.*
