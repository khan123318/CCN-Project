

import subprocess
import time
import csv
import re
import argparse
from pathlib import Path
from datetime import datetime, timezone


LINK_CAPACITY_BPS = 10_000_000

# One TX-counter interface per inter-switch link.
INTERFACES = {
    "s1_to_s2": ("s1", "s1-eth2"),
    "s2_to_s4": ("s2", "s2-eth2"),
    "s1_to_s3": ("s1", "s1-eth3"),
    "s3_to_s4": ("s3", "s3-eth2"),
    "s1_to_s4": ("s1", "s1-eth4"),
}


def get_tx_bytes(switch, interface):
    """Read the TX byte counter for an OVS interface."""

    desc = subprocess.run(
        [
            "sudo", "ovs-ofctl",
            "-O", "OpenFlow13",
            "dump-ports-desc", switch
        ],
        capture_output=True,
        text=True,
        check=True
    )

    port_pattern = rf"(\d+)\({re.escape(interface)}\):"
    port_match = re.search(port_pattern, desc.stdout)

    if not port_match:
        raise RuntimeError(
            f"Could not find {interface} on {switch}"
        )

    port_number = port_match.group(1)

    result = subprocess.run(
        [
            "sudo", "ovs-ofctl",
            "-O", "OpenFlow13",
            "dump-ports", switch
        ],
        capture_output=True,
        text=True,
        check=True
    )

    pattern = (
        rf"port\s+{port_number}:\s+.*?"
        rf"tx pkts=\d+,\s*bytes=(\d+)"
    )

    match = re.search(pattern, result.stdout, re.DOTALL)

    if not match:
        raise RuntimeError(
            f"Could not read TX counter for {switch} "
            f"port {port_number}"
        )

    return int(match.group(1))


def main():
    parser = argparse.ArgumentParser(
        description="Monitor all inter-switch Open vSwitch link utilization"
    )

    parser.add_argument("--duration", type=int, default=60)
    parser.add_argument("--interval", type=float, default=1)
    parser.add_argument("--output", required=True)
    parser.add_argument("--start-signal", required=True)
    parser.add_argument("--ready-signal", required=True)

    args = parser.parse_args()

    if args.duration <= 0 or args.interval <= 0:
        parser.error("Duration and interval must be positive.")

    start_signal = Path(args.start_signal)
    ready_signal = Path(args.ready_signal)
    output_path = Path(args.output)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Capture baseline counters before traffic starts.
    previous = {
        name: get_tx_bytes(switch, interface)
        for name, (switch, interface) in INTERFACES.items()
    }

    previous_time = time.monotonic()

    # Record when the baseline snapshot was completed.
    baseline_timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    # Tell the orchestrator that monitoring is ready.
    ready_signal.touch()

    # Wait until the orchestrator releases traffic.
    while not start_signal.exists():
        time.sleep(0.01)

    start_time = time.monotonic()
    previous_time = start_time

    with output_path.open("w", newline="") as csv_file:
        writer = csv.writer(csv_file)

        writer.writerow([
            "timestamp",
            "baseline_timestamp",
            "elapsed_seconds",
            "interval_seconds",
            "link",
            "interface",
            "tx_bytes",
            "tx_mbps",
            "utilization_percent"
        ])

        while True:
            remaining = args.duration - (
                time.monotonic() - start_time
            )

            if remaining <= 0:
                break

            time.sleep(min(args.interval, remaining))

            current_time = time.monotonic()
            interval_seconds = current_time - previous_time

            if interval_seconds <= 0:
                continue

            elapsed_seconds = current_time - start_time

            for name, (switch, interface) in INTERFACES.items():
                current = get_tx_bytes(switch, interface)
                delta = current - previous[name]

                if delta < 0:
                    raise RuntimeError(
                        f"Counter reset detected on {interface}"
                    )

                tx_bps = (
                    delta * 8
                ) / interval_seconds

                tx_mbps = tx_bps / 1_000_000

                utilization = (
                    tx_bps / LINK_CAPACITY_BPS
                ) * 100

                writer.writerow([
                    datetime.now(timezone.utc).isoformat(),
                    baseline_timestamp,
                    round(elapsed_seconds, 3),
                    round(interval_seconds, 3),
                    name,
                    interface,
                    current,
                    round(tx_mbps, 6),
                    round(utilization, 4)
                ])

                previous[name] = current

            previous_time = current_time
            csv_file.flush()

    print(f"Monitoring completed: {output_path}")


if __name__ == "__main__":
    main()
