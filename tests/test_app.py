import json
import unittest
from app import TestTracker


class TestAutomatedTestTracker(unittest.TestCase):
    def setUp(self):
        self.tracker = TestTracker()

    def test_add_result_normalizes_input(self):
        entry = self.tracker.add_result("  test_login  ", " pass ", 45.678)
        self.assertEqual(entry["test_name"], "test_login")
        self.assertEqual(entry["status"], "PASS")
        self.assertEqual(entry["duration_ms"], 45.68)

    def test_add_result_empty_name_raises(self):
        with self.assertRaises(ValueError):
            self.tracker.add_result("   ", "PASS", 10.0)

    def test_add_result_invalid_status_raises(self):
        with self.assertRaises(ValueError):
            self.tracker.add_result("test_invalid", "UNKNOWN", 10.0)

    def test_add_result_negative_duration_raises(self):
        with self.assertRaises(ValueError):
            self.tracker.add_result("test_neg", "PASS", -5.0)

    def test_get_summary_counts_and_pass_rate(self):
        self.tracker.add_result("t1", "PASS", 10)
        self.tracker.add_result("t2", "PASS", 20)
        self.tracker.add_result("t3", "FAIL", 30)
        self.tracker.add_result("t4", "SKIP", 0)
        summary = self.tracker.get_summary()
        self.assertEqual(summary["total"], 4)
        self.assertEqual(summary["passed"], 2)
        self.assertEqual(summary["failed"], 1)
        self.assertEqual(summary["skipped"], 1)
        self.assertEqual(summary["pass_rate"], 50.0)

    def test_get_summary_empty(self):
        summary = self.tracker.get_summary()
        self.assertEqual(summary["total"], 0)
        self.assertEqual(summary["pass_rate"], 0.0)

    def test_filter_by_status_case_insensitive(self):
        self.tracker.add_result("t1", "PASS", 10)
        self.tracker.add_result("t2", "FAIL", 20)
        self.tracker.add_result("t3", "FAIL", 30)
        failed = self.tracker.filter_by_status(" fail ")
        self.assertEqual(len(failed), 2)
        self.assertTrue(all(r["status"] == "FAIL" for r in failed))

    def test_filter_by_status_invalid_raises(self):
        with self.assertRaises(ValueError):
            self.tracker.filter_by_status("ERROR")

    def test_meets_release_gate_exact_threshold(self):
        for i in range(4):
            self.tracker.add_result(f"pass_{i}", "PASS", 10)
        self.tracker.add_result("fail_1", "FAIL", 10)
        self.assertTrue(self.tracker.meets_release_gate(80.0))
        self.assertFalse(self.tracker.meets_release_gate(85.0))

    def test_meets_release_gate_empty_and_invalid_threshold(self):
        self.assertFalse(self.tracker.meets_release_gate(80.0))
        with self.assertRaises(ValueError):
            self.tracker.meets_release_gate(105.0)

    def test_export_json_structure(self):
        self.tracker.add_result("t1", "PASS", 12.5)
        parsed = json.loads(self.tracker.export_json())
        self.assertIn("summary", parsed)
        self.assertIn("results", parsed)
        self.assertEqual(parsed["summary"]["passed"], 1)

    def test_generate_dashboard_contains_gate_and_tests(self):
        self.tracker.add_result("test_checkout_flow", "PASS", 55.0)
        html = self.tracker.generate_dashboard(80.0)
        self.assertIn("RELEASE GATE: APPROVED", html)
        self.assertIn("test_checkout_flow", html)


if __name__ == "__main__":
    unittest.main()
