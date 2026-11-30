import unittest, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from research_agent.dcf import DCFInputs, run_dcf, capm, sensitivity


class TestDCF(unittest.TestCase):
    def setUp(self):
        self.i = DCFInputs(100, [0.1, 0.1], 0.1, 0.02, 50, 10)

    def test_values(self):
        r = run_dcf(self.i)
        self.assertAlmostEqual(r.fcf_forecast[1], 121.0)
        tv = 121 * 1.02 / 0.08
        ev = 110 / 1.1 + 121 / 1.21 + tv / 1.21
        self.assertAlmostEqual(r.enterprise_value, ev, places=6)
        self.assertAlmostEqual(r.value_per_share, (ev - 50) / 10, places=6)

    def test_guard(self):
        with self.assertRaises(ValueError):
            run_dcf(DCFInputs(100, [0.1], 0.02, 0.03, 0, 1))

    def test_capm(self):
        self.assertAlmostEqual(capm(0.04, 1.2, 0.05), 0.10)

    def test_sensitivity_monotonic(self):
        g = sensitivity(self.i, [0.09, 0.10, 0.11], [0.02])
        self.assertTrue(g[0][0] > g[1][0] > g[2][0])


if __name__ == "__main__":
    unittest.main()
