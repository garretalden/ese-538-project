#!/usr/bin/env python3
"""Refit frozen VIX models and score the 2021–2025 test period."""

import csv
import hashlib
import io
import json
from datetime import date, datetime, timezone
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas_market_calendars as mcal

from bootstrap_validation import prepare, read_csv
from check_evaluation import HORIZONS, complete_window, write_csv
from train_ridge import LAG, fit_model, rollout

ROOT = Path(__file__).resolve().parents[1]
REFIT_CUTOFF = date(2020, 12, 31)
TEST_END = date(2025, 12, 31)
FIT_HORIZONS = (1, *HORIZONS)
FROZEN_ALPHAS = {
    ('recursive', 5): 0.0, ('recursive', 10): 0.0, ('recursive', 20): 1.0,
    ('direct', 5): 0.0, ('direct', 10): 0.0, ('direct', 20): 0.0,
}
EXPECTED_FIT_COUNTS = {1: 7688, 5: 7664, 10: 7634, 20: 7574}
EXPECTED_ORIGINS = 1236


def eligible_indices(sessions, available):
    fitting = {
        h: [i for i in range(len(sessions))
            if complete_window(sessions, available, i, LAG, h)
            and sessions[i + h] <= REFIT_CUTOFF]
        for h in FIT_HORIZONS
    }
    origins = [
        i for i, day in enumerate(sessions)
        if REFIT_CUTOFF <= day <= TEST_END
        and complete_window(sessions, available, i, LAG, max(HORIZONS))
        and REFIT_CUTOFF < sessions[i + min(HORIZONS)]
        and sessions[i + max(HORIZONS)] <= TEST_END
    ]
    return fitting, origins


def load_design(root=ROOT):
    """Verify frozen inputs and compute fitting and test cases using dates only."""
    blob = (root / 'data/VIX_History.csv').read_bytes()
    checksum = hashlib.sha256(blob).hexdigest()
    design_dir = root / 'reports/evaluation_design'
    design = json.loads((design_dir / 'checks.json').read_text())
    validation = json.loads((root / 'reports/ridge_validation/run.json').read_text())
    if checksum != design['source_sha256'] or checksum != validation['source_sha256']:
        raise ValueError('VIX source checksum differs from the saved design or validation run')
    calendar_version = version('pandas_market_calendars')
    if (calendar_version != design['calendar_version']
            or calendar_version != validation['versions']['pandas_market_calendars']):
        raise ValueError('Market calendar version differs from the saved design or validation run')
    if validation['lag'] != LAG or validation['final_test_evaluated'] is not False:
        raise ValueError('Validation run does not match the frozen test design')
    for (strategy, h), alpha in FROZEN_ALPHAS.items():
        saved = validation['models'][f'{strategy}_{h}']
        if (saved['alpha'], saved['target_horizon'], saved['training_horizon']) != (
                alpha, h, 1 if strategy == 'recursive' else h):
            raise ValueError(f'Validation settings differ from the frozen settings for {strategy} at {h} sessions')

    raw = [(datetime.strptime(row['DATE'], '%m/%d/%Y').date(), row['CLOSE'])
           for row in csv.DictReader(io.StringIO(blob.decode('utf-8-sig')))]
    dates = [day for day, _ in raw]
    if dates != sorted(set(dates)):
        raise ValueError('Source dates must be unique and chronological')
    raw_close = {day: value for day, value in raw if day <= TEST_END}
    primary, reference = [
        set(mcal.get_calendar(name).schedule(start_date='1990-01-01', end_date=TEST_END).index.date)
        for name in ('CBOE_Index_Options', 'NYSE')
    ]
    sessions = sorted(primary | reference)
    fitting, origins = eligible_indices(sessions, primary & reference & raw_close.keys())
    counts = {h: len(indices) for h, indices in fitting.items()}
    if (counts != EXPECTED_FIT_COUNTS
            or {str(h): n for h, n in counts.items()} != design['fit_eligible_counts']['final_refit']):
        raise ValueError('Refit case counts differ from the expected counts or saved evaluation metadata')
    if len(origins) != EXPECTED_ORIGINS or len(origins) != design['common_origin_counts']['reserved_test']:
        raise ValueError('Common test origin count differs from the expected count or saved evaluation metadata')
    computed = [(str(sessions[i]), str(h), str(sessions[i - LAG + 1]), str(sessions[i + h]))
                for i in origins for h in HORIZONS]
    saved = [(r['origin'], r['horizon'], r['input_start'], r['target'])
             for r in read_csv(design_dir / 'eligible_origins.csv') if r['period'] == 'reserved_test']
    if sorted(computed) != sorted(saved):
        raise ValueError('Test origin, input-start, or target dates differ from the saved design')
    return checksum, raw_close, sessions, fitting, origins


def input_windows(close, sessions, indices):
    return np.array([[close[day] for day in sessions[i - LAG + 1:i + 1]] for i in indices])


def refit_models(development_close, sessions, fitting):
    samples = {}
    for h, indices in fitting.items():
        if any(sessions[i + h] > REFIT_CUTOFF for i in indices):
            raise ValueError(f'Refit sample includes labels after the cutoff at {h} sessions')
        samples[h] = (input_windows(development_close, sessions, indices),
                      np.array([development_close[sessions[i + h]] for i in indices]))
    models = {}
    for (strategy, h), alpha in FROZEN_ALPHAS.items():
        key = (1 if strategy == 'recursive' else h, alpha)
        if key not in models:
            x, y = samples[key[0]]
            model = fit_model(x, y, alpha)
            scaler = model.named_steps['standardscaler']
            np.testing.assert_allclose(scaler.mean_, x.mean(axis=0))
            if scaler.n_samples_seen_ != len(x):
                raise ValueError(f'Scaler fitting count mismatch for {key}')
            models[key] = model
    return models


def score(close, sessions, origins, models):
    inputs = input_windows(close, sessions, origins)
    recursive = {alpha: rollout(model, inputs, max(HORIZONS))
                 for (h, alpha), model in models.items() if h == 1}
    forecasts = {}
    metrics, predictions = [], []
    for h in HORIZONS:
        forecasts['persistence', h] = inputs[:, -1]
        forecasts['recursive', h] = recursive[FROZEN_ALPHAS['recursive', h]][:, h - 1]
        forecasts['direct', h] = models[h, FROZEN_ALPHAS['direct', h]].predict(inputs)

    for strategy in ('persistence', 'recursive', 'direct'):
        for h in HORIZONS:
            targets = [sessions[i + h] for i in origins]
            actual = np.array([close[day] for day in targets])
            predicted = forecasts[strategy, h]
            errors = np.abs(predicted - actual)
            if not np.isfinite(errors).all():
                raise ValueError(f'Non-finite error for {strategy} at {h} sessions')
            metrics.append({
                'strategy': strategy, 'horizon': h, 'alpha': FROZEN_ALPHAS.get((strategy, h)),
                'lag': 1 if strategy == 'persistence' else LAG, 'mae': float(errors.mean()),
                'units': 'VIX points', 'cases': len(origins),
                'first_origin': sessions[origins[0]], 'last_origin': sessions[origins[-1]],
                'first_target': targets[0], 'last_target': targets[-1],
            })
            predictions.extend({
                'strategy': strategy, 'horizon': h, 'origin': sessions[i], 'target_date': target,
                'actual': observed, 'prediction': prediction, 'absolute_error': error,
            } for i, target, observed, prediction, error in zip(origins, targets, actual, predicted, errors))
    return metrics, predictions


def fitted_parameters(models, sessions, fitting):
    parameters = {}
    for (strategy, h), alpha in FROZEN_ALPHAS.items():
        train_h = 1 if strategy == 'recursive' else h
        model = models[train_h, alpha]
        scaler, ridge = model.named_steps['standardscaler'], model.named_steps['ridge']
        indices = fitting[train_h]
        parameters[f'{strategy}_{h}'] = {
            'alpha': alpha, 'target_horizon': h, 'training_horizon': train_h,
            'mean': scaler.mean_.tolist(), 'scale': scaler.scale_.tolist(),
            'coefficient': ridge.coef_.tolist(), 'intercept': float(ridge.intercept_),
            'training_cases': len(indices),
            'first_training_target': sessions[indices[0] + train_h].isoformat(),
            'last_training_target': sessions[indices[-1] + train_h].isoformat(),
        }
    return parameters


def write_results(output, metrics, predictions, metadata):
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temporary:
        staged = Path(temporary)
        for name, records in [('metrics.csv', metrics), ('predictions.csv', predictions)]:
            write_csv(staged / name, records, list(records[0]))
        exported_metrics = read_csv(staged / 'metrics.csv')
        exported_predictions = read_csv(staged / 'predictions.csv')
        # Recompute MAE from the exported actuals and predictions.
        for row in exported_predictions:
            error = abs(float(row['prediction']) - float(row['actual']))
            if error != float(row['absolute_error']):
                raise ValueError('Exported absolute error differs from the prediction and actual')
        prepare(exported_predictions, exported_metrics)
        metadata['output_sha256'] = {
            name: hashlib.sha256((staged / name).read_bytes()).hexdigest()
            for name in ('metrics.csv', 'predictions.csv')
        }
        (staged / 'run.json').write_text(json.dumps(metadata, indent=2) + '\n')
        output.mkdir(exist_ok=True)
        for name in ('metrics.csv', 'predictions.csv', 'run.json'):
            (staged / name).replace(output / name)


def main():
    checksum, raw_close, sessions, fitting, origins = load_design()
    development = {day: float(value) for day, value in raw_close.items() if day <= REFIT_CUTOFF}
    if any(not np.isfinite(value) or value <= 0 for value in development.values()):
        raise ValueError('Development CLOSE values must be finite and positive')
    models = refit_models(development, sessions, fitting)
    close = development | {day: float(raw_close[day]) for day in sessions
                           if day > REFIT_CUTOFF and day in raw_close}
    if any(not np.isfinite(value) or value <= 0 for value in close.values()):
        raise ValueError('Test CLOSE values must be finite and positive')
    metrics, predictions = score(close, sessions, origins, models)
    if len(predictions) != EXPECTED_ORIGINS * len(HORIZONS) * 3:
        raise ValueError('Unexpected number of test predictions')
    metadata = {
        'source_sha256': checksum,
        'generated_utc': datetime.now(timezone.utc).isoformat(),
        'versions': {name: version(name) for name in
                     ('numpy', 'pandas', 'pandas_market_calendars', 'scikit-learn', 'matplotlib')},
        'refit_cutoff': REFIT_CUTOFF.isoformat(), 'test_start': '2021-01-01',
        'test_end': TEST_END.isoformat(), 'lag': LAG, 'horizons': HORIZONS,
        'common_origins': len(origins), 'prediction_rows': len(predictions),
        'models': fitted_parameters(models, sessions, fitting),
        'final_test_evaluated': True,
    }
    output = ROOT / 'reports/final_test'
    write_results(output, metrics, predictions, metadata)
    print(f'Wrote {len(predictions):,} predictions and {len(metrics)} MAEs to {output}')


if __name__ == '__main__':
    main()
