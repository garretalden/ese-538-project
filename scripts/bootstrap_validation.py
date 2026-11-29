#!/usr/bin/env python3
"""Paired moving-block uncertainty for saved validation or final-test forecasts."""
import argparse
import csv
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas_market_calendars as mcal

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'reports/ridge_validation'
OUTPUT = ROOT / 'reports/validation_uncertainty'
STRATEGIES = ('persistence', 'recursive', 'direct')
HORIZONS = (5, 10, 20)
LENGTHS = (20, 40, 60)
REPLICATES = 2000
SEED = 538


def read_csv(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def prepare(rows, metrics):
    cells = {(s, h): {} for s in STRATEGIES for h in HORIZONS}
    targets = {}
    for row in rows:
        key = (row['strategy'], int(row['horizon']))
        if key not in cells:
            raise ValueError(f'Unexpected strategy or horizon: {key}')
        origin = row['origin']
        if origin in cells[key]:
            raise ValueError(f'Duplicate prediction: {key}, {origin}')
        actual, prediction, error = (float(row[k]) for k in ('actual', 'prediction', 'absolute_error'))
        if not np.isfinite([actual, prediction, error]).all() or not np.isclose(error, abs(actual-prediction), rtol=1e-12, atol=1e-12):
            raise ValueError(f'Invalid error: {key}, {origin}')
        target_key = (key[1], origin)
        target = (row['target_date'], actual)
        if target_key in targets and targets[target_key] != target:
            raise ValueError(f'Inconsistent target: {target_key}')
        targets[target_key] = target
        cells[key][origin] = error
    origins = sorted(cells[(STRATEGIES[0], HORIZONS[0])])
    if not origins or any(set(c) != set(origins) for c in cells.values()):
        raise ValueError('Prediction cells must have identical nonempty origin sets')
    metric_map = {}
    for row in metrics:
        key = (row['strategy'], int(row['horizon']))
        if key in metric_map:
            raise ValueError(f'Duplicate metric: {key}')
        metric_map[key] = row
    if set(metric_map) != set(cells):
        raise ValueError('Metrics do not match prediction cells')
    keys = list(cells)
    errors = np.array([[cells[k][o] for k in keys] for o in origins])
    for i, key in enumerate(keys):
        if int(metric_map[key]['cases']) != len(origins) or not np.isclose(errors[:, i].mean(), float(metric_map[key]['mae']), rtol=0, atol=1e-12):
            raise ValueError(f'Metric mismatch: {key}')
    return origins, keys, errors


def block_starts(origins, sessions, length):
    index = {d: i for i, d in enumerate(sessions)}
    try:
        positions = [index[d] for d in origins]
    except KeyError as exc:
        raise ValueError(f'Origin absent from session calendar: {exc}') from exc
    if positions != sorted(set(positions)):
        raise ValueError('Origins must be unique and chronological')
    starts = []
    run_start = 0
    for i in range(1, len(positions) + 1):
        if i == len(positions) or positions[i] != positions[i-1] + 1:
            starts.extend(range(run_start, i-length+1))
            run_start = i
    return np.array(starts, dtype=int)


def bootstrap(errors, starts, length, replicates, rng):
    if not len(starts):
        return None
    count = len(errors)
    sampled = rng.choice(starts, size=(replicates, (count + length - 1)//length))
    indices = (sampled[:, :, None] + np.arange(length)).reshape(replicates, -1)[:, :count]
    return errors[indices].mean(axis=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--final-test', action='store_true', help='Use the saved final-test forecasts')
    final_test = parser.parse_args().final_test
    input_dir = ROOT / 'reports/final_test' if final_test else INPUT
    output_dir = ROOT / 'reports/test_uncertainty' if final_test else OUTPUT
    paths = [input_dir / name for name in ('predictions.csv', 'metrics.csv', 'run.json')]
    metadata = json.loads(paths[2].read_text())
    calendar_version = version('pandas_market_calendars')
    if metadata['versions']['pandas_market_calendars'] != calendar_version:
        raise ValueError('Calendar package version differs from the saved scoring run')
    if metadata['final_test_evaluated'] is not final_test:
        raise ValueError('Saved scoring run does not match the requested evaluation period')
    input_hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    if final_test and any(input_hashes[p.name] != metadata['output_sha256'][p.name] for p in paths[:2]):
        raise ValueError('Saved test predictions or metrics differ from the scoring run metadata')
    origins, keys, errors = prepare(read_csv(paths[0]), read_csv(paths[1]))
    schedules = [mcal.get_calendar(name).schedule(start_date=origins[0], end_date=origins[-1])
                 for name in ('CBOE_Index_Options', 'NYSE')]
    sessions = sorted({d.date().isoformat() for schedule in schedules for d in schedule.index})
    rng = np.random.default_rng(SEED)
    point = errors.mean(axis=0)
    comparisons = [('direct', 'recursive'), ('direct', 'persistence'), ('recursive', 'persistence')]
    results, counts = [], {}
    for length in LENGTHS:
        starts = block_starts(origins, sessions, length)
        counts[str(length)] = len(starts)
        samples = bootstrap(errors, starts, length, REPLICATES, rng)
        for h in HORIZONS:
            specifications = [(s, '', keys.index((s, h)), None) for s in STRATEGIES]
            specifications += [(a, b, keys.index((a, h)), keys.index((b, h))) for a, b in comparisons]
            for a, b, i, j in specifications:
                estimate = point[i] - (point[j] if j is not None else 0)
                draws = None if samples is None else samples[:, i] - (samples[:, j] if j is not None else 0)
                interval = (None, None) if draws is None else np.percentile(draws, [2.5, 97.5])
                results.append({'block_length': length, 'horizon': h, 'strategy': a, 'minus': b,
                                'estimate': estimate, 'lower_95': interval[0], 'upper_95': interval[1],
                                'status': 'unavailable' if draws is None else 'ok'})
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / 'intervals.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    record = {'seed': SEED, 'replicates': REPLICATES, 'block_lengths': LENGTHS, 'block_counts': counts,
              'origins': len(origins), 'first_origin': origins[0], 'last_origin': origins[-1],
              'calendar_version': calendar_version, 'numpy_version': version('numpy'),
              'input_sha256': input_hashes, 'final_test_evaluated': final_test}
    (output_dir / 'run.json').write_text(json.dumps(record, indent=2) + '\n')
    title = 'Final-test uncertainty' if final_test else 'Validation uncertainty'
    forecasts = 'held-out 2021–2025' if final_test else 'validation-selected'
    interpretation = (
        'These intervals condition on the frozen fitted models. An interval spanning zero leaves the direction of the MAE difference uncertain.'
        if final_test else
        'These intervals condition on the selected models and do not account for model selection; they are not independent final-test evidence.'
    )
    lines = [f'# {title}', '',
             f'Paired moving-block bootstrap of saved {forecasts} forecasts; 2,000 replicates, seed 538. Blocks are sampled within consecutive eligible union-calendar sessions and never cross excluded gaps. The same sampled origins are used for every method and horizon. Intervals are 95% percentile intervals in VIX points.', '',
             f'Differences are first strategy minus second, so negative values favor the first strategy. {interpretation}', '',
             '| Block | Horizon | Estimate | MAE or difference | 95% interval |', '| ---: | ---: | --- | ---: | ---: |']
    for row in results:
        label = row['strategy'] + (f" minus {row['minus']}" if row['minus'] else ' MAE')
        interval = 'unavailable' if row['status'] != 'ok' else f"[{row['lower_95']:.6f}, {row['upper_95']:.6f}]"
        lines.append(f"| {row['block_length']} | {row['horizon']} | {label} | {row['estimate']:.6f} | {interval} |")
    command = '.venv/bin/python scripts/bootstrap_validation.py'
    if final_test:
        command += ' --final-test'
    lines += ['', f'Run `{command}` from the project root. See `intervals.csv` and `run.json` for full precision and provenance.', '']
    (output_dir / 'report.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    main()
