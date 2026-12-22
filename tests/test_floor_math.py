"""Regression checks for the graphs, the game inputs and the comparison in S09."""

import unittest

import numpy as np

from shared.components import make_sampled_curve
from videos.floor import math_utils as math
from videos.floor.formulae import NORMAL_INPUT, ODE_INPUT


class FloorTests(unittest.TestCase):
    def test_finnley_correction(self):
        self.assertAlmostEqual(math.finnley_1(0.25), -0.004146609407, places=10)
        self.assertEqual(math.finnley_1(0.0), -0.5)  # Continuous extension.
        self.assertAlmostEqual(math.floor_final_4x(0.001), -0.2843975831, places=9)
        self.assertEqual(math.floor_final_4x(0.0), -0.5)
        self.assertGreater(abs(math.floor_single_sign(0.00578, 60)
                               - math.floor_final_4x(0.00578, 60)), 0.12)

    def test_summary_grid(self):
        x = np.arange(-25, 25)[:, None] + np.linspace(0.05, 0.95, 10001)
        # Scene values are rounded to six decimal places.
        cases = [
            (math.floor_fourier, (60,), 0.016656),
            (math.floor_sigmoid_sum, (100, -25, 25), 0.006693),
            (math.finnley_1, (), 0.006233),
            (math.finnley_2, (), 0.003101),
            (math.floor_cot_continuous, (0.0007,), 0.000895),
            (math.floor_final_4x, (500,), 0.000485),
            (math.rademacher_floor, (5, 60, True, 32), 0.000084),
        ]
        target = np.floor(x)
        for function, params, reference in cases:
            with self.subTest(method=function.__name__):
                error = np.max(np.abs(function(x, *params) - target))
                self.assertEqual(round(float(error), 6), reference)
        err = np.max(np.abs(math.fixed_point_iter(x, 6) - target))
        self.assertAlmostEqual(err, 7.8e-12, delta=0.1e-12)

    def test_cotangent_and_step_limit(self):
        for eps in (0.25, 0.02, 0.0001, 0.0007):
            angle = np.arccos(1 / (1 + eps)) / 2
            peak = 1 / np.sqrt(eps * (2 + eps))
            self.assertAlmostEqual(math.cot_continuous(angle, eps), peak)
            self.assertEqual(math.cot_continuous(0, eps), 0)
        h = math.GW_STEP_SIZE / 2**10
        self.assertLessEqual(h, math.GW_MIN_X_STEP)
        self.assertGreater(h * 2, math.GW_MIN_X_STEP)
        self.assertAlmostEqual(np.sqrt(math.GW_MAX_STEP_DIST_SQ / h**2 - 1), 3238.17, places=2)
        for m, stop in [(3200, "boundary"), (3240, "steepness")]:
            *_, reason = math.simulate_gw1_normal(lambda x: m*x, 0, 0)
            self.assertEqual(reason, stop)

    def test_first_and_second_order(self):
        x = np.linspace(0, 1, 10001)
        for a in (0.01, 0.06):
            rise = np.trapezoid(math.ode_y1_lorentzian(x, a), x)
            self.assertAlmostEqual(rise, 1 / np.sqrt(1 + a*a), places=10)
        h = 1e-6
        dy = (math.ode_y1_gaussian(x + h, .18) - math.ode_y1_gaussian(x - h, .18)) / (2*h)
        np.testing.assert_allclose(dy, math.ode_y2_gaussian(x, .18), atol=1e-6)

    def test_binary_carry(self):
        h, m = 1e-6, 40
        slopes = []
        for k in range(3):
            vals = math.rademacher_term(np.array([4-h, 4+h]), k, m)
            slopes.append((vals[1] - vals[0]) / (2*h))
        np.testing.assert_allclose(np.array(slopes) * 4 / (np.pi * m), [-1, -2, 4], rtol=1e-7)
        self.assertAlmostEqual(math.rademacher_floor(4, n=2, M=m, shift=0), 3.5)
        self.assertAlmostEqual(math.rademacher_floor(0, n=2, M=m, shift=0), 3.5)

    def test_numeric_game_inputs(self):
        self.assertEqual((NORMAL_INPUT.count("x"), len(NORMAL_INPUT), len(ODE_INPUT)), (4, 77, 24))
        self.assertNotIn("M", NORMAL_INPUT)
        self.assertNotIn("a", ODE_INPUT)

    def test_gaps_and_clipping(self):
        class Axes:
            y_range = (-1, 1, 1)

            @staticmethod
            def c2p(x, y):
                return np.array([x, y, 0], float)

        for top in (2, np.nan):
            curve = make_sampled_curve(Axes(), np.arange(5), np.array([0, .5, top, .5, 0]))
            runs = curve.get_subpaths()
            self.assertEqual(len(runs), 2)
            self.assertLess(runs[0][-1][0], runs[1][0][0])
            self.assertTrue(np.all(np.abs(curve.points[:, 1]) <= 1))
        across = make_sampled_curve(Axes(), np.array([0, 4]), np.array([-2, 2]))
        np.testing.assert_allclose(across.points[[0, -1]], [[1, -1, 0], [3, 1, 0]])


if __name__ == "__main__":
    unittest.main()
