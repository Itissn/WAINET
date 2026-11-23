import tempfile
import unittest
from pathlib import Path

from analysis.review_capacity import SOURCE, arrivals, load_templates, review_queues


class ReviewCapacityTests(unittest.TestCase):
    def test_only_analyzed_cases_join_and_unused_capacity_expires(self):
        cases = [
            {"day": 2, "analysis_status": "analyzed"},
            {"day": 2, "analysis_status": "analyzed"},
            {"day": 2, "analysis_status": "analyzed"},
            {"day": 2, "analysis_status": "failed"},
            {"day": 3, "analysis_status": "pending"},
        ]
        rows = list(review_queues(iter(cases), days=3, capacities=(2,)))
        self.assertEqual([row["arrivals"] for row in rows], [0, 4, 1])
        self.assertEqual([row["completed"] for row in rows], [0, 2, 1])
        self.assertEqual([row["end_backlog"] for row in rows], [0, 1, 0])

    def test_reference_workloads_are_repeatable_and_conserve_review_cases(self):
        templates = load_templates(SOURCE)
        cases = list(arrivals(templates, seed=42))
        self.assertEqual(cases, list(arrivals(templates, seed=42)))
        self.assertEqual(len({case["case_id"] for case in cases}), 133)
        self.assertTrue(all(case["synthetic"] for case in cases))
        queues = list(review_queues(cases))
        for capacity, final_backlog in [(2, 53), (4, 6)]:
            rows = [row for row in queues if row["reviews_per_day"] == capacity]
            self.assertEqual(sum(row["entering_review"] for row in rows), 112)
            self.assertEqual(rows[-1]["end_backlog"], final_backlog)
            self.assertEqual(sum(row["completed"] for row in rows) + final_backlog, 112)

    def test_source_must_contain_only_synthetic_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.csv"
            path.write_text("id,synthetic,analysis_status\nreal,0,analyzed\n", encoding="utf8")
            with self.assertRaisesRegex(ValueError, "synthetic"):
                load_templates(path)
