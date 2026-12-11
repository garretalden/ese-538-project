# Final-test uncertainty

Paired moving-block bootstrap over 1,236 held-out origins with 2,000 replicates and seed 538. The table shows 95% percentile intervals using 20-origin blocks, conditional on the fitted models. Differences are in VIX points, with negative values favoring the first method.

| Horizon | Comparison | MAE difference | 95% interval |
| ---: | --- | ---: | --- |
| 5 | Direct minus recursive | 0.002 | [-0.004, 0.009] |
| 5 | Direct minus persistence | -0.058 | [-0.108, -0.005] |
| 5 | Recursive minus persistence | -0.061 | [-0.110, -0.008] |
| 10 | Direct minus recursive | -0.008 | [-0.022, 0.006] |
| 10 | Direct minus persistence | -0.153 | [-0.234, -0.076] |
| 10 | Recursive minus persistence | -0.145 | [-0.224, -0.070] |
| 20 | Direct minus recursive | -0.021 | [-0.056, 0.013] |
| 20 | Direct minus persistence | -0.294 | [-0.467, -0.136] |
| 20 | Recursive minus persistence | -0.273 | [-0.436, -0.122] |

At all three block lengths, both ridge methods had lower MAE than persistence with intervals below zero. Every direct-minus-recursive interval included zero.

[Full intervals for all block lengths](intervals.csv) · [Run metadata](run.json)

*AI-generated summary.*
