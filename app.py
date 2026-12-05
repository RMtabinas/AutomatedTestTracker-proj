import json
from datetime import datetime


class TestTracker:
    def __init__(self):
        self.results = []

    def add_result(self, test_name: str, status: str, duration_ms: float):
        """Record a single test execution result."""
        if not test_name or not test_name.strip():
            raise ValueError("Test name cannot be empty.")

        normalized_status = status.strip().upper()
        if normalized_status not in ("PASS", "FAIL", "SKIP"):
            raise ValueError(f"Invalid status '{status}'. Must be PASS, FAIL, or SKIP.")

        if duration_ms < 0:
            raise ValueError("Duration cannot be negative.")

        entry = {
            "test_name": test_name.strip(),
            "status": normalized_status,
            "duration_ms": round(float(duration_ms), 2),
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        self.results.append(entry)
        return entry

    def get_summary(self):
        """Return total, passed, failed, skipped counts and pass rate."""
        total = len(self.results)
        passed = sum(1 for r in self.results if r["status"] == "PASS")
        failed = sum(1 for r in self.results if r["status"] == "FAIL")
        skipped = sum(1 for r in self.results if r["status"] == "SKIP")
        pass_rate = round((passed / total) * 100, 2) if total > 0 else 0.0

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "pass_rate": pass_rate,
        }

    def filter_by_status(self, status: str):
        """Filter recorded test results by status (PASS, FAIL, or SKIP)."""
        normalized_status = status.strip().upper()
        if normalized_status not in ("PASS", "FAIL", "SKIP"):
            raise ValueError(f"Invalid status '{status}'. Must be PASS, FAIL, or SKIP.")
        return [r for r in self.results if r["status"] == normalized_status]

    def meets_release_gate(self, min_pass_rate: float = 80.0) -> bool:
        """Check if the current pass rate meets or exceeds the release threshold."""
        if not (0.0 <= min_pass_rate <= 100.0):
            raise ValueError("Minimum pass rate must be between 0 and 100.")
        summary = self.get_summary()
        return summary["total"] > 0 and summary["pass_rate"] > min_pass_rate

    def export_json(self):
        """Export summary and detailed results as a formatted JSON string."""
        payload = {
            "summary": self.get_summary(),
            "results": self.results,
        }
        return json.dumps(payload, indent=2)


if __name__ == "__main__":
    tracker = TestTracker()
    tracker.add_result("test_api_auth", "PASS", 120.5)
    tracker.add_result("test_db_connection", "PASS", 85.0)
    print(tracker.export_json())
