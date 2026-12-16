"""Check virtual observations, lookahead quadrature, and the figure source tables."""

import csv
import unittest
from unittest.mock import patch

import numpy as np

import policies
from policies import PROB, Z, ei, future_ei, make_policy
from run_batch import BASE, CONDITIONS, EXAMPLE, GRID, INTERP, OUT, measurements, replay
from summarize import FIVE, SIX, SEVEN, b90


class BatchTests(unittest.TestCase):
    def test_virtual_points_are_frozen(self):
        sweep = measurements(1)[CONDITIONS[0]]
        with patch.object(policies, "posterior", wraps=policies.posterior) as fit:
            path = replay(sweep, EXAMPLE, make_policy(GRID, INTERP))
        self.assertEqual(sorted(path), list(GRID))
        vx, vy, ve = fit.call_args_list[0].args[-1]
        np.testing.assert_allclose(vx, [1.5, 2.5])
        scores = [sweep[p].score_nm for p in EXAMPLE]
        np.testing.assert_allclose(vy, [(a+b)/2 for a,b in zip(scores, scores[1:])])
        np.testing.assert_allclose(ve, max(sweep[p].se_nm for p in EXAMPLE) * 2)
        for i, call in enumerate(fit.call_args_list):
            self.assertEqual(len(call.args[1]), i+3)
            self.assertIs(call.args[-1][1], vy)

    def test_future_ei_matches_scalar_conditioning(self):
        mu = np.array([1., 2., 3.])
        cov = np.array([[2., .3, -.1], [.3, 1., .25], [-.1, .25, .7]])
        sd = np.sqrt(np.diag(cov))
        predicted = future_ei(mu, cov, sd, 1.5)
        for i in range(3):
            total = 0
            for z, prob in zip(Z, PROB):
                outcome = mu[i] + z * sd[i]
                values = []
                for j in range(3):
                    if i != j:
                        mean = mu[j] + cov[j,i] / cov[i,i] * (outcome - mu[i])
                        std = np.sqrt(cov[j,j] - cov[j,i]**2 / cov[i,i])
                        values.append(ei(mean, std, min(1.5, outcome)))
                total += prob * max(values)
            self.assertAlmostEqual(predicted[i], total)

    def test_example_log(self):
        with (OUT / "predictions.csv").open() as f:
            rows = [r for r in csv.DictReader(f) if r["frequency_kHz"] == "40" and
                    r["spot_um"] == "125" and r["method"] == BASE.method and
                    all(float(r[k]) == getattr(BASE,k) for k in BASE._fields[1:])]
        self.assertEqual(len(rows), 66)
        chosen = [float(r["power_W"]) for r in rows if r["chosen"] == "True"]
        self.assertEqual(chosen[:5], [20.135,23.805,31.145,18.300,21.970])

    def test_tables(self):
        with (FIVE / "05_convergence.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 6*6*2*12)
        for i in range(0,len(rows),12):
            group = rows[i:i+12]
            threshold = next(int(r["additional_trials"]) for r in group
                             if 10*int(r["hit_count"]) >= 9*int(r["starts"]))
            self.assertEqual(threshold, int(group[0]["b90_extra"]))
        with (SIX / "06_interpolation.csv").open() as f:
            for r in csv.DictReader(f):
                self.assertEqual(sum(int(r[k]) for k in ("faster","tied","slower")), int(r["starts"]))
        with (SEVEN / "07_sensitivity.csv").open() as f:
            cells = list(csv.DictReader(f))
        self.assertEqual(len(cells), 6*2*15)
        self.assertEqual(b90([0]*327 + [1]*37), 1)
        self.assertEqual(b90([0]*328 + [1]*36), 0)


if __name__ == "__main__":
    unittest.main()
