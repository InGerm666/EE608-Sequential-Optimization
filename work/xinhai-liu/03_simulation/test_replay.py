"""Regression checks for the replay protocol and the example policy."""

import unittest
from itertools import combinations

from demo import STARTS, gp_lcb
from replay import GRID, Reading, evaluate, load_sweeps, replay


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sweeps = load_sweeps()
        cls.main = cls.sweeps[40, 125]

    def test_known_trace_and_fixed_budget(self):
        path = replay(self.main, STARTS, gp_lcb, 6)
        self.assertEqual(path[3:], (20.135, 23.805, 31.145, 18.300, 21.970, 25.640))
        rows = evaluate(self.main, path)
        self.assertEqual([r["hit"] for r in rows], [False] * 5 + [True, True])
        self.assertAlmostEqual(rows[1]["gap_pct"], 3.156, places=3)
        self.assertEqual(rows[-1]["recommended_field"], 50)
        self.assertEqual(rows[-1]["gap_pct"], 0)

    def test_no_lookahead_at_any_step(self):
        path = replay(self.main, STARTS, gp_lcb)
        for n in range(3, len(GRID)):
            # Perturb every unqueried score and error, including the next query.
            altered = {p: r if p in path[:n] else Reading(r.field, 200 + p, 99)
                       for p, r in self.main.items()}
            self.assertEqual(replay(altered, STARTS, gp_lcb, n - 2), path[:n + 1])

    def test_visible_scores_affect_selection(self):
        altered = self.main.copy()
        altered[STARTS[0]] = altered[STARTS[0]]._replace(score_nm=180)
        self.assertNotEqual(replay(altered, STARTS, gp_lcb, 1)[-1], 20.135)

    def test_policy_gets_snapshots_and_only_requested_fields_are_read(self):
        reads, snapshots = [], []

        class TrackedSweep(dict):
            def __getitem__(self, power):
                reads.append(power)
                return super().__getitem__(power)

        def choose(seen, remaining):
            self.assertEqual(tuple(seen), tuple(reads))
            self.assertEqual(set(remaining), set(GRID) - set(seen))
            snapshots.append(seen)
            return max(remaining)

        path = replay(TrackedSweep(self.main), STARTS, choose, 2)
        self.assertEqual(tuple(reads), path)
        self.assertEqual([len(s) for s in snapshots], [3, 4])

    def test_invalid_inputs_and_choices(self):
        for starts in (STARTS[:2], (10.96, 10.96, 14.63), (1, 2, 3)):
            with self.assertRaises(ValueError):
                replay(self.main, starts, gp_lcb)
        for budget in (-1, 12, 1.5):
            with self.assertRaises(ValueError):
                replay(self.main, STARTS, gp_lcb, budget)
        for bad in (STARTS[0], 20.5, None):
            with self.assertRaises(ValueError):
                replay(self.main, STARTS, lambda seen, remaining: bad)

    def test_all_starts_and_conditions(self):
        for sweep in self.sweeps.values():
            initial_hits = 0
            for start in combinations(GRID, 3):
                path = replay(sweep, start, lambda seen, remaining: max(remaining))
                self.assertEqual(sorted(path), list(GRID))
                rows = evaluate(sweep, path)
                initial_hits += rows[0]["hit"]
                self.assertEqual(len(rows), 12)
                self.assertEqual(rows[-1]["gap_pct"], 0)
            self.assertEqual(initial_hits, 78)  # Choose two other powers from 13.

    def test_no_queries_and_tied_minima(self):
        sweep = self.main.copy()
        for p in STARTS[:2]:
            sweep[p] = sweep[p]._replace(score_nm=1)
        path = replay(sweep, STARTS[::-1], self.fail, 0)
        row, = evaluate(sweep, path)
        self.assertTrue(row["hit"])
        self.assertEqual(row["recommended_power_W"], min(STARTS))
        self.assertEqual(row["additional_trials"], 0)


if __name__ == "__main__":
    unittest.main()
