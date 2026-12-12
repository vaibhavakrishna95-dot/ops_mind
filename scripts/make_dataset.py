"""Generate data/sample_telemetry.csv from the OpsMind simulator.
Run from the project root:  python scripts/make_dataset.py"""
import sys, csv, random, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
random.seed(7)
import app

sim = app.Telemetry()
plan = {150: "traffic_surge", 300: "cpu_saturation", 450: "dependency_failure", 600: "slow_database"}
rows = []
for i in range(750):
    if i in plan:
        sim.incident = (plan[i], 40)
    r = sim.tick()
    label = next((k for s, k in plan.items() if s <= i < s + 40), "normal")
    rows.append([r["t"], round(r["cpu"], 2), round(r["latency"], 2),
                 round(r["errors"], 3), round(r["throughput"], 1), label])

os.makedirs("data", exist_ok=True)
with open("data/sample_telemetry.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["tick", "cpu_pct", "latency_ms", "error_rate_pct", "throughput_rps", "label"])
    w.writerows(rows)
print("wrote", len(rows), "rows")
