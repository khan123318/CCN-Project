import argparse
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from Phase_5.monitoring.ovs_monitor import (
    INTERFACES,
    LINK_CAPACITY_BPS,
    get_tx_bytes
)
from Phase_8.optimization.energy_aware_optimizer import optimize


CSV_FIELDS = [
    "timestamp",
    "baseline_timestamp",
    "elapsed_seconds",
    "interval_seconds",
    "link",
    "interface",
    "tx_bytes",
    "tx_mbps",
    "utilization_percent"
]


def controller_request(base_url, endpoint, method="GET", payload=None):
    data = None
    headers = {}

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(
        f"{base_url.rstrip('/')}{endpoint}",
        data=data,
        headers=headers,
        method=method
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    parser = argparse.ArgumentParser(
        description="Continuously monitor live OVS traffic and apply "
                    "energy-aware path recommendations."
    )

    parser.add_argument("--demand-mbps", type=float, required=True)
    parser.add_argument("--interval", type=float, default=2)
    parser.add_argument("--duration", type=float, default=5)
    parser.add_argument(
        "--scenario",
        choices=["low", "nominal", "high"],
        default="nominal"
    )
    parser.add_argument(
        "--controller",
        default="http://127.0.0.1:8081"
    )
    parser.add_argument(
        "--min-switch-interval",
        type=float,
        default=10
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "Phase_8/results/live_telemetry.csv"
    )
    parser.add_argument(
        "--decisions",
        type=Path,
        default=PROJECT_ROOT / "Phase_8/results/live_optimization.jsonl"
    )

    args = parser.parse_args()

    if (
        args.demand_mbps <= 0
        or args.interval <= 0
        or args.duration <= 0
        or args.min_switch_interval < 0
    ):
        parser.error("Demand, interval and duration must be positive; "
                     "switch interval cannot be negative.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.decisions.parent.mkdir(parents=True, exist_ok=True)

    # Keep existing logs; never overwrite them.
    write_header = (
        not args.output.exists() or args.output.stat().st_size == 0
    )

    # Confirm that the controller is reachable before monitoring.
    status = controller_request(args.controller, "/phase8/status")
    current_path = status.get("selected_path")

    if current_path not in {"P1", "P2", "P3"}:
        raise RuntimeError(
            f"Unexpected controller status: {status}"
        )

    print(f"Controller connected. Current path: {current_path}")
    print("Capturing baseline OVS counters...")

    previous = {
        name: get_tx_bytes(switch, interface)
        for name, (switch, interface) in INTERFACES.items()
    }

    baseline_timestamp = datetime.now(timezone.utc).isoformat()
    start_time = time.monotonic()
    previous_time = start_time

    # Allow the first recommendation to be applied immediately.
    last_switch_time = start_time - args.min_switch_interval

    print("\nContinuous monitoring started.")
    print("Press Ctrl+C to stop.\n")

    try:
        with (
            args.output.open("a", newline="", encoding="utf-8") as csv_file,
            args.decisions.open("a", encoding="utf-8") as log_file
        ):
            writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)

            if write_header:
                writer.writeheader()
                csv_file.flush()

            iteration = 0

            while True:
                time.sleep(args.interval)

                # Collect all counters before writing a complete snapshot.
                current = {
                    name: get_tx_bytes(switch, interface)
                    for name, (switch, interface) in INTERFACES.items()
                }

                sample_time = time.monotonic()
                interval_seconds = sample_time - previous_time
                elapsed_seconds = sample_time - start_time
                timestamp = datetime.now(timezone.utc).isoformat()

                if interval_seconds <= 0:
                    continue

                snapshot = []

                for name, (switch, interface) in INTERFACES.items():
                    delta = current[name] - previous[name]

                    if delta < 0:
                        raise RuntimeError(
                            f"Counter reset detected on {interface}. "
                            "Restart monitoring to establish a new baseline."
                        )

                    tx_bps = (delta * 8) / interval_seconds
                    tx_mbps = tx_bps / 1_000_000
                    utilization = (
                        tx_bps / LINK_CAPACITY_BPS
                    ) * 100

                    snapshot.append({
                        "timestamp": timestamp,
                        "baseline_timestamp": baseline_timestamp,
                        "elapsed_seconds": round(elapsed_seconds, 3),
                        "interval_seconds": round(interval_seconds, 3),
                        "link": name,
                        "interface": interface,
                        "tx_bytes": current[name],
                        "tx_mbps": round(tx_mbps, 6),
                        "utilization_percent": round(utilization, 4)
                    })

                # Write all five links before invoking the optimizer.
                writer.writerows(snapshot)
                csv_file.flush()

                previous = current
                previous_time = sample_time
                iteration += 1

                result = optimize(
                    args.output,
                    args.demand_mbps,
                    args.duration,
                    args.scenario
                )

                recommended_path = result["selected_path"]

                # Read the controller's actual reported selection.
                status = controller_request(
                    args.controller, "/phase8/status"
                )
                current_path = status.get("selected_path")

                action = "no_feasible_path"

                if recommended_path is not None:
                    if recommended_path == current_path:
                        action = "already_selected"

                    elif (
                        time.monotonic() - last_switch_time
                        < args.min_switch_interval
                    ):
                        action = "cooldown_active"

                    else:
                        controller_response = controller_request(
                            args.controller,
                            "/phase8/path",
                            method="POST",
                            payload={"path": recommended_path}
                        )

                        verified_status = controller_request(
                            args.controller, "/phase8/status"
                        )

                        current_path = verified_status.get("selected_path")

                        if current_path == recommended_path:
                            action = "path_changed"
                            last_switch_time = time.monotonic()
                        else:
                            action = "controller_verification_failed"

                        result["controller_response"] = controller_response

                record = {
                    "iteration": iteration,
                    "timestamp": timestamp,
                    "measurement_type": "live_ovs_counter_sample",
                    "recommended_path": recommended_path,
                    "controller_path": current_path,
                    "action": action,
                    "optimization": result
                }

                log_file.write(json.dumps(record) + "\n")
                log_file.flush()

                rates = ", ".join(
                    f"{row['link']}={row['tx_mbps']:.3f} Mbps"
                    for row in snapshot
                )

                print(f"[Sample {iteration}] {rates}")
                print(
                    f"Recommendation: {recommended_path} | "
                    f"Controller: {current_path} | Action: {action}\n"
                )

    except KeyboardInterrupt:
        print("\nMonitoring stopped by user.")
        print(f"Live telemetry: {args.output}")
        print(f"Optimization log: {args.decisions}")


if __name__ == "__main__":
    main()
