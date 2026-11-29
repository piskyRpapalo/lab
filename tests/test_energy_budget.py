import unittest
from meta_harness.energy_budget import calculate


class EnergyBudgetTests(unittest.TestCase):
    def calc(self, **changes):
        args = dict(scope="package", idle_uj=2_000_000, work_uj=5_000_000,
                    idle_ms=1000, work_ms=1000, completed=2,
                    uncertainty_uj=100_000, evidence_verified=True)
        return calculate(**(args | changes))

    def test_arithmetic(self):
        r = self.calc()
        self.assertEqual(r["state"], "CALCULATED")
        self.assertEqual((r["idle_w"], r["gross_j"], r["gross_j_per_completion"],
                          r["net_j_per_completion"], r["net_uncertainty_j_per_completion"]),
                         (2, 5, 2.5, 1.5, .05))

    def test_scopes(self):
        for s in ("package", "board", "wall"):
            self.assertEqual(self.calc(scope=s)["scope"], s)
        self.assertEqual(self.calc(scope="unknown")["cause"], "scope_unknown")

    def test_unverified(self):
        for value in (False, None, 1):
            self.assertEqual(self.calc(evidence_verified=value)["cause"], "evidence_not_verified")

    def test_bad_values(self):
        for field in ("idle_uj", "work_uj", "idle_ms", "work_ms", "completed", "uncertainty_uj"):
            for value in (-1, True, float("nan"), 2**63, "1"):
                with self.subTest(field=field, value=value):
                    self.assertEqual(self.calc(**{field: value})["cause"], "invalid_measurement")

    def test_window(self):
        for patch in ({"idle_ms": 0, "work_ms": 0}, {"work_ms": 999}):
            self.assertEqual(self.calc(**patch)["cause"], "control_window_invalid")

    def test_zero_completions(self):
        r = self.calc(completed=0)
        self.assertEqual((r["cause"], r["gross_j"]), ("no_verified_completion", 5))
        self.assertNotIn("net_j_per_completion", r)

    def test_unresolved_net(self):
        for work in (1_000_000, 2_000_000, 2_100_000):
            r = self.calc(work_uj=work)
            self.assertEqual(r["cause"], "net_not_resolved")
            self.assertNotIn("net_j_per_completion", r)

    def test_just_above_uncertainty(self):
        self.assertEqual(self.calc(work_uj=2_100_001)["state"], "CALCULATED")
