import json
import statistics
from pathlib import Path

from data_loader import load_phase7_inputs


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def calculate_statistics(values):
    return {
        "mean": round(statistics.mean(values), 4),
        "minimum": round(min(values), 4),
        "maximum": round(max(values), 4),
        "standard_deviation": round(
            statistics.stdev(values), 4
        ) if len(values) > 1 else 0.0
    }


def analyze_performance(dataset):
    results = {}

    for workload in ("low", "medium", "high"):

        runs = [
            run for run in dataset["runs"]
            if run["workload"] == workload
        ]

        sender = [
            run["iperf"]["sender_throughput_mbps"]
            for run in runs
        ]

        receiver = [
            run["iperf"]["receiver_throughput_mbps"]
            for run in runs
        ]

        rtt = [
            run["ping"]["rtt_average_ms"]
            for run in runs
        ]

        packet_loss = [
            run["ping"]["icmp_packet_loss_percent"]
            for run in runs
        ]

        retransmissions = [
            run["iperf"]["tcp_retransmissions"]
            for run in runs
            if run["iperf"]["tcp_retransmissions"] is not None
        ]

        results[workload] = {
            "run_count": len(runs),
            "sender_throughput_mbps": calculate_statistics(sender),
            "receiver_throughput_mbps": calculate_statistics(receiver),
            "average_rtt_ms": calculate_statistics(rtt),
            "icmp_packet_loss_percent": calculate_statistics(packet_loss),
            "tcp_retransmissions": (
                calculate_statistics(retransmissions)
                if retransmissions else None
            )
        }

    return {
        "analysis_type": "measured_network_performance",
        "measurement_path": "P3",
        "workloads": results,
        "limitations": [
            "Performance measurements represent the tested P3 path.",
            "P1 and P2 performance has not been measured in these experiments.",
            "ICMP packet loss is not TCP packet loss.",
            "Only three repetitions are available per workload."
        ]
    }


def main():
    dataset = load_phase7_inputs()
    results = analyze_performance(dataset)

    output_file = PROJECT_ROOT / (
        "Phase_7/results/performance_analysis.json"
    )

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("PHASE 7 PERFORMANCE ANALYSIS: SUCCESS")
    print("=" * 45)

    for workload, metrics in results["workloads"].items():
        print(f"\n{workload.upper()} WORKLOAD")

        print(
            "Mean sender throughput:",
            metrics["sender_throughput_mbps"]["mean"], "Mbps"
        )

        print(
            "Mean receiver throughput:",
            metrics["receiver_throughput_mbps"]["mean"], "Mbps"
        )

        print(
            "Mean RTT:",
            metrics["average_rtt_ms"]["mean"], "ms"
        )

        print(
            "Maximum RTT:",
            metrics["average_rtt_ms"]["maximum"], "ms"
        )

        print(
            "Mean packet loss:",
            metrics["icmp_packet_loss_percent"]["mean"], "%"
        )

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()
