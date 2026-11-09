import json
import statistics
from pathlib import Path

from data_loader import load_phase7_inputs


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def classify_utilization(value, low_threshold, high_threshold):
    if value < low_threshold:
        return "low"
    if value > high_threshold:
        return "high"
    return "medium"


def analyze_utilization(dataset):
    config = dataset["configuration"]["utilization_thresholds"]

    low_threshold = config["low_percent"]
    high_threshold = config["high_percent"]

    results = {}

    for workload in ("low", "medium", "high"):
        workload_runs = [
            run for run in dataset["runs"]
            if run["workload"] == workload
        ]

        link_names = sorted({
            link
            for run in workload_runs
            for link in run["ovs"]
        })

        results[workload] = {}

        for link in link_names:
            samples = []
            run_averages = []

            for run in workload_runs:
                if link not in run["ovs"]:
                    continue

                stats = run["ovs"][link]

                samples.append(stats["average_utilization_percent"])
                run_averages.append(
                    stats["average_utilization_percent"]
                )

            results[workload][link] = {
                "run_count": len(run_averages),
                "mean_utilization_percent": round(
                    statistics.mean(run_averages), 4
                ),
                "minimum_utilization_percent": round(
                    min(run_averages), 4
                ),
                "maximum_utilization_percent": round(
                    max(run_averages), 4
                ),
                "classification": classify_utilization(
                    statistics.mean(run_averages),
                    low_threshold,
                    high_threshold
                ),
                "run_average_utilization_percent": [
                    round(value, 4) for value in run_averages
                ],
                "sample_count": sum(
                    run["ovs"][link]["sample_count"]
                    for run in workload_runs
                    if link in run["ovs"]
                )
            }

    return {
        "analysis_type": "measured_link_utilization",
        "measurement_path": "P3",
        "thresholds": {
            "low_percent": low_threshold,
            "high_percent": high_threshold
        },
        "workloads": results,
        "limitations": [
            "Only links monitored in Phase 5 are analyzed.",
            "P1 and P2 link utilization has not been measured.",
            "Utilization is network traffic activity, not electrical power.",
            "Classification is based on the mean of run-level averages."
        ]
    }


def main():
    dataset = load_phase7_inputs()
    results = analyze_utilization(dataset)

    output_file = PROJECT_ROOT / (
        "Phase_7/results/utilization_analysis.json"
    )

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("PHASE 7 UTILIZATION ANALYSIS: SUCCESS")
    print("=" * 45)

    for workload, links in results["workloads"].items():
        print(f"\n{workload.upper()} WORKLOAD")

        for link, metrics in links.items():
            print(f"\nLink: {link}")
            print(
                "Mean utilization:",
                metrics["mean_utilization_percent"], "%"
            )
            print(
                "Minimum:",
                metrics["minimum_utilization_percent"], "%"
            )
            print(
                "Maximum:",
                metrics["maximum_utilization_percent"], "%"
            )
            print(
                "Classification:",
                metrics["classification"].upper()
            )

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()
