"""Check recursion, raw-unit feedback, training-only scaling, and penalty selection."""
import csv
import json
import unittest
from pathlib import Path

import numpy as np
from check_evaluation import ALPHAS, HORIZONS
from train_ridge import fit_model, rollout, load_design, CUTOFF, LAG

REPORTS = Path(__file__).resolve().parents[1] / 'reports/ridge_validation'


class SumModel:
    def predict(self, x):
        return x.sum(axis=1)


class RidgeTests(unittest.TestCase):
    def test_hand_computable_recursive_feedback(self):
        x = np.array([[1., 2.], [2., 3.]])
        original = x.copy()
        np.testing.assert_array_equal(rollout(SumModel(), x, 3), [[3, 5, 8], [5, 8, 13]])
        np.testing.assert_array_equal(x, original)

    def test_scaling_fitted_only_on_training(self):
        x = np.array([[1., 10.], [2., 20.], [3., 30.], [4., 40.]])
        model = fit_model(x, np.array([2., 4., 6., 8.]), 1.)
        scaler = model.named_steps['standardscaler']
        before = scaler.mean_.copy()
        np.testing.assert_allclose(before, [2.5, 25.])
        model.predict(np.array([[1000., 2000.]]))
        np.testing.assert_array_equal(before, scaler.mean_)
        self.assertEqual(scaler.n_samples_seen_, 4)

    def test_rollout_matches_manual_raw_feedback(self):
        x = np.array([[1., 2.], [2., 4.], [4., 8.], [8., 16.]])
        model = fit_model(x, np.array([4., 8., 16., 32.]), 1.)
        first = model.predict([[8., 16.]])[0]
        second = model.predict([[16., first]])[0]
        np.testing.assert_allclose(rollout(model, [8., 16.], 2), [[first, second]])

    def test_zero_penalty_is_ordinary_least_squares(self):
        rng = np.random.default_rng(538)
        x = rng.normal(size=(200, 5)).cumsum(axis=1) + 20  # correlated, lag-like columns
        y = x @ np.array([.1, -.2, .3, .05, .7]) + rng.normal(size=200)
        model = fit_model(x, y, 0.0)
        z = (x - x.mean(axis=0)) / x.std(axis=0)
        beta = np.linalg.lstsq(np.column_stack((np.ones(len(z)), z)), y, rcond=None)[0]
        np.testing.assert_allclose(model.named_steps['ridge'].coef_, beta[1:], rtol=1e-9, atol=1e-10)
        np.testing.assert_allclose(model.named_steps['ridge'].intercept_, beta[0], rtol=1e-9)

    def test_saved_penalties_are_own_horizon_argmins(self):
        if not (REPORTS / 'run.json').exists():
            self.skipTest('run scripts/train_ridge.py first')
        models = json.loads((REPORTS / 'run.json').read_text())['models']
        with (REPORTS / 'candidate_scores.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual({float(r['alpha']) for r in rows}, set(ALPHAS))
        for strategy in ('recursive', 'direct'):
            for h in HORIZONS:
                cell = [r for r in rows if r['strategy'] == strategy and int(r['target_horizon']) == h]
                self.assertEqual(len(cell), len(ALPHAS))
                best = min(cell, key=lambda r: (float(r['selection_mae']), -float(r['alpha'])))
                saved = models[f'{strategy}_{h}']
                self.assertEqual(saved['alpha'], float(best['alpha']))
                self.assertEqual(saved['training_horizon'], 1 if strategy == 'recursive' else h)

    def test_date_boundaries_and_common_sample(self):
        _, _, close, sessions, origins, fitting, training, xv = load_design()
        self.assertEqual(len(origins), 1240)
        self.assertEqual(xv.shape, (1240, LAG))
        self.assertLessEqual(max(close).year, 2020)
        self.assertEqual(str(sessions[origins[0] + 10]), '2016-01-15')
        self.assertIn(10, fitting)
        for h, indices in fitting.items():
            self.assertTrue(all(sessions[i+h] <= CUTOFF for i in indices))
            self.assertEqual(training[h][0].shape[1], LAG)


if __name__ == '__main__':
    unittest.main()
