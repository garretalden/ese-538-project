import unittest

import numpy as np

from bootstrap_validation import block_starts, bootstrap, prepare


class BootstrapTests(unittest.TestCase):
    def test_blocks_respect_gaps_and_short_runs(self):
        sessions = ['a', 'b', 'c', 'd', 'e', 'f', 'g']
        origins = ['a', 'b', 'c', 'e', 'f', 'g']
        np.testing.assert_array_equal(block_starts(origins, sessions, 2), [0, 1, 3, 4])
        self.assertEqual(len(block_starts(origins, sessions, 4)), 0)
        self.assertIsNone(bootstrap(np.ones((6, 1)), np.array([], dtype=int), 4, 3, np.random.default_rng(1)))

    def test_pairing_truncation_and_reproducibility(self):
        errors = np.column_stack((np.arange(5), np.arange(5) + 2))
        starts = np.array([0, 1, 2])
        a = bootstrap(errors, starts, 3, 50, np.random.default_rng(538))
        b = bootstrap(errors, starts, 3, 50, np.random.default_rng(538))
        np.testing.assert_array_equal(a, b)
        np.testing.assert_allclose(a[:, 1] - a[:, 0], 2)
        self.assertEqual(a.shape, (50, 2))

    def test_validation_rejects_duplicates_and_mismatches(self):
        rows, metrics = [], []
        for strategy in ('persistence', 'recursive', 'direct'):
            for horizon in (5, 10, 20):
                rows.append(dict(strategy=strategy, horizon=horizon, origin='2020-01-01', target_date='2020-02-01', actual=2, prediction=1, absolute_error=1))
                metrics.append(dict(strategy=strategy, horizon=horizon, cases=1, mae=1))
        prepare(rows, metrics)
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            prepare(rows + [rows[0]], metrics)
        with self.assertRaisesRegex(ValueError, 'identical'):
            prepare(rows[:-1], metrics)
        rows[-1]['actual'] = 3
        rows[-1]['absolute_error'] = 2
        with self.assertRaisesRegex(ValueError, 'Inconsistent target'):
            prepare(rows, metrics)


if __name__ == '__main__':
    unittest.main()
