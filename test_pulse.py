import os
import tempfile
import unittest

from metrics import load_events, weekly_series, trend_slope
from lifecycle import classify
from digest import build_digest


def rows(actives, returning_share):
    return [{"week": w, "active": a, "new": 0, "returning": int(a * returning_share),
             "returning_share": returning_share} for w, a in enumerate(actives)]


class TestMetrics(unittest.TestCase):
    def test_weekly_series_counts_new_and_returning(self):
        events = [("u1", "f", 0), ("u2", "f", 1),      # week 0
                  ("u1", "f", 8), ("u3", "f", 9)]      # week 1: u1 returns, u3 new
        s = weekly_series(events, 2)["f"]
        self.assertEqual(s[0]["active"], 2)
        self.assertEqual(s[1]["returning"], 1)
        self.assertEqual(s[1]["new"], 1)

    def test_trend_slope_positive_for_growth(self):
        self.assertGreater(trend_slope(rows([10, 12, 15, 18], 0.5)), 0)

    def test_csv_roundtrip(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("user_id,feature,day\nu1,f,0\nu1,f,8\n")
            path = f.name
        try:
            self.assertEqual(len(load_events(path)), 2)
        finally:
            os.unlink(path)


class TestLifecycle(unittest.TestCase):
    def test_growth_is_growing(self):
        self.assertEqual(classify(rows([10, 13, 17, 22], 0.6))["state"], "GROWING")

    def test_flat_with_habit_is_plateaued(self):
        self.assertEqual(classify(rows([40, 40, 41, 40], 0.6))["state"], "PLATEAUED")

    def test_flat_without_habit_is_stalled(self):
        self.assertEqual(classify(rows([40, 40, 41, 40], 0.1))["state"], "STALLED")

    def test_no_pulse_is_abandoned(self):
        self.assertEqual(classify(rows([30, 10, 5, 2], 0.0))["state"], "ABANDONED")


class TestDigest(unittest.TestCase):
    def test_digest_contains_sections_and_evidence(self):
        series = {"hit": rows([10, 13, 17, 22], 0.6),
                  "dead": rows([30, 10, 5, 2], 0.0)}
        d = build_digest(series, week=4)
        self.assertIn("Working, protect it", d)
        self.assertIn("Stop pretending", d)
        self.assertIn("active=22", d)


if __name__ == "__main__":
    unittest.main()
