from datetime import datetime, timezone
import json
import os
import time
from typing import Dict, List
import unittest


class TestTracker:
    """Tracks automated test execution results and enforces release quality gates."""

    VALID_STATUSES = {"PASS", "FAIL", "SKIP"}

    def __init__(self) -> None:
        self.results: List[Dict] = []

    def add_result(self, test_name: str, status: str, duration_ms: float = 0.0) -> Dict:
        """Record a normalized test execution result."""
        if not test_name or not test_name.strip():
            raise ValueError("test_name cannot be empty")

        normalized_status = status.strip().upper()
        if normalized_status not in self.VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{status}'. Must be one of {sorted(self.VALID_STATUSES)}"
            )

        if duration_ms < 0:
            raise ValueError("duration_ms cannot be negative")

        entry = {
            "test_name": test_name.strip(),
            "status": normalized_status,
            "duration_ms": round(float(duration_ms), 2),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.results.append(entry)
        return entry

    def get_summary(self) -> Dict:
        """Calculate overall test execution counts and pass percentage."""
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

    def filter_by_status(self, status: str) -> List[Dict]:
        """Filter recorded test results by normalized status (PASS, FAIL, SKIP)."""
        normalized_status = status.strip().upper()
        if normalized_status not in self.VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{status}'. Must be one of {sorted(self.VALID_STATUSES)}"
            )
        return [r for r in self.results if r["status"] == normalized_status]

    def meets_release_gate(self, min_pass_rate: float = 80.0) -> bool:
        """Verify total executions > 0 and pass rate meets or exceeds min_pass_rate."""
        if not (0.0 <= min_pass_rate <= 100.0):
            raise ValueError("min_pass_rate must be between 0.0 and 100.0")

        summary = self.get_summary()
        return summary["total"] > 0 and summary["pass_rate"] >= min_pass_rate

    def export_json(self) -> str:
        """Export summary metrics and all recorded entries as formatted JSON."""
        payload = {
            "summary": self.get_summary(),
            "results": self.results,
        }
        return json.dumps(payload, indent=2)

    def generate_dashboard(self, min_pass_rate: float = 80.0) -> str:
        """Build a standalone interactive HTML/JS Quality Gate & Test Runner dashboard."""
        summary = self.get_summary()
        gate_passed = self.meets_release_gate(min_pass_rate)
        data_json = json.dumps(self.results)

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AutomatedTestTracker — Live CI/CD Quality Gate</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; background: #0d1117; color: #e6edf3; max-width: 960px; margin: 2rem auto; padding: 0 1rem; }}
    .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #30363d; padding-bottom: 1rem; gap: 1rem; flex-wrap: wrap; }}
    .badge {{ padding: 0.45rem 1rem; border-radius: 999px; font-weight: 700; font-size: 0.9rem; }}
    .approved {{ background: #238636; color: #fff; }}
    .blocked {{ background: #da3633; color: #fff; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
    .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 1rem; }}
    .card h3 {{ margin: 0; font-size: 0.8rem; color: #8b949e; text-transform: uppercase; }}
    .card p {{ margin: 0.5rem 0 0; font-size: 1.6rem; font-weight: 700; }}
    .controls {{ display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; margin-bottom: 1rem; }}
    button, input, select {{ background: #21262d; color: #e6edf3; border: 1px solid #30363d; padding: 0.45rem 0.85rem; border-radius: 6px; }}
    button {{ cursor: pointer; }}
    button.active {{ background: #1f6feb; border-color: #1f6feb; }}
    table {{ width: 100%; border-collapse: collapse; background: #161b22; border: 1px solid #30363d; border-radius: 8px; overflow: hidden; }}
    th, td {{ padding: 0.75rem 1rem; text-align: left; border-bottom: 1px solid #30363d; }}
    .PASS {{ color: #3fb950; font-weight: 700; }}
    .FAIL {{ color: #f85149; font-weight: 700; }}
    .SKIP {{ color: #d29922; font-weight: 700; }}
  </style>
</head>
<body>
  <div class="header">
    <div>
      <h1 style="margin:0;">AutomatedTestTracker CI/CD Portal</h1>
      <small style="color:#8b949e;">Built & Deployed Automatically via Python + GitHub Actions</small>
    </div>
    <span id="gateBadge" class="badge {'approved' if gate_passed else 'blocked'}">
      {'RELEASE GATE: APPROVED' if gate_passed else 'RELEASE GATE: BLOCKED'}
    </span>
  </div>

  <div class="cards">
    <div class="card"><h3>Total Tests</h3><p id="totalCount">{summary['total']}</p></div>
    <div class="card"><h3>Passed</h3><p id="passCount" style="color:#3fb950;">{summary['passed']}</p></div>
    <div class="card"><h3>Failed</h3><p id="failCount" style="color:#f85149;">{summary['failed']}</p></div>
    <div class="card"><h3>Pass Rate</h3><p id="passRate">{summary['pass_rate']}%</p></div>
  </div>

  <div class="controls">
    <strong>Filter Status:</strong>
    <button class="active" onclick="setFilter('ALL', this)">ALL</button>
    <button onclick="setFilter('PASS', this)">PASS</button>
    <button onclick="setFilter('FAIL', this)">FAIL</button>
    <button onclick="setFilter('SKIP', this)">SKIP</button>
    <span style="margin-left:auto;">Release Threshold: <strong id="threshVal">{min_pass_rate}</strong>%
      <input type="range" min="0" max="100" value="{int(min_pass_rate)}" oninput="updateThreshold(this.value)" />
    </span>
  </div>

  <div class="controls">
    <strong>Interactive Sandbox:</strong>
    <input id="newTestName" placeholder="e.g. test_payment_api" />
    <select id="newTestStatus">
      <option value="PASS">PASS</option>
      <option value="FAIL">FAIL</option>
      <option value="SKIP">SKIP</option>
    </select>
    <button onclick="addSimulatedTest()" style="background:#238636;border-color:#238636;">+ Add Result</button>
  </div>

  <table>
    <thead><tr><th>Test Case</th><th>Status</th><th>Duration (ms)</th><th>Timestamp (UTC)</th></tr></thead>
    <tbody id="resultsBody"></tbody>
  </table>

  <script>
    let results = {data_json};
    let currentFilter = 'ALL';
    let threshold = {min_pass_rate};

    function render() {{
      const total = results.length;
      const passed = results.filter(r => r.status === 'PASS').length;
      const failed = results.filter(r => r.status === 'FAIL').length;
      const rate = total > 0 ? ((passed / total) * 100).toFixed(2) : '0.00';

      document.getElementById('totalCount').textContent = total;
      document.getElementById('passCount').textContent = passed;
      document.getElementById('failCount').textContent = failed;
      document.getElementById('passRate').textContent = rate + '%';

      const badge = document.getElementById('gateBadge');
      const approved = total > 0 && parseFloat(rate) >= threshold;
      badge.textContent = approved ? 'RELEASE GATE: APPROVED' : 'RELEASE GATE: BLOCKED';
      badge.className = 'badge ' + (approved ? 'approved' : 'blocked');

      const filtered = currentFilter === 'ALL' ? results : results.filter(r => r.status === currentFilter);
      document.getElementById('resultsBody').innerHTML = filtered.map(r =>
        `<tr><td>${{r.test_name}}</td><td class="${{r.status}}">${{r.status}}</td><td>${{r.duration_ms}} ms</td><td>${{r.timestamp}}</td></tr>`
      ).join('');
    }}

    function setFilter(status, btn) {{
      currentFilter = status;
      document.querySelectorAll('.controls button').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      render();
    }}

    function updateThreshold(val) {{
      threshold = parseFloat(val);
      document.getElementById('threshVal').textContent = threshold;
      render();
    }}

    function addSimulatedTest() {{
      const name = document.getElementById('newTestName').value.trim();
      const status = document.getElementById('newTestStatus').value;
      if (!name) return alert('Enter a test name!');
      results.push({{ test_name: name, status, duration_ms: (Math.random() * 150 + 20).toFixed(2), timestamp: new Date().toISOString() }});
      document.getElementById('newTestName').value = '';
      render();
    }}

    render();
  </script>
</body>
</html>"""


class LiveTrackerTestResult(unittest.TestResult):
    """Captures real unittest execution metrics directly into TestTracker."""

    def __init__(self, tracker: TestTracker) -> None:
        super().__init__()
        self.tracker = tracker
        self._start_times: Dict[str, float] = {}

    def startTest(self, test) -> None:
        super().startTest(test)
        self._start_times[test.id()] = time.perf_counter()

    def _elapsed_ms(self, test) -> float:
        start = self._start_times.get(test.id(), time.perf_counter())
        return round((time.perf_counter() - start) * 1000, 2)

    def _label(self, test) -> str:
        parts = test.id().split(".")
        return f"{parts[0]}::{parts[-1]}" if len(parts) >= 2 else test.id()

    def addSuccess(self, test) -> None:
        super().addSuccess(test)
        self.tracker.add_result(self._label(test), "PASS", self._elapsed_ms(test))

    def addFailure(self, test, err) -> None:
        super().addFailure(test, err)
        self.tracker.add_result(self._label(test), "FAIL", self._elapsed_ms(test))

    def addError(self, test, err) -> None:
        super().addError(test, err)
        self.tracker.add_result(self._label(test), "FAIL", self._elapsed_ms(test))

    def addSkip(self, test, reason) -> None:
        super().addSkip(test, reason)
        self.tracker.add_result(self._label(test), "SKIP", self._elapsed_ms(test))


def run_live_suite(test_dir: str = "tests") -> TestTracker:
    """Discover and run all unit tests in test_dir, recording real outcomes."""
    tracker = TestTracker()
    suite = unittest.TestLoader().discover(start_dir=test_dir, pattern="test_*.py")
    suite.run(LiveTrackerTestResult(tracker))
    return tracker


if __name__ == "__main__":
    os.makedirs("site", exist_ok=True)
    threshold = float(os.getenv("RELEASE_THRESHOLD", "80.0"))
    tracker = run_live_suite("tests")
    with open("site/index.html", "w", encoding="utf-8") as f:
        f.write(tracker.generate_dashboard(threshold))
    print(tracker.export_json())
    print(f"\nDashboard built successfully at site/index.html (Threshold: {threshold}%)")
