#!/usr/bin/env python3
"""Generate forecast eligibility, target timing, and label maturity evidence.
Run: .venv/bin/python scripts/check_evaluation.py
"""
import csv
import hashlib
import json
from datetime import date, datetime, timezone
from pathlib import Path
from importlib.metadata import version

import pandas_market_calendars as mcal

ROOT = Path(__file__).resolve().parents[1]
HORIZONS = (5, 10, 20)
LAGS = (20,)
ALPHAS = (0.0, 0.01, 0.1, 1.0, 10.0, 100.0)  # 0.0 = unpenalized least squares


def mature(target, cutoff):
    return target <= cutoff


def complete_window(sessions, available, i, lag, horizon):
    return (i >= lag - 1 and i + horizon < len(sessions)
            and all(d in available for d in sessions[i-lag+1:i+horizon+1]))


def write_csv(path, records, fields):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def main():
    source = ROOT / 'data/VIX_History.csv'
    output = ROOT / 'reports/evaluation_design'
    output.mkdir(parents=True, exist_ok=True)
    blob = source.read_bytes()
    with source.open() as stream:
        rows = list(csv.DictReader(stream))
    dates = [datetime.strptime(r['DATE'], '%m/%d/%Y').date() for r in rows]
    assert dates == sorted(set(dates)), 'Dates must be sorted and unique'
    # Test prices are never converted or summarized. Dates only determine eligibility.
    development = {d: float(r['CLOSE']) for d, r in zip(dates, rows) if d <= date(2020, 12, 31)}
    calendars = {name: set(mcal.get_calendar(name).schedule(
        start_date='1990-01-01', end_date='2025-12-31').index.date)
        for name in ('CBOE_Index_Options', 'NYSE')}
    primary, reference = calendars.values()
    sessions = sorted(primary | reference)
    available = set(dates) & primary & reference
    max_lag, max_horizon = max(LAGS), max(HORIZONS)
    fit_counts = {}
    boundaries = []
    for label, cutoff in [('training', date(2015, 12, 31)), ('final_refit', date(2020, 12, 31))]:
        fit_counts[label] = {}
        for h in (1,) + HORIZONS:
            eligible = [i for i, origin in enumerate(sessions)
                        if complete_window(sessions, available, i, max_lag, h)
                        and mature(sessions[i+h], cutoff)]
            assert all(sessions[i+h] <= cutoff for i in eligible)
            fit_counts[label][h] = len(eligible)
            for i, origin in enumerate(sessions):
                if origin <= cutoff and (cutoff - origin).days <= 35 and i+h < len(sessions):
                    boundaries.append({'fit': label, 'cutoff': cutoff, 'origin': origin,
                        'horizon': h, 'target': sessions[i+h],
                        'label_mature': mature(sessions[i+h], cutoff),
                        'window_complete': complete_window(sessions, available, i, max_lag, h)})
    scored, exclusions = [], []
    for label, start, end, first_origin in [
        ('validation', date(2016, 1, 1), date(2020, 12, 31), date(2015, 12, 31)),
        ('reserved_test', date(2021, 1, 1), date(2025, 12, 31), date(2020, 12, 31)),
    ]:
        for i, origin in enumerate(sessions):
            if not first_origin <= origin <= end:
                continue
            if i + max_horizon >= len(sessions) or sessions[i+max_horizon] > end:
                exclusions.append({'period': label, 'origin': origin, 'reason': '20-session target beyond period'})
                continue
            if not complete_window(sessions, available, i, max_lag, max_horizon):
                exclusions.append({'period': label, 'origin': origin, 'reason': 'missing observation or calendar disagreement in window'})
                continue
            for h in HORIZONS:
                target = sessions[i+h]
                assert start <= target <= end
                assert sessions[i-max_lag+1] <= origin < target
                scored.append({'period': label, 'origin': origin, 'horizon': h,
                               'input_start': sessions[i-max_lag+1], 'target': target})
        origin_sets = [{r['origin'] for r in scored if r['period'] == label and r['horizon'] == h} for h in HORIZONS]
        assert origin_sets[0] == origin_sets[1] == origin_sets[2]
    example_origin = date(2015, 12, 31)
    i = sessions.index(example_origin)
    assert complete_window(sessions, available, i, max_lag, max_horizon)
    example = [{'role': 'input', 'step': n-max_lag+1, 'date': day, 'close': development[day]}
               for n, day in enumerate(sessions[i-max_lag+1:i+1])]
    example += [{'role': 'future session (not an input)', 'step': step,
                 'date': sessions[i+step], 'close': development[sessions[i+step]]}
                for step in range(1, max_horizon+1)]
    # Independent explicit date expectations make this more than a self-consistency check.
    expected_targets = {5: date(2016, 1, 8), 10: date(2016, 1, 15), 20: date(2016, 2, 1)}
    assert {h: sessions[i+h] for h in HORIZONS} == expected_targets
    config = {'source_sha256': hashlib.sha256(blob).hexdigest(), 'generated_utc': datetime.now(timezone.utc).isoformat(),
        'calendar_version': version('pandas_market_calendars'), 'horizons': HORIZONS, 'lag_grid': LAGS,
        'ridge_alpha_grid': ALPHAS, 'fit_eligible_counts': fit_counts,
        'common_origin_counts': {p: sum(r['period'] == p and r['horizon'] == 5 for r in scored)
                                 for p in ('validation', 'reserved_test')},
        'checks': {'ordered_unique_dates': True, 'mature_fit_labels': True,
                   'evaluation_targets_within_period': True, 'common_origins_all_horizons': True,
                   'explicit_example_dates_match': True},
        'status': 'Timing checks executed; model results are generated separately by train_ridge.py; validation bootstrap is generated separately by bootstrap_validation.py'}
    (output / 'checks.json').write_text(json.dumps(config, indent=2) + '\n')
    write_csv(output / 'eligible_origins.csv', scored, ['period', 'origin', 'horizon', 'input_start', 'target'])
    write_csv(output / 'excluded_origins.csv', exclusions, ['period', 'origin', 'reason'])
    write_csv(output / 'label_maturity.csv', boundaries, ['fit', 'cutoff', 'origin', 'horizon', 'target', 'label_mature', 'window_complete'])
    write_csv(output / 'timing_example.csv', example, ['role', 'step', 'date', 'close'])
    report = f'''# Evaluation timing and eligibility

The shared sample contains **{config['common_origin_counts']['validation']:,} validation origins** and **{config['common_origin_counts']['reserved_test']:,} test origins** per horizon. Each eligible origin has 20 observed closes through the origin and a complete, calendar-agreed window through the 20-session target. All three targets fall within the corresponding evaluation period.

The first validation forecast used closes from {sessions[i-19]} through {example_origin}, inclusive. Its targets were {expected_targets[5]} (5 sessions), {expected_targets[10]} (10 sessions), and {expected_targets[20]} (20 sessions). See the [dated example](timing_example.csv).

The training fit used labels dated through 2015-12-31. The final refit used labels dated through 2020-12-31. [Label maturity](label_maturity.csv) records which labels were available at each cutoff.

[Eligible origins](eligible_origins.csv) · [Excluded origins](excluded_origins.csv) · [Timing checks and sample counts](checks.json) · [Frozen design](../frozen_design.md)

*AI-generated summary.*
'''
    (output / 'report.md').write_text(report)
    assert source.read_bytes() == blob
    print(json.dumps(config, indent=2))


if __name__ == '__main__':
    main()
