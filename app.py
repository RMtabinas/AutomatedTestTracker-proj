from datetime import datetime, timezone
import html
import json
from pathlib import Path
import time
import unittest


class TestTracker:
    VALID_STATUSES = {"PASS", "FAIL", "SKIP"}

    def __init__(self):
        self.results = []

    def add_result(self, test_name: str, status: str, duration_ms: float) -> dict:
        if not isinstance(test_name, str) or not test_name.strip():
            raise ValueError("test_name must be a non-empty string.")
        if not isinstance(status, str) or status.strip().upper() not in self.VALID_STATUSES:
            raise ValueError(f"status must be one of {sorted(self.VALID_STATUSES)}.")
        if isinstance(duration_ms, bool) or not isinstance(duration_ms, (int, float)) or duration_ms < 0:
            raise ValueError("duration_ms must be a non-negative number.")

        entry = {
            "test_name": test_name.strip(),
            "status": status.strip().upper(),
            "duration_ms": round(float(duration_ms), 2),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.results.append(entry)
        return entry

    def get_summary(self) -> dict:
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

    def filter_by_status(self, status: str) -> list:
        normalized = status.strip().upper()
        if normalized == "ALL":
            return list(self.results)
        if normalized not in self.VALID_STATUSES:
            raise ValueError(f"status must be 'ALL' or one of {sorted(self.VALID_STATUSES)}.")
        return [r for r in self.results if r["status"] == normalized]

    def meets_release_gate(self, min_pass_rate: float = 80.0) -> bool:
        return self.get_summary()["pass_rate"] >= float(min_pass_rate)

    def to_json(self) -> str:
        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "summary": self.get_summary(),
            "release_gate_passed": self.meets_release_gate(80.0),
            "results": self.results,
        }
        return json.dumps(payload, indent=2)

    def generate_dashboard(self, output_dir: str = "site", min_pass_rate: float = 80.0) -> Path:
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        summary = self.get_summary()
        gate_passed = self.meets_release_gate(min_pass_rate)
        gate_label = "APPROVED" if gate_passed else "BLOCKED"
        gate_color = "#16a34a" if gate_passed else "#dc2626"
        results_json = json.dumps(self.results)

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Automated Test Tracker Dashboard</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 2rem; }}
    .container {{ max-width: 1000px; margin: 0 auto; }}
    .header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; flex-wrap: wrap; gap: 1rem; }}
    .badge {{ background: {gate_color}; color: #fff; padding: 0.5rem 1rem; border-radius: 9999px; font-weight: 700; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 1rem; margin-bottom: 1.5rem; }}
    .card {{ background: #1e293b; padding: 1.25rem; border-radius: 0.75rem; border: 1px solid #334155; }}
    .card h3 {{ margin: 0 0 0.5rem; font-size: 0.85rem; color: #94a3b8; text-transform: uppercase; }}
    .card p {{ margin: 0; font-size: 1.75rem; font-weight: 700; }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 1rem; align-items: center; justify-content: space-between; margin-bottom: 1rem; background: #1e293b; padding: 1rem; border-radius: 0.75rem; }}
    button {{ background: #334155; color: #f8fafc; border: none; padding: 0.45rem 0.9rem; border-radius: 0.4rem; cursor: pointer; font-weight: 600; }}
    button.active {{ background: #3b82f6; }}
    .sandbox {{ display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 1.5rem; background: #1e293b; padding: 1rem; border-radius: 0.75rem; align-items: center; }}
    input, select {{ background: #0f172a; color: #f8fafc; border: 1px solid #334155; padding: 0.45rem 0.75rem; border-radius: 0.4rem; }}
    table {{ width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 0.75rem; overflow: hidden; }}
    th, td {{ padding: 0.85rem 1rem; text-align: left; border-bottom: 1px solid #334155; }}
    th {{ background: #0f172a; color: #94a3b8; font-size: 0.85rem; text-transform: uppercase; }}
    .status-PASS {{ color: #4ade80; font-weight: 700; }}
    .status-FAIL {{ color: #f87171; font-weight: 700; }}
    .status-SKIP {{ color: #facc15; font-weight: 700; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div>
        <h1 style="margin:0;">Automated Test Tracker</h1>
        <p style="margin:0.25rem 0 0;color:#94a3b8;">Live CI/CD Unit Test Execution & Release Gate Portal</p>
      </div>
      <div id="gateBadge" class="badge">RELEASE GATE: {gate_label}</div>
    </div>

    <div class="cards">
      <div class="card"><h3>Total Tests</h3><p id="totalCount">{summary["total"]}</p></div>
      <div class="card"><h3>Passed</h3><p id="passCount" style="color:#4ade80;">{summary["passed"]}</p></div>
      <div class="card"><h3>Failed</h3><p id="failCount" style="color:#f87171;">{summary["failed"]}</p></div>
      <div class="card"><h3>Pass Rate</h3><p id="passRate">{summary["pass_rate"]}%</p></div>
    </div>

    <div class="controls">
      <div>
        <span style="color:#94a3b8;margin-right:0.5rem;">Filter Status:</span>
        <button class="active" onclick="setFilter('ALL', this)">ALL</button>
        <button onclick="setFilter('PASS', this)">PASS</button>
        <button onclick="setFilter('FAIL', this)">FAIL</button>
        <button onclick="setFilter('SKIP', this)">SKIP</button>
      </div>
      <div>
        <label for="thresholdSlider" style="color:#94a3b8;">Release Threshold: <strong id="thresholdLabel">{min_pass_rate}%</strong></label>
        <input id="thresholdSlider" type="range" min="0" max="100" step="5" value="{min_pass_rate}" oninput="render()" />
      </div>
    </div>

    <div class="sandbox">
      <span style="color:#94a3b8;font-weight:600;">Interactive Sandbox:</span>
      <input id="newTestName" type="text" placeholder="e.g. test_new_feature" />
      <select id="newTestStatus">
        <option value="PASS">PASS</option>
        <option value="FAIL">FAIL</option>
        <option value="SKIP">SKIP</option>
      </select>
      <button style="background:#16a34a;" onclick="addSandboxResult()">+ Add Result</button>
    </div>

    <table>
      <thead>
        <tr><th>Test Case</th><th>Status</th><th>Duration (ms)</th><th>Timestamp (UTC)</th></tr>
      </thead>
      <tbody id="resultsBody"></tbody>
    </table>
  </div>

  <script>
    const results = {results_json};
    let currentFilter = 'ALL';

    function setFilter(status, btn) {{
      currentFilter = status;
      document.querySelectorAll('.controls button').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      render();
    }}

    function addSandboxResult() {{
      const nameInput = document.getElementById('newTestName');
      const statusInput = document.getElementById('newTestStatus');
      const name = nameInput.value.trim();
      if (!name) return;
      results.push({{
        test_name: name,
        status: statusInput.value,
        duration_ms: +(Math.random() * 150 + 10).toFixed(2),
        timestamp: new Date().toISOString()
      }});
      nameInput.value = '';
      render();
    }}

    function render() {{
      const total = results.length;
      const passed = results.filter(r => r.status === 'PASS').length;
      const failed = results.filter(r => r.status === 'FAIL').length;
      const rate = total ? +((passed / total) * 100).toFixed(2) : 0;
      const threshold = parseFloat(document.getElementById('thresholdSlider').value);

      document.getElementById('totalCount').textContent = total;
      document.getElementById('passCount').textContent = passed;
      document.getElementById('failCount').textContent = failed;
      document.getElementById('passRate').textContent = rate + '%';
      document.getElementById('thresholdLabel').textContent = threshold.toFixed(1) + '%';

      const badge = document.getElementById('gateBadge');
      if (rate >= threshold) {{
        badge.textContent = 'RELEASE GATE: APPROVED';
        badge.style.background = '#16a34a';
      }} else {{
        badge.textContent = 'RELEASE GATE: BLOCKED';
        badge.style.background = '#dc2626';
      }}

      const filtered = currentFilter === 'ALL' ? results : results.filter(r => r.status === currentFilter);
      const tbody = document.getElementById('resultsBody');
      tbody.innerHTML = filtered.map(r => `
        <tr>
          <td>${{r.test_name}}</td>
          <td class="status-${{r.status}}">${{r.status}}</td>
          <td>${{r.duration_ms}} ms</td>
          <td>${{r.timestamp}}</td>
        </tr>
      `).join('');
    }}

    render();
  </script>
</body>
</html>"""

        (out_path / "index.html").write_text(html_content, encoding="utf-8")
        (out_path / "results.json").write_text(self.to_json(), encoding="utf-8")
        return out_path / "index.html"


class LiveTrackerTestResult(unittest.TestResult):
    """Captures real unittest execution metrics directly into TestTracker."""

    def __init__(self, tracker: TestTracker):
        super().__init__()
        self.tracker = tracker
        self._start_times = {}

    def startTest(self, test):
        super().startTest(test)
        self._start_times[test.id()] = time.perf_counter()

    def _elapsed_ms(self, test) -> float:
        start = self._start_times.get(test.id(), time.perf_counter())
        return round((time.perf_counter() - start) * 1000, 2)

    def _label(self, test) -> str:
        # Formats e.g. "test_payment_service.TestPaymentService.test_standard_payment_with_tax"
        parts = test.id().split(".")
        return f"{parts[0]}::{parts[-1]}" if len(parts) >= 2 else test.id()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.tracker.add_result(self._label(test), "PASS", self._elapsed_ms(test))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.tracker.add_result(self._label(test), "FAIL", self._elapsed_ms(test))

    def addError(self, test, err):
        super().addError(test, err)
        self.tracker.add_result(self._label(test), "FAIL", self._elapsed_ms(test))

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.tracker.add_result(self._label(test), "SKIP", self._elapsed_ms(test))


def run_live_suite(test_dir: str = "tests") -> TestTracker:
    tracker = TestTracker()
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=test_dir, pattern="test_*.py")
    result = LiveTrackerTestResult(tracker)
    suite.run(result)
    return tracker


def main():
    tracker = run_live_suite("tests")
    dashboard = tracker.generate_dashboard()
    print(f"Executed {tracker.get_summary()['total']} real tests -> Dashboard generated at: {dashboard}")


if __name__ == "__main__":
    main()
