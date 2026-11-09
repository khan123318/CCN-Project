import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "Phase_7" / "results"
OUTPUT = ROOT / "Phase_7" / "visualizations"
OUTPUT.mkdir(parents=True, exist_ok=True)


def load_json(filename):
    with (RESULTS / filename).open() as f:
        return json.load(f)


performance = load_json("performance_analysis.json")
utilization = load_json("utilization_analysis.json")
resources = load_json("resource_analysis.json")
energy = load_json("energy_analysis.json")

workloads = ["low", "medium", "high"]


# Chart 1: Measured P3 throughput and RTT
p_data = performance["workloads"]

throughput = [
    p_data[w]["receiver_throughput_mbps"]["mean"]
    for w in workloads
]
rtt = [
    p_data[w]["average_rtt_ms"]["mean"]
    for w in workloads
]

fig, ax1 = plt.subplots(figsize=(9, 5))
ax1.plot(workloads, throughput, marker="o", linewidth=2,
         label="Receiver throughput")
ax1.set_xlabel("Workload")
ax1.set_ylabel("Throughput (Mbps)")
ax1.set_title("Measured P3 Throughput Across Workloads")
ax1.grid(True, alpha=0.3)

ax2 = ax1.twinx()
ax2.plot(workloads, rtt, marker="s", linestyle="--",
         linewidth=2, label="Average RTT")
ax2.set_ylabel("Average RTT (ms)")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

fig.tight_layout()
fig.savefig(OUTPUT / "p3_throughput_and_latency.png", dpi=300)
plt.close(fig)


# Chart 2: Measured utilization on both monitored P3 links
links = ["s1_to_s3", "s3_to_s4"]
link_labels = ["S1 to S3", "S3 to S4"]

fig, ax = plt.subplots(figsize=(9, 5))
x = list(range(len(workloads)))
width = 0.35

for i, (link, label) in enumerate(zip(links, link_labels)):
    values = [
        utilization["workloads"][w][link]["mean_utilization_percent"]
        for w in workloads
    ]
    positions = [v + (i - 0.5) * width for v in x]
    ax.bar(positions, values, width, label=label)

ax.axhline(
    utilization["thresholds"]["low_percent"],
    linestyle="--", linewidth=1,
    label="Low threshold (30%)"
)
ax.axhline(
    utilization["thresholds"]["high_percent"],
    linestyle=":", linewidth=1,
    label="High threshold (70%)"
)

ax.set_xticks(x)
ax.set_xticklabels(workloads)
ax.set_xlabel("Workload")
ax.set_ylabel("Mean link utilization (%)")
ax.set_title("Measured P3 Link Utilization")
ax.set_ylim(0, 100)
ax.legend()
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(OUTPUT / "p3_link_utilization.png", dpi=300)
plt.close(fig)


# Chart 3: Topology-based active and idle logical switches
paths = ["P1", "P2", "P3"]
active = [
    resources["path_analysis"][p]["active_switch_count"]
    for p in paths
]
idle = [
    resources["path_analysis"][p]["idle_switch_count"]
    for p in paths
]

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(paths, active, label="Active logical switches")
ax.bar(paths, idle, bottom=active, label="Idle logical switches")
ax.set_xlabel("Candidate path")
ax.set_ylabel("Logical switch count")
ax.set_title("Topology-Based Active and Idle Switch Classification")
ax.set_ylim(0, 4.5)
ax.legend()
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(OUTPUT / "path_resource_classification.png", dpi=300)
plt.close(fig)


# Chart 4: Modeled energy across paths and power scenarios
scenarios = ["low", "nominal", "high"]

fig, ax = plt.subplots(figsize=(9, 5))
x = list(range(len(paths)))
width = 0.24

for i, scenario in enumerate(scenarios):
    values = [
        energy["path_results"][p]["scenarios"][scenario][
            "total_energy_joules"
        ]
        for p in paths
    ]
    positions = [v + (i - 1) * width for v in x]
    ax.bar(positions, values, width, label=scenario.capitalize())

ax.set_xticks(x)
ax.set_xticklabels(paths)
ax.set_xlabel("Candidate path")
ax.set_ylabel("Estimated energy (Joules)")
ax.set_title("Modeled Switch Energy Estimates Over 60 Seconds")
ax.legend(title="Power scenario")
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(OUTPUT / "modeled_energy_comparison.png", dpi=300)
plt.close(fig)


print("Visualization generation completed.")
print(f"Output directory: {OUTPUT}")

for path in sorted(OUTPUT.glob("*.png")):
    print(f"Created: {path.name}")
