import json
import unittest
from app import TestTracker


class TestAutomatedTestTracker(unittest.TestCase):
    def setUp(self):
        self.tracker = TestTracker()

    def test_add_valid_result(self):
        entry = self.tracker.add_result("test_login", "pass", 145.678)
        self.assertEqual(entry["test_name"], "test_login")
        self.assertEqual(entry["status"], "PASS")
        self.assertEqual(entry["duration_ms"], 145.68)

    def test_invalid_status_raises_error(self):
        with self.assertRaises(ValueError):
            self.tracker.add_result("test_login", "UNKNOWN", 50.0)

    def test_negative_duration_raises_error(self):
        with self.assertRaises(ValueError):
            self.tracker.add_result("test_login", "PASS", -10.0)

    def test_summary_and_json_export(self):
        self.tracker.add_result("test_1", "PASS", 100.0)
        self.tracker.add_result("test_2", "FAIL", 200.0)
        summary = self.tracker.get_summary()
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["pass_rate"], 50.0)
        exported = json.loads(self.tracker.export_json())
        self.assertEqual(len(exported["results"]), 2)

    def test_filter_by_status(self):
        self.tracker.add_result("test_1", "PASS", 100.0)
        self.tracker.add_result("test_2", "FAIL", 200.0)
        self.tracker.add_result("test_3", "PASS", 150.0)
        failed_tests = self.tracker.filter_by_status("FAIL")
        self.assertEqual(len(failed_tests), 1)
        self.assertEqual(failed_tests[0]["test_name"], "test_2")

    def test_meets_release_gate_exact_threshold(self):
        for i in range(4):
            self.tracker.add_result(f"pass_{i}", "PASS", 50.0)
        self.tracker.add_result("fail_1", "FAIL", 50.0)
        self.assertTrue(self.tracker.meets_release_gate(80.0))


if __name__ == "__main__":
    unittest.main()
