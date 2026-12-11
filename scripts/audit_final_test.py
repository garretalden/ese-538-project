#!/usr/bin/env python3
"""Independently audit saved final-test outputs against the frozen source."""

import csv
import hashlib
import io
import json
from datetime import date, datetime
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas_market_calendars as mcal

from bootstrap_validation import read_csv

ROOT = Path(__file__).resolve().parents[1]
CUTOFF = date(2020, 12, 31)
TEST_START = date(2021, 1, 1)
TEST_END = date(2025, 12, 31)
LAG = 20
HORIZONS = (5, 10, 20)
STRATEGIES = ('persistence', 'recursive', 'direct')


def compare(actual, expected, context):
    if np.shape(actual) != np.shape(expected) or not np.allclose(
            actual, expected, rtol=1e-9, atol=1e-10):
        raise ValueError(context)


def audit_refit(models, close, sessions, available):
    """Rebuild mature samples and solve the ridge objective with NumPy."""
    development = [day for day in sessions if day <= CUTOFF]
    samples = {}
    for h in (1, *HORIZONS):
        windows = [development[i:i + LAG + h]
                   for i in range(len(development) - LAG - h + 1)]
        windows = [window for window in windows if available.issuperset(window)]
        x = np.array([[close[day] for day in window[:LAG]] for window in windows])
        y = np.array([close[window[-1]] for window in windows])
        samples[h] = (x, y, windows[0][-1], windows[-1][-1])

    for strategy in ('recursive', 'direct'):
        for h in HORIZONS:
            name = f'{strategy}_{h}'
            model = models[name]
            train_h = 1 if strategy == 'recursive' else h
            alpha = 1.0 if (strategy, h) == ('recursive', 20) else 0.0
            x, y, first, last = samples[train_h]
            if (model['training_horizon'], model['target_horizon'], model['alpha']) != (train_h, h, alpha):
                raise ValueError(f'{name}: training horizon, target horizon, or penalty differs from the expected settings')
            if date.fromisoformat(model['last_training_target']) > CUTOFF:
                raise ValueError(f'{name}: refit label after 2020')
            if (model['first_training_target'], model['last_training_target'], model['training_cases']) != (
                    first.isoformat(), last.isoformat(), len(x)):
                raise ValueError(f'{name}: refit coverage differs from the mature sample')
            mean, scale = x.mean(axis=0), x.std(axis=0)
            scale[scale == 0] = 1
            compare(model['mean'], mean, f'{name}: scaler means differ from the refit sample')
            compare(model['scale'], scale, f'{name}: scaler scales differ from the refit sample')
            terms = np.column_stack((np.ones(len(x)), (x - mean) / scale))
            # Penalize only the 20 standardized coefficients. The intercept is free.
            penalty = np.column_stack((np.zeros(LAG), np.sqrt(alpha) * np.eye(LAG)))
            expected = np.linalg.lstsq(np.vstack((terms, penalty)),
                                       np.concatenate((y, np.zeros(LAG))), rcond=None)[0]
            compare(model['intercept'], expected[0], f'{name}: intercept differs from the mature-label refit')
            compare(model['coefficient'], expected[1:], f'{name}: coefficients differ from the mature-label refit')
    return {h: len(sample[0]) for h, sample in samples.items()}


def audit_predictions(rows, models, close, sessions, available):
    """Match each exported target and replay the forecast using saved parameters."""
    expected = {}
    for i in range(LAG - 1, len(sessions) - max(HORIZONS)):
        origin = sessions[i]
        first = i - LAG + 1
        if (origin >= CUTOFF and TEST_START <= sessions[i + min(HORIZONS)]
                and sessions[i + max(HORIZONS)] <= TEST_END
                and available.issuperset(sessions[first:i + max(HORIZONS) + 1])):
            inputs = [close[day] for day in sessions[first:i + 1]]
            expected[origin] = (inputs, {h: sessions[i + h] for h in HORIZONS})

    seen = set()
    for row in rows:
        strategy, h = row['strategy'], int(row['horizon'])
        origin = date.fromisoformat(row['origin'])
        target = date.fromisoformat(row['target_date'])
        if not TEST_START <= target <= TEST_END:
            raise ValueError(f'{origin}: exported target outside 2021–2025')
        key = strategy, h, origin
        if (key in seen or strategy not in STRATEGIES or h not in HORIZONS
                or origin not in expected or target != expected[origin][1][h]):
            raise ValueError(f'{key}: duplicate row or unexpected origin or target date')
        seen.add(key)
        inputs = expected[origin][0]
        forecast = inputs[-1]
        if strategy != 'persistence':
            model = models[f'{strategy}_{h}']
            mean, scale, coefficient = (np.asarray(model[k]) for k in ('mean', 'scale', 'coefficient'))
            window = np.array(inputs)
            for _ in range(h if strategy == 'recursive' else 1):
                forecast = model['intercept'] + ((window - mean) / scale) @ coefficient
                window = np.append(window[1:], forecast)
        compare(float(row['actual']), close[target], f'{key}: actual differs from the source target')
        compare(float(row['prediction']), forecast, f'{key}: saved parameters do not reproduce prediction')
    if not expected or len(seen) != len(expected) * len(STRATEGIES) * len(HORIZONS):
        raise ValueError('Predictions do not cover every common origin, method, and horizon')
    return len(expected)


def audit_saved_outputs(root=ROOT):
    output = root / 'reports/final_test'
    if not (output / 'run.json').is_file():
        raise ValueError('Final-test outputs are missing. Run scripts/score_final_test.py first.')
    run = json.loads((output / 'run.json').read_text())
    design = json.loads((root / 'reports/evaluation_design/checks.json').read_text())
    source = (root / 'data/VIX_History.csv').read_bytes()
    if hashlib.sha256(source).hexdigest() != run['source_sha256'] or run['source_sha256'] != design['source_sha256']:
        raise ValueError('Source checksum differs from the saved run or design')
    if version('pandas_market_calendars') != design['calendar_version']:
        raise ValueError('Market calendar version differs from the saved evaluation metadata')
    if (run['refit_cutoff'], run['test_start'], run['test_end'], run['lag'], run['horizons'],
            run['final_test_evaluated']) != (
            CUTOFF.isoformat(), TEST_START.isoformat(), TEST_END.isoformat(), LAG, list(HORIZONS), True):
        raise ValueError('Run metadata differs from the frozen cutoff, test period, or input design')
    for name in ('predictions.csv', 'metrics.csv'):
        if hashlib.sha256((output / name).read_bytes()).hexdigest() != run['output_sha256'][name]:
            raise ValueError(f'{name}: checksum differs from the saved run')

    calendars = [set(mcal.get_calendar(name).schedule(start_date='1990-01-01', end_date=TEST_END).index.date)
                 for name in ('CBOE_Index_Options', 'NYSE')]
    sessions = sorted(set.union(*calendars))
    agreed = set.intersection(*calendars)
    close = {}
    for row in csv.DictReader(io.StringIO(source.decode('utf-8-sig'))):
        day = datetime.strptime(row['DATE'], '%m/%d/%Y').date()
        if day in agreed:
            close[day] = float(row['CLOSE'])
    available = set(close)
    counts = audit_refit(run['models'], close, sessions, available)
    if {str(h): count for h, count in counts.items()} != design['fit_eligible_counts']['final_refit']:
        raise ValueError('Refit counts differ from the saved evaluation metadata')
    rows = read_csv(output / 'predictions.csv')
    origins = audit_predictions(rows, run['models'], close, sessions, available)
    if (origins != design['common_origin_counts']['reserved_test']
            or origins != run['common_origins'] or len(rows) != run['prediction_rows']):
        raise ValueError('Prediction counts differ from the saved evaluation metadata or final-test run')
    return counts, origins, len(rows)


if __name__ == '__main__':
    try:
        counts, origins, predictions = audit_saved_outputs()
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f'Final-test leakage audit failed: {exc}') from exc
    print(f'Final-test leakage audit passed. Refit cases by label horizon: {counts}.')
    print(f'Reproduced {predictions:,} predictions on {origins:,} common origins.')
