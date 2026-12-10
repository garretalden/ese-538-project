#!/usr/bin/env python3
"""Summarize saved VIX forecast errors by the observed close at the origin."""
import csv
import hashlib
import io
import json
from datetime import datetime

import numpy as np

from bootstrap_validation import HORIZONS, ROOT, STRATEGIES, prepare, read_csv

CUTOFF = 24.562
OUTPUT = ROOT / 'reports/analysis_outputs/volatility_regimes.csv'
SPLITS = {
    'validation': (ROOT / 'reports/ridge_validation', (1046, 194)),
    'test': (ROOT / 'reports/final_test', (1042, 194)),
}
COMPARISONS = (('direct', 'recursive'), ('direct', 'persistence'), ('recursive', 'persistence'))


def load_closes():
    source = (ROOT / 'data/VIX_History.csv').read_bytes()
    checksum = hashlib.sha256(source).hexdigest()
    closes = {}
    for row in csv.DictReader(io.StringIO(source.decode('utf-8-sig'))):
        day = datetime.strptime(row['DATE'], '%m/%d/%Y').date().isoformat()
        close = float(row['CLOSE'])
        if day in closes or not np.isfinite(close):
            raise ValueError(f'Invalid or duplicate source close for {day}')
        closes[day] = close
    training = [close for day, close in closes.items() if '1990-01-02' <= day <= '2015-12-31']
    if len(training) != 6550 or not np.isclose(
        np.quantile(training, 0.8, method='linear'), CUTOFF, rtol=0, atol=1e-12
    ):
        raise ValueError('Source data do not reproduce the frozen training cutoff')
    return closes, checksum


def summarize(split, directory, expected_counts, closes, checksum):
    metadata = json.loads((directory / 'run.json').read_text())
    final_test = split == 'test'
    if metadata['source_sha256'] != checksum or metadata['final_test_evaluated'] is not final_test:
        raise ValueError(f'Source checksum or evaluation period mismatch for {split}')
    if final_test:
        for name in ('predictions.csv', 'metrics.csv'):
            if hashlib.sha256((directory / name).read_bytes()).hexdigest() != metadata['output_sha256'][name]:
                raise ValueError(f'Saved test {name} differs from the recorded scoring output')

    rows = read_csv(directory / 'predictions.csv')
    metrics = read_csv(directory / 'metrics.csv')
    origins, keys, absolute = prepare(rows, metrics)
    signed = {}
    for row in rows:
        origin, strategy = row['origin'], row['strategy']
        prediction, actual = float(row['prediction']), float(row['actual'])
        if strategy == 'persistence' and prediction != closes[origin]:
            raise ValueError(f'Persistence differs from the observed close at {origin}')
        if actual != closes[row['target_date']]:
            raise ValueError(f'Saved actual differs from the observed close on {row["target_date"]}')
        signed[origin, (strategy, int(row['horizon']))] = prediction - actual
    signed = np.array([[signed[origin, key] for key in keys] for origin in origins])

    high = np.array([closes[origin] >= CUTOFF for origin in origins])
    groups = {'normal': ~high, 'high': high}
    counts = {regime: int(mask.sum()) for regime, mask in groups.items()}
    if tuple(counts.values()) != expected_counts:
        raise ValueError(f'Unexpected regime counts for {split}: {counts}')
    mae = {regime: absolute[mask].mean(axis=0) for regime, mask in groups.items()}
    mean_signed = {regime: signed[mask].mean(axis=0) for regime, mask in groups.items()}
    pooled = {(row['strategy'], int(row['horizon'])): float(row['mae']) for row in metrics}
    weighted = sum(counts[regime] * mae[regime] for regime in groups) / len(origins)
    if not np.allclose(weighted, [pooled[key] for key in keys], rtol=0, atol=1e-12):
        raise ValueError(f'Regime MAEs do not reproduce the published pooled MAEs for {split}')

    results = []
    for regime in groups:
        for horizon in HORIZONS:
            result = {'split': split, 'regime': regime, 'horizon': horizon, 'origins': counts[regime]}
            for strategy in STRATEGIES:
                index = keys.index((strategy, horizon))
                result[f'{strategy}_mae'] = mae[regime][index]
                result[f'{strategy}_mean_signed_error'] = mean_signed[regime][index]
            for first, second in COMPARISONS:
                result[f'{first}_minus_{second}_mae'] = result[f'{first}_mae'] - result[f'{second}_mae']
            results.append(result)
    return results


def main():
    closes, checksum = load_closes()
    results = []
    for split, (directory, counts) in SPLITS.items():
        results.extend(summarize(split, directory, counts, closes, checksum))
    with OUTPUT.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(results[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)
    print(f'Wrote {len(results)} verified regime summaries to {OUTPUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
