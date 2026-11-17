import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path("Phase_9/results/final_evaluation")
OUT.mkdir(parents=True, exist_ok=True)

# Previously measured baseline results
baseline = [
    {
        "Path": "P1",
        "Throughput_Mbps": 9.5567,
        "Throughput_StdDev_Mbps": 0.0153,
        "Average_RTT_ms": 0.0917,
        "Packet_Loss_Percent": 0.0,
        "Active_Links": "L14",
    },
    {
        "Path": "P2",
        "Throughput_Mbps": 9.5500,
        "Throughput_StdDev_Mbps": 0.0100,
        "Average_RTT_ms": 0.0820,
        "Packet_Loss_Percent": 0.0,
        "Active_Links": "L12; L24",
    },
    {
        "Path": "P3",
        "Throughput_Mbps": 9.5467,
        "Throughput_StdDev_Mbps": 0.0115,
        "Average_RTT_ms": 0.0923,
        "Packet_Loss_Percent": 0.0,
        "Active_Links": "L13; L34",
    },
]

def write_csv(filename, rows):
    with (OUT / filename).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

write_csv("baseline_comparison.csv", baseline)

# Maximum source-side TX utilization measured during controlled tests
utilization = [
    {"Path": "P1", "Active_Links": "L14", "Maximum_TX_Utilization_Percent": 100.0651},
    {"Path": "P2", "Active_Links": "L12; L24", "Maximum_TX_Utilization_Percent": 100.7139},
    {"Path": "P3", "Active_Links": "L13; L34", "Maximum_TX_Utilization_Percent": 97.2865},
]
write_csv("link_utilization_comparison.csv", utilization)

# Dynamic optimizer transitions from run 1
transitions = [
    {"Iteration": 1, "Selected_Path": "P1", "Action": "Initial path"},
    {"Iteration": 9, "Selected_Path": "P2", "Action": "path_changed"},
    {"Iteration": 14, "Selected_Path": "P1", "Action": "path_changed"},
    {"Iteration": 19, "Selected_Path": "P2", "Action": "path_changed"},
    {"Iteration": 24, "Selected_Path": "P1", "Action": "path_changed"},
    {"Iteration": 29, "Selected_Path": "P2", "Action": "path_changed"},
    {"Iteration": 34, "Selected_Path": "P1", "Action": "path_changed"},
]
write_csv("dynamic_path_transitions.csv", transitions)

# Graph 1: baseline throughput
plt.figure(figsize=(8, 5))
plt.bar(
    [r["Path"] for r in baseline],
    [r["Throughput_Mbps"] for r in baseline],
    yerr=[r["Throughput_StdDev_Mbps"] for r in baseline],
    capsize=5,
)
plt.ylabel("Throughput (Mbps)")
plt.xlabel("Network path")
plt.title("Baseline Throughput Comparison")
plt.tight_layout()
plt.savefig(OUT / "baseline_throughput.png", dpi=200)
plt.close()

# Graph 2: average RTT
plt.figure(figsize=(8, 5))
plt.bar(
    [r["Path"] for r in baseline],
    [r["Average_RTT_ms"] for r in baseline],
)
plt.ylabel("Average RTT (ms)")
plt.xlabel("Network path")
plt.title("Baseline Average RTT Comparison")
plt.tight_layout()
plt.savefig(OUT / "baseline_rtt.png", dpi=200)
plt.close()

# Graph 3: maximum TX utilization
plt.figure(figsize=(8, 5))
plt.bar(
    [r["Path"] for r in utilization],
    [r["Maximum_TX_Utilization_Percent"] for r in utilization],
)
plt.axhline(100, linestyle="--", label="Nominal 10 Mbps capacity")
plt.ylabel("Maximum TX utilization (%)")
plt.xlabel("Network path")
plt.title("Maximum Active-Link TX Utilization")
plt.legend()
plt.tight_layout()
plt.savefig(OUT / "maximum_link_utilization.png", dpi=200)
plt.close()

# Dynamic path history
iterations = [1, 9, 14, 19, 24, 29, 34, 37]
path_values = [1, 2, 1, 2, 1, 2, 1, 1]

plt.figure(figsize=(9, 5))
plt.step(iterations, path_values, where="post", linewidth=2)
plt.yticks([1, 2], ["P1", "P2"])
plt.xticks(iterations)
plt.xlabel("Optimizer iteration")
plt.ylabel("Selected path")
plt.title("Dynamic Optimizer Path Selection — Run 1")
plt.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUT / "dynamic_path_selection.png", dpi=200)
plt.close()

report = """# Phase 9 — Final Experimental Evaluation

## 1. Objective

Phase 9 evaluated the Energy-Aware Network Digital Twin using controlled
network experiments, link-level traffic monitoring, and continuous
optimization with the existing Phase 8 controller.

## 2. Baseline performance

Three trials were conducted for each path.

| Metric | P1 | P2 | P3 |
|---|---:|---:|---:|
| Mean throughput (Mbps) | 9.5567 | 9.5500 | 9.5467 |
| Throughput standard deviation (Mbps) | 0.0153 | 0.0100 | 0.0115 |
| Average RTT (ms) | 0.0917 | 0.0820 | 0.0923 |
| Packet loss | 0% | 0% | 0% |

The measured throughput was very similar across all three paths.
P2 recorded the lowest average RTT in these trials. These small
differences do not establish a substantial performance advantage.

## 3. Controlled link-utilization evaluation

The controlled traffic tests identified the expected active links:

- P1: direct link L14.
- P2: links L12 and L24.
- P3: links L13 and L34.

Maximum source-side TX utilization recorded:

| Path | Active links | Maximum TX utilization |
|---|---|---:|
| P1 | L14 | 100.0651% |
| P2 | L12 and L24 | 100.7139% |
| P3 | L13 and L34 | 97.2865% |

These are sampling-based utilization estimates relative to nominal
10 Mbps link capacity. Values slightly above 100% should not be
interpreted as proof that the physical links exceeded their capacity.

The measurements support path-specific forwarding and traffic isolation.

## 4. Dynamic optimization evaluation

The continuous optimizer completed 37 iterations over approximately
86 seconds. Its recorded action counts were:

- already_selected: 10
- cooldown_active: 21
- path_changed: 6

Recorded transitions:

1. Iteration 9: P1 to P2.
2. Iteration 14: P2 to P1.
3. Iteration 19: P1 to P2.
4. Iteration 24: P2 to P1.
5. Iteration 29: P1 to P2.
6. Iteration 34: P2 to P1.

The controller's final reported selection was P1, with all four
switches connected. The controller accepted the path-change requests.

The optimizer's feasibility decisions used measured link traffic and
an additional requested demand of 1 Mbps. This was an admission-control
test; it was not a second generated traffic stream.

P3 was tested in the controlled baseline and utilization experiments,
but was not selected in this dynamic run.

## 5. Dynamic telemetry validation

The dynamic telemetry CSV contained 185 records: 37 samples for each
of five monitored links.

- s1_to_s2: 18 non-zero TX samples; maximum 10.201533 Mbps.
- s2_to_s4: 18 non-zero TX samples; maximum 9.969680 Mbps.
- s1_to_s4: 17 non-zero TX samples; maximum 9.664705 Mbps.
- s1_to_s3: no non-zero TX samples.
- s3_to_s4: no non-zero TX samples.

The two P3 links remained at zero in this run because P3 was not
selected. The telemetry therefore supports traffic observations on
P1 and P2, but does not demonstrate dynamic traffic on P3.

## 6. Energy evaluation and limitations

The optimizer uses a simulated energy model to compare feasible paths.
Energy values are estimates produced by the model, not direct physical
power measurements.

The experiments do not establish measured electrical energy savings.
Other limitations include:

- The controlled baseline contains three trials per path.
- Dynamic optimization was demonstrated on P1 and P2, not P3.
- Utilization is calculated from sampled counters and nominal capacity.
- The additional 1 Mbps demand is an admission request, not an
  independently generated traffic flow.
- The dynamic telemetry CSV contains aggregate samples; it does not
  independently establish per-path throughput for every switching
  interval.
- The optimizer's energy estimates depend on its configured model
  and assumptions.

## 7. Overall conclusion

The Phase 9 experiments demonstrate that the network topology supports
three distinct paths, that controlled traffic uses the expected links,
and that the continuous optimizer can change the selected path through
the Phase 8 controller while applying a cooldown mechanism.

Baseline throughput and packet loss were comparable across paths.
The dynamic experiment demonstrated six accepted P1/P2 path changes.
The energy-aware component provides model-based energy estimates;
physical energy savings have not been experimentally verified.

## 8. Generated artifacts

- baseline_comparison.csv
- link_utilization_comparison.csv
- dynamic_path_transitions.csv
- baseline_throughput.png
- baseline_rtt.png
- maximum_link_utilization.png
- dynamic_path_selection.png
"""

(OUT / "Phase_9_Final_Report.md").write_text(report)

print("Phase 9 final evaluation generated successfully.")
print("Output directory:", OUT.resolve())
for path in sorted(OUT.iterdir()):
    print(path.name, "-", path.stat().st_size, "bytes")
