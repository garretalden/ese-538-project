"""Check the final refit boundary without scoring the held-out VIX data."""

import unittest
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from audit_final_test import audit_predictions, audit_refit
from bootstrap_validation import read_csv
from score_final_test import (
    REFIT_CUTOFF,
    eligible_indices,
    fitted_parameters,
    refit_models,
    score,
    write_results,
)


class FinalTestScorerTests(unittest.TestCase):
    def test_cutoff_fixed_fits_and_origin_inputs(self):
        sessions = [REFIT_CUTOFF + timedelta(days=i) for i in range(-119, 41)]
        prices = 25 + np.random.default_rng(538).normal(size=len(sessions))
        close = dict(zip(sessions, prices))
        fitting, origins = eligible_indices(sessions, close.keys())
        self.assertEqual(sessions[origins[0]], REFIT_CUTOFF)
        for h, indices in fitting.items():
            self.assertEqual(sessions[indices[-1] + h], REFIT_CUTOFF)
            self.assertTrue(all(sessions[i + h] <= REFIT_CUTOFF for i in indices))

        changed = close | {sessions[origins[1]]: close[sessions[origins[1]]] + 5}
        models = refit_models(close, sessions, fitting)
        changed_models = refit_models(changed, sessions, fitting)
        parameters = fitted_parameters(models, sessions, fitting)
        self.assertEqual(parameters, fitted_parameters(changed_models, sessions, fitting))
        self.assertEqual(len(models), 5)
        metrics, predictions = score(close, sessions, origins, models)
        _, changed_predictions = score(changed, sessions, origins, changed_models)
        self.assertEqual(parameters, fitted_parameters(models, sessions, fitting))
        self.assertEqual(len(predictions), len(origins) * 9)
        for original, updated in zip(predictions, changed_predictions):
            if original['origin'] == REFIT_CUTOFF:
                self.assertEqual(original['prediction'], updated['prediction'])
            if original['origin'] == sessions[origins[1]]:
                if original['strategy'] == 'persistence':
                    self.assertAlmostEqual(updated['prediction'] - original['prediction'], 5)
                else:
                    self.assertNotAlmostEqual(original['prediction'], updated['prediction'])

        with TemporaryDirectory() as temporary:
            output = Path(temporary) / 'scores'
            write_results(output, metrics, predictions, {'models': parameters})
            self.assertEqual(len(read_csv(output / 'predictions.csv')), len(predictions))
            self.assertEqual(len(read_csv(output / 'metrics.csv')), len(metrics))
            self.assertTrue((output / 'run.json').is_file())

    def test_missing_session_excludes_origins_across_all_horizons(self):
        sessions = [REFIT_CUTOFF + timedelta(days=i) for i in range(-60, 61)]
        available = set(sessions) - {REFIT_CUTOFF + timedelta(days=20)}
        _, origins = eligible_indices(sessions, available)
        self.assertEqual([sessions[i] for i in origins], [REFIT_CUTOFF + timedelta(days=40)])

    def test_independent_audit_replays_exports_and_rejects_leakage(self):
        sessions = [REFIT_CUTOFF + timedelta(days=i) for i in range(-119, 41)]
        close = dict(zip(sessions, 25 + np.random.default_rng(539).normal(size=len(sessions))))
        available = set(close)
        fitting, origins = eligible_indices(sessions, available)
        models = refit_models(close, sessions, fitting)
        parameters = fitted_parameters(models, sessions, fitting)
        metrics, predictions = score(close, sessions, origins, models)
        with TemporaryDirectory() as temporary:
            output = Path(temporary) / 'scores'
            write_results(output, metrics, predictions, {'models': parameters})
            rows = read_csv(output / 'predictions.csv')

        self.assertEqual(audit_refit(parameters, close, sessions, available),
                         {h: len(indices) for h, indices in fitting.items()})
        self.assertEqual(audit_predictions(rows, parameters, close, sessions, available), len(origins))
        for field, value, message in (
            ('last_training_target', '2021-01-01', 'refit label after 2020'),
            ('mean', [0.0] * 20, 'scaler means differ'),
            ('scale', [1.0] * 20, 'scaler scales differ'),
            ('coefficient', [0.0] * 20, 'coefficients differ'),
        ):
            with self.subTest(field=field):
                altered = deepcopy(parameters)
                altered['recursive_20'][field] = value
                with self.assertRaisesRegex(ValueError, message):
                    audit_refit(altered, close, sessions, available)
        for field, value, message in (
            ('target_date', '2020-12-31', 'target outside 2021–2025'),
            ('target_date', '2026-01-01', 'target outside 2021–2025'),
            ('target_date', '2021-01-06', 'unexpected origin or target date'),
            ('prediction', '999', 'saved parameters do not reproduce prediction'),
        ):
            with self.subTest(field=field, value=value):
                altered = [dict(rows[0], **{field: value}), *rows[1:]]
                with self.assertRaisesRegex(ValueError, message):
                    audit_predictions(altered, parameters, close, sessions, available)
        with self.assertRaisesRegex(ValueError, 'do not cover every common origin'):
            audit_predictions(rows[:-1], parameters, close, sessions, available)
