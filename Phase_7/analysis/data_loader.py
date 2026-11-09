import csv
import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CONFIG_FILE = PROJECT_ROOT / "Phase_7/config/analysis_config.json"


class DataLoadingError(Exception):
    """Raised when Phase 5 or Phase 6 input data is missing or invalid."""


def load_json(file_path):
    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def parse_iperf_json(file_path):
    data = load_json(file_path)

    if "end" not in data:
        raise DataLoadingError(f"Missing iperf3 end summary: {file_path}")

    end = data["end"]
    sent = end.get("sum_sent", {})
    received = end.get("sum_received", {})

    if "bits_per_second" not in sent or "bits_per_second" not in received:
        raise DataLoadingError(f"Missing throughput measurements: {file_path}")

    return {
        "sender_throughput_mbps": sent["bits_per_second"] / 1_000_000,
        "receiver_throughput_mbps": received["bits_per_second"] / 1_000_000,
        "tcp_retransmissions": sent.get("retransmits"),
    }


def parse_ping_file(file_path):
    text = file_path.read_text(encoding="utf-8", errors="replace")

    packet_match = re.search(
        r"(\d+)\s+packets transmitted,\s*(\d+)\s+received,\s*([\d.]+)% packet loss",
        text
    )

    rtt_match = re.search(
        r"rtt min/avg/max/mdev = "
        r"([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+)\s*ms",
        text
    )

    if not packet_match or not rtt_match:
        raise DataLoadingError(f"Could not parse ping summary: {file_path}")

    transmitted = int(packet_match.group(1))
    received = int(packet_match.group(2))

    return {
        "icmp_packets_transmitted": transmitted,
        "icmp_packets_received": received,
        "icmp_packet_loss_percent": float(packet_match.group(3)),
        "rtt_min_ms": float(rtt_match.group(1)),
        "rtt_average_ms": float(rtt_match.group(2)),
        "rtt_max_ms": float(rtt_match.group(3)),
        "rtt_mdev_ms": float(rtt_match.group(4)),
    }


def parse_ovs_csv(file_path):
    required_columns = {
        "link",
        "tx_mbps",
        "utilization_percent",
        "elapsed_seconds",
    }

    grouped = {}

    with file_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            raise DataLoadingError(f"Invalid OVS CSV columns: {file_path}")

        for row in reader:
            link = row["link"]

            try:
                utilization = float(row["utilization_percent"])
                tx_mbps = float(row["tx_mbps"])
                elapsed = float(row["elapsed_seconds"])
            except (TypeError, ValueError):
                raise DataLoadingError(f"Invalid numeric OVS sample: {file_path}")

            grouped.setdefault(link, {
                "utilization": [],
                "tx_mbps": [],
                "elapsed_seconds": [],
            })

            grouped[link]["utilization"].append(utilization)
            grouped[link]["tx_mbps"].append(tx_mbps)
            grouped[link]["elapsed_seconds"].append(elapsed)

    if not grouped:
        raise DataLoadingError(f"No OVS samples found: {file_path}")

    result = {}

    for link, values in grouped.items():
        utilization = values["utilization"]
        throughput = values["tx_mbps"]

        result[link] = {
            "sample_count": len(utilization),
            "average_utilization_percent": sum(utilization) / len(utilization),
            "minimum_utilization_percent": min(utilization),
            "maximum_utilization_percent": max(utilization),
            "average_tx_mbps": sum(throughput) / len(throughput),
            "maximum_tx_mbps": max(throughput),
        }

    return result


def load_phase7_inputs():
    config = load_json(CONFIG_FILE)

    raw_dir = PROJECT_ROOT / config["input_sources"]["phase_5_raw_data"]

    inventory = load_json(
        PROJECT_ROOT / config["input_sources"]["phase_6_resource_inventory"]
    )

    power_parameters = load_json(
        PROJECT_ROOT / config["input_sources"]["phase_6_power_parameters"]
    )

    workloads = config["workloads"]
    repetitions = workloads["repetitions"]

    runs = []

    for level in ("low", "medium", "high"):
        for run_number in range(1, repetitions + 1):

            prefix = f"{level}_monitored_run{run_number}"

            iperf_file = raw_dir / f"{prefix}.json"
            ping_file = raw_dir / f"{prefix}_ping.txt"
            ovs_file = raw_dir / f"{prefix}_ovs.csv"

            for required_file in (iperf_file, ping_file, ovs_file):
                if not required_file.is_file():
                    raise DataLoadingError(
                        f"Required monitored run file missing: {required_file}"
                    )

            run_data = {
                "workload": level,
                "run_number": run_number,
                "target_bandwidth_mbps":
                    workloads[level]["target_bandwidth_mbps"],
                "iperf": parse_iperf_json(iperf_file),
                "ping": parse_ping_file(ping_file),
                "ovs": parse_ovs_csv(ovs_file),
            }

            runs.append(run_data)

    expected_runs = len(("low", "medium", "high")) * repetitions

    if len(runs) != expected_runs:
        raise DataLoadingError(
            f"Expected {expected_runs} monitored runs, loaded {len(runs)}"
        )

    return {
        "project": config["project"],
        "configuration": config,
        "runs": runs,
        "resource_inventory": inventory,
        "power_parameters": power_parameters,
        "dataset_summary": {
            "total_runs": len(runs),
            "workload_levels": ["low", "medium", "high"],
            "repetitions_per_workload": repetitions,
            "measured_path": "P3",
            "measurement_type": "experimental",
        },
    }


if __name__ == "__main__":
    try:
        dataset = load_phase7_inputs()

        print("PHASE 7 DATA LOADER: SUCCESS")
        print("=" * 45)
        print(f"Project: {dataset['project']}")
        print(f"Total monitored runs: {dataset['dataset_summary']['total_runs']}")

        for level in ("low", "medium", "high"):
            selected = [
                run for run in dataset["runs"]
                if run["workload"] == level
            ]

            average_receiver = sum(
                run["iperf"]["receiver_throughput_mbps"]
                for run in selected
            ) / len(selected)

            average_rtt = sum(
                run["ping"]["rtt_average_ms"]
                for run in selected
            ) / len(selected)

            average_loss = sum(
                run["ping"]["icmp_packet_loss_percent"]
                for run in selected
            ) / len(selected)

            print(f"\n{level.upper()} WORKLOAD")
            print(f"Runs: {len(selected)}")
            print(f"Mean receiver throughput: {average_receiver:.4f} Mbps")
            print(f"Mean RTT: {average_rtt:.3f} ms")
            print(f"Mean ICMP packet loss: {average_loss:.3f}%")

        print("\nPhase 6 inventory and power configuration loaded.")

    except (DataLoadingError, FileNotFoundError, KeyError,
            ValueError, json.JSONDecodeError) as error:
        print(f"DATA LOADING FAILED: {error}")
        raise SystemExit(1)
