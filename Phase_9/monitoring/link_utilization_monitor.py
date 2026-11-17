#!/usr/bin/env python3

import argparse
import csv
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path

# Inter-switch port mapping derived from Phase_9 topology.
# Each physical link is monitored at both switch endpoints.
LINKS = {
    "L12": [("s1", 2), ("s2", 1)],
    "L24": [("s2", 2), ("s4", 2)],
    "L13": [("s1", 3), ("s3", 1)],
    "L34": [("s3", 2), ("s4", 3)],
    "L14": [("s1", 4), ("s4", 4)],
}

LINK_CAPACITY_MBPS = 10.0

PORTS = {}
for link_name, endpoints in LINKS.items():
    for switch, port in endpoints:
        PORTS[(switch, port)] = link_name


def read_port_counters():
    """Read RX and TX byte counters from monitored OVS ports."""
    counters = {}

    for switch in ("s1", "s2", "s3", "s4"):
        result = subprocess.run(
            ["ovs-ofctl", "-O", "OpenFlow13", "dump-ports", switch],
            capture_output=True,
            text=True,
            check=True
        )

        pending = None

        for line in result.stdout.splitlines():

            rx_match = re.search(
                r'^\s*port\s+(\d+):\s+rx.*?bytes=(\d+)',
                line
            )

            if rx_match:
                port = int(rx_match.group(1))

                if (switch, port) in PORTS:
                    pending = (port, int(rx_match.group(2)))
                else:
                    pending = None

                continue

            tx_match = re.search(
                r'^\s*tx.*?bytes=(\d+)',
                line
            )

            if tx_match and pending is not None:
                port, rx_bytes = pending

                counters[(switch, port)] = (
                    rx_bytes,
                    int(tx_match.group(1))
                )

                pending = None

    missing = set(PORTS) - set(counters)

    if missing:
        raise RuntimeError(
            f"Missing switch ports: {sorted(missing)}"
        )

    return counters


def main():
    parser = argparse.ArgumentParser(
        description="Phase 9 Open vSwitch link utilization monitor"
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=1.0,
        help="Sampling interval in seconds (default: 1)"
    )
    parser.add_argument(
        "--output",
        default="Phase_9/results/phase9_link_utilization.csv",
        help="Output CSV path"
    )
    args = parser.parse_args()

    if args.interval <= 0:
        parser.error("--interval must be greater than zero")

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    headers = [
        "Timestamp",
        "Link",
        "Switch",
        "Port",
        "Interval_Seconds",
        "RX_Bytes",
        "TX_Bytes",
        "RX_Mbps",
        "TX_Mbps",
        "RX_Utilization_Percent",
        "TX_Utilization_Percent"
    ]

    print("Phase 9 link utilization monitoring")
    print(f"Sampling interval: {args.interval} seconds")
    print(f"Link capacity: {LINK_CAPACITY_MBPS} Mbps")
    print(f"Output: {output_path}")
    print("Monitoring all five inter-switch links.")
    print("Press Ctrl+C to stop.\n")

    previous = read_port_counters()
    previous_time = time.monotonic()

    with output_path.open("w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=headers)
        writer.writeheader()
        csv_file.flush()

        try:
            while True:
                time.sleep(args.interval)

                current = read_port_counters()
                current_time = time.monotonic()
                elapsed = current_time - previous_time
                timestamp = datetime.now().astimezone().isoformat(
                    timespec="milliseconds"
                )

                for (switch, port), (rx_bytes, tx_bytes) in current.items():
                    old_rx, old_tx = previous[(switch, port)]

                    rx_mbps = max(0, rx_bytes - old_rx) * 8 / elapsed / 1_000_000
                    tx_mbps = max(0, tx_bytes - old_tx) * 8 / elapsed / 1_000_000

                    writer.writerow({
                        "Timestamp": timestamp,
                        "Link": PORTS[(switch, port)],
                        "Switch": switch,
                        "Port": port,
                        "Interval_Seconds": round(elapsed, 4),
                        "RX_Bytes": rx_bytes,
                        "TX_Bytes": tx_bytes,
                        "RX_Mbps": round(rx_mbps, 6),
                        "TX_Mbps": round(tx_mbps, 6),
                        "RX_Utilization_Percent": round(
                            rx_mbps / LINK_CAPACITY_MBPS * 100, 4
                        ),
                        "TX_Utilization_Percent": round(
                            tx_mbps / LINK_CAPACITY_MBPS * 100, 4
                        )
                    })

                csv_file.flush()
                previous = current
                previous_time = current_time

                print(
                    f"[{timestamp}] Recorded "
                    f"{len(current)} switch-port measurements"
                )

        except KeyboardInterrupt:
            print("\nMonitoring stopped by user.")

    print(f"Measurements saved to: {output_path}")


if __name__ == "__main__":
    main()
