"""Key figures in each reference answer must match what the raw evidence actually shows."""
import csv
import re
import statistics
from pathlib import Path

SCENARIOS = Path(__file__).resolve().parents[1] / "scenarios"


def _reference(name: str) -> str:
    return (SCENARIOS / name / "solution" / "REFERENCE_ANSWER.md").read_text()


def test_ledger_drift_total():
    text = (SCENARIOS / "ledger-drift/environment/evidence/payout_ledger.csv").read_text()
    rows = list(csv.DictReader(text.splitlines()))
    in_window = [r for r in rows if r["payout_id"] != "PAY-8841"]
    ledger_total = sum(float(r["net_payout_usd"]) for r in in_window)
    # PAY-8811 was charged 12% instead of 9% on a $640.00 order: $19.20 too much fee.
    corrected = round(ledger_total + 640.00 * (0.12 - 0.09), 2)
    assert len(in_window) == 22 and corrected == 24460.80
    assert "$24,460.80 across 22 in-window payouts" in _reference("ledger-drift")


def test_signal_check_means():
    def load(fname):
        by_minute = {}
        text = (SCENARIOS / "signal-check/environment/evidence" / fname).read_text()
        for r in csv.DictReader(text.splitlines()):
            by_minute[r["minute_offset"]] = (float(r["p95_latency_ms"]), float(r["cache_hit_rate_pct"]))
        return list(by_minute.values())

    base, adaptive = load("run_1_baseline_steadystate.csv"), load("run_2_adaptive_steadystate.csv")
    assert len(base) == len(adaptive) == 30
    figures = [statistics.mean(row[i] for row in v) for v in (base, adaptive) for i in (0, 1)]
    ref = _reference("signal-check")
    for value in figures:
        assert f"{value:.1f}" in ref, value


def test_root_cause_log_figures():
    pattern = r"T(\d\d:\d\d):00Z INFO\s+notify-relay summary .*circuit_open=(\d+) customer_timeout=(\d+)"
    log = (SCENARIOS / "root-cause/environment/evidence/app_logs.txt").read_text()
    rows = {m[0]: (int(m[1]), int(m[2])) for m in re.findall(pattern, log)}
    # The breaker never trips before 13:09 or after the 14:00 resolution.
    assert all(v[0] == 0 for t, v in rows.items() if t < "13:09" or t >= "14:00")
    assert rows["13:09"][0] == 503
    opened = sum(v[0] for v in rows.values())
    timed_out = sum(v[1] for v in rows.values())
    assert round(opened / timed_out) == 6
    ref = _reference("root-cause")
    assert "jumps from 0 to 503" in ref and "roughly 6 to 1" in ref
    assert f"about {round(opened, -2):,} circuit_open" in ref
    assert f"about {round(timed_out, -2):,} customer_timeout" in ref
