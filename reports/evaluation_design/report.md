# Evaluation timing and eligibility

The shared sample contains **1,240 validation origins** and **1,236 test origins** per horizon. Each eligible origin has 20 observed closes through the origin and a complete, calendar-agreed window through the 20-session target. All three targets fall within the corresponding evaluation period.

The first validation forecast used closes from 2015-12-03 through 2015-12-31, inclusive. Its targets were 2016-01-08 (5 sessions), 2016-01-15 (10 sessions), and 2016-02-01 (20 sessions). See the [dated example](timing_example.csv).

The training fit used labels dated through 2015-12-31. The final refit used labels dated through 2020-12-31. [Label maturity](label_maturity.csv) records which labels were available at each cutoff.

[Eligible origins](eligible_origins.csv) · [Excluded origins](excluded_origins.csv) · [Timing checks and sample counts](checks.json) · [Frozen design](../frozen_design.md)

*AI-generated summary.*
