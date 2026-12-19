import json
import unittest
from review import ROOT, review


class ExtractionTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / "corrected.json").read_text())

    def test_merged_visits(self):
        issues, results = review(json.loads((ROOT / "merged.json").read_text()))
        self.assertEqual(len(issues), 4)
        self.assertIn("T1b: missing row", issues)
        self.assertIn("T1a.n_a: expected 50, got 48", issues)
        self.assertFalse(results)

    def test_row_order_irrelevant(self):
        issues, results = review(self.rows[::-1])
        self.assertFalse(issues)
        self.assertAlmostEqual(results[4], 4.0)
        self.assertAlmostEqual(results[12], 7.5)

    def test_bad_candidates_withhold_calculations(self):
        for value in [[], {}, [None], self.rows * 2, self.rows + [{"row": "X"}]]:
            with self.subTest(candidate=value):
                issues, results = review(value)
                self.assertTrue(issues)
                self.assertFalse(results)

    def test_changed_visit_or_denominator(self):
        for field, value in [("week", 12), ("n_a", 0), ("a", "12"), ("b", 10.0)]:
            with self.subTest(field=field):
                candidate = [dict(self.rows[0], **{field: value}), self.rows[1]]
                self.assertTrue(review(candidate)[0])
