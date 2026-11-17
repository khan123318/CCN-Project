import csv
import json
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
P9 = ROOT / "Phase_9/results"
OUT = ROOT / "Phase_10/results"
OUT.mkdir(parents=True, exist_ok=True)

# Load the actual configured energy assumptions.
with open(ROOT / "Phase_6/config/resource_inventory.json") as f:
    resources = json.load(f)

with open(ROOT / "Phase_6/config/power_parameters.json") as f:
    power_config = json.load(f)

switches = [s["id"] for s in resources["switches"]]
paths = resources["paths"]
duration = 5.0

# Calculate modelled energy for every path and sensitivity scenario.
energy_rows = []

for scenario, power in power_config["sensitivity_scenarios"].items():
    for path, nodes in paths.items():
        active = set(nodes).intersection(switches)
        idle = set(switches) - active

        energy = (
            len(active) * power["active_power_watts"]
            + len(idle) * power["idle_power_watts"]
        ) * duration

        energy_rows.append({
            "Path": path,
            "Scenario": scenario,
            "Duration_Seconds": duration,
            "Active_Switches": len(active),
            "Idle_Switches": len(idle),
            "Active_Power_W": power["active_power_watts"],
            "Idle_Power_W": power["idle_power_watts"],
            "Estimated_Energy_J": round(energy, 4),
            "Measurement_Type": "simulation_estimate"
        })

with open(OUT / "energy_path_comparison.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=energy_rows[0].keys())
    writer.writeheader()
    writer.writerows(energy_rows)

# Calculate nominal energy savings against the higher-energy alternatives.
nominal = {
    r["Path"]: r["Estimated_Energy_J"]
    for r in energy_rows if r["Scenario"] == "nominal"
}

max_energy = max(nominal.values())
saving_rows = []

for path, energy in nominal.items():
    saving_rows.append({
        "Path": path,
        "Nominal_Energy_J": energy,
        "Savings_vs_Highest_Energy_Path_Percent":
            round((max_energy - energy) / max_energy * 100, 2)
    })

with open(OUT / "energy_savings_comparison.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=saving_rows[0].keys())
    writer.writeheader()
    writer.writerows(saving_rows)

# Preserve measured Phase 9 performance comparison.
with open(P9 / "final_evaluation/baseline_comparison.csv", newline="") as f:
    performance = list(csv.DictReader(f))

with open(OUT / "measured_performance_comparison.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=performance[0].keys())
    writer.writeheader()
    writer.writerows(performance)

# Preserve measured utilization comparison.
with open(P9 / "final_evaluation/link_utilization_comparison.csv", newline="") as f:
    utilization = list(csv.DictReader(f))

with open(OUT / "measured_utilization_comparison.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=utilization[0].keys())
    writer.writeheader()
    writer.writerows(utilization)

# Analyze all recorded dynamic optimizer decisions.
decision_file = P9 / "phase9_dynamic_decisions_run1.jsonl"
decisions = []

with open(decision_file) as f:
    for line in f:
        if line.strip():
            decisions.append(json.loads(line))

actions = {}
recommended = {}
controller_paths = {}
selected_energies = []

for record in decisions:
    action = record.get("action", "unknown")
    actions[action] = actions.get(action, 0) + 1

    rec = record.get("recommended_path", "unknown")
    recommended[rec] = recommended.get(rec, 0) + 1

    actual = record.get("controller_path", "unknown")
    controller_paths[actual] = controller_paths.get(actual, 0) + 1

    energy = record.get("optimization", {}).get("selected_energy_joules")
    if energy is not None:
        selected_energies.append(float(energy))

dynamic_rows = []

for category, values in [
    ("Action", actions),
    ("Recommended_Path", recommended),
    ("Controller_Path", controller_paths)
]:
    for name, count in sorted(values.items()):
        dynamic_rows.append({
            "Category": category,
            "Value": name,
            "Count": count
        })

with open(OUT / "dynamic_optimizer_summary.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=dynamic_rows[0].keys())
    writer.writeheader()
    writer.writerows(dynamic_rows)

# Graph 1: energy sensitivity across all paths.
scenarios = ["low", "nominal", "high"]
plot_paths = ["P1", "P2", "P3"]

plt.figure(figsize=(8, 5))
for scenario in scenarios:
    values = [
        next(r["Estimated_Energy_J"] for r in energy_rows
             if r["Path"] == path and r["Scenario"] == scenario)
        for path in plot_paths
    ]
    plt.plot(plot_paths, values, marker="o", label=scenario.capitalize())

plt.xlabel("Network path")
plt.ylabel("Estimated energy (J)")
plt.title("Modelled Energy Comparison — Sensitivity Scenarios")
plt.legend()
plt.tight_layout()
plt.savefig(OUT / "energy_sensitivity_comparison.png", dpi=200)
plt.close()

# Graph 2: measured throughput by path.
plt.figure(figsize=(8, 5))
plt.bar(
    [r["Path"] for r in performance],
    [float(r["Throughput_Mbps"]) for r in performance]
)
plt.ylabel("Throughput (Mbps)")
plt.xlabel("Network path")
plt.title("Measured Throughput Comparison")
plt.tight_layout()
plt.savefig(OUT / "measured_throughput_comparison.png", dpi=200)
plt.close()

# Graph 3: measured RTT by path.
plt.figure(figsize=(8, 5))
plt.bar(
    [r["Path"] for r in performance],
    [float(r["Average_RTT_ms"]) for r in performance]
)
plt.ylabel("Average RTT (ms)")
plt.xlabel("Network path")
plt.title("Measured Latency Comparison")
plt.tight_layout()
plt.savefig(OUT / "measured_latency_comparison.png", dpi=200)
plt.close()

# Final report.
p1 = nominal["P1"]
p2 = nominal["P2"]
p3 = nominal["P3"]

report = f"""# Phase 10 — Baseline and Energy-Aware Comparative Analysis

## 1. Objective

Compare the measured performance of the three network paths with the
energy estimates and dynamic decisions produced by the energy-aware
optimizer.

## 2. Measured network performance

| Path | Throughput (Mbps) | Average RTT (ms) | Packet loss |
|---|---:|---:|---:|
{chr(10).join(f"| {r['Path']} | {float(r['Throughput_Mbps']):.4f} | {float(r['Average_RTT_ms']):.4f} | {float(r['Packet_Loss_Percent']):.2f}% |" for r in performance)}

These are Phase 9 controlled measurements. Throughput is similar across
the paths, and all three recorded zero packet loss. P2 recorded the
lowest average RTT in the available trials.

## 3. Modelled energy comparison

The Phase 6 active/idle logical-switch model was applied for a common
5-second interval.

| Path | Nominal estimated energy |
|---|---:|
| P1 | {p1:.2f} J |
| P2 | {p2:.2f} J |
| P3 | {p3:.2f} J |

P1 has two active logical switches. P2 and P3 each have three.
The nominal model therefore estimates P1 at
{(max(p2, p3)-p1)/max(p2, p3)*100:.2f}% less energy than P2 or P3
for the same interval.

These are model estimates, not measured electrical energy savings.
The model excludes link energy and uses illustrative switch power values.

## 4. Dynamic optimizer evaluation

The dynamic experiment contains {len(decisions)} recorded decisions.

Action counts:
{chr(10).join(f"- {k}: {v}" for k, v in sorted(actions.items()))}

Recommended path counts:
{chr(10).join(f"- {k}: {v}" for k, v in sorted(recommended.items()))}

Controller-reported path counts:
{chr(10).join(f"- {k}: {v}" for k, v in sorted(controller_paths.items()))}

The optimizer evaluates candidate paths using its configured energy model
and link-capacity feasibility checks. The dynamic experiment includes
controller-reported selections; this is distinct from the optimizer's
candidate energy estimates.

## 5. Energy-performance interpretation

The measurements show that the three paths have similar throughput and
zero packet loss in the controlled trials. P2 has the lowest measured
average RTT, while P1 has the lowest estimated logical-switch energy.

This represents a modelled energy-performance trade-off: P1 is the
lowest-energy candidate under the configured assumptions, while P2
recorded the lowest average RTT. The available experiments do not prove
that choosing P1 dynamically produces physical energy savings.

## 6. Sensitivity analysis

Low, nominal and high power assumptions were applied to all three paths.
See `energy_path_comparison.csv` and
`energy_sensitivity_comparison.png`.

The relative active-switch advantage of P1 remains under all three
configured scenarios because each scenario assigns the same power
profile to every logical switch.

## 7. Limitations

- Energy values are simulation estimates, not physical measurements.
- Link energy is excluded.
- All four logical switches remain powered; idle switches are not assumed
  to consume zero energy.
- The controlled performance measurements and dynamic optimizer run
  are different experimental records.
- The dynamic telemetry does not establish independent throughput
  measurements for every path-switching interval.
- The results do not establish a statistically significant performance
  advantage from the small observed differences.

## 8. Conclusion

Phase 9 established measured performance and dynamic path-selection
behaviour. Phase 10 adds a common-duration, three-scenario energy
comparison using the existing Phase 6 model.

P1 has the lowest estimated logical-switch energy, while P2 has the
lowest measured average RTT. The evidence supports a model-based
energy-performance comparison, but not a claim of physically measured
energy savings.

## 9. Generated artifacts

- energy_path_comparison.csv
- energy_savings_comparison.csv
- measured_performance_comparison.csv
- measured_utilization_comparison.csv
- dynamic_optimizer_summary.csv
- energy_sensitivity_comparison.png
- measured_throughput_comparison.png
- measured_latency_comparison.png
- Phase_10_Final_Report.md
"""

(OUT / "Phase_10_Final_Report.md").write_text(report)

print("Phase 10 analysis completed.")
print("Output directory:", OUT)
print("Dynamic records:", len(decisions))
print("Nominal model energy:", nominal)
print("Dynamic actions:", actions)
print("Generated files:")
for file in sorted(OUT.iterdir()):
    print("-", file.name)
