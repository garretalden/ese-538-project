# VIX data audit

The Cboe snapshot contains **9,296 rows**. Valid dates span 1990-01-02 through 2026-10-16. The audit found 0 duplicate dates and 0 missing cells. The forecasting study uses daily CLOSE values from 1990–2025.

**Audit findings (89 flags):** 47 × inconsistent high/low bounds, 8 × missing expected session (CBOE calendar), 34 × observation on CBOE calendar closure. See [dated issues](issues.csv) and the [calendar comparison](calendar_audit.csv).

The audit compares the Cboe Index Options and NYSE calendars. Both calendars identified 4 missing sessions, and they disagreed on 4 dates. Forecast eligibility requires an observed close and calendar agreement throughout the window. The CSV provides observation dates without publication timestamps.

[Audit metadata](audit.json) records the source checksum, row counts, and package versions. [Absent weekdays](absent_weekdays.csv) lists closure classifications.

*AI-generated summary.*
