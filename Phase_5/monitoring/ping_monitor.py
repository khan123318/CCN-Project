
import subprocess
import argparse
import re
import time
from pathlib import Path


def find_mininet_host_pid(host):
    """Find the PID of a Mininet host process."""

    result = subprocess.run(
        [
            "pgrep", "-f",
            f"bash --norc --noediting -is mininet:{host}"
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Could not find Mininet host {host}. "
            "Make sure Mininet topology is running."
        )

    pids = result.stdout.strip().splitlines()

    if not pids:
        raise RuntimeError(f"No PID found for Mininet host {host}.")

    return pids[0]


def main():
    parser = argparse.ArgumentParser(
        description="Monitor latency and packet loss from a Mininet host"
    )

    parser.add_argument("--source", default="h1")
    parser.add_argument("--destination", default="10.0.1.20")
    parser.add_argument("--duration", type=int, default=60)
    parser.add_argument("--interval", type=float, default=0.2)
    parser.add_argument("--output", required=True)
    parser.add_argument("--start-signal", required=True)

    args = parser.parse_args()

    if args.duration <= 0 or args.interval <= 0:
        parser.error("Duration and interval must be positive.")

    host_pid = find_mininet_host_pid(args.source)

    start_signal = Path(args.start_signal)
    output_path = Path(args.output)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Wait for the shared experiment start signal.
    while not start_signal.exists():
        time.sleep(0.05)

    command = [
        "sudo", "mnexec", "-a", host_pid,
        "ping",
        "-D",
        "-n",
        "-i", str(args.interval),
        "-w", str(args.duration),
        args.destination
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    output_path.write_text(result.stdout + result.stderr)

    packet_stats = re.search(
        r"(\d+) packets transmitted,\s*(\d+) received,\s*([\d.]+)% packet loss",
        result.stdout
    )

    rtt_stats = re.search(
        r"rtt min/avg/max/mdev = ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+) ms",
        result.stdout
    )

    print("Ping monitoring completed.")
    print("Source host:", args.source)
    print("Destination:", args.destination)
    print("Mininet host PID:", host_pid)
    print("Raw output:", output_path)

    if packet_stats:
        print("Packets transmitted:", packet_stats.group(1))
        print("Packets received:", packet_stats.group(2))
        print("Packet loss (%):", packet_stats.group(3))

    if rtt_stats:
        print("Minimum RTT (ms):", rtt_stats.group(1))
        print("Average RTT (ms):", rtt_stats.group(2))
        print("Maximum RTT (ms):", rtt_stats.group(3))
        print("RTT standard deviation (ms):", rtt_stats.group(4))

    if result.returncode not in (0, 1):
        print("Ping command error:", result.stderr)
        raise RuntimeError("Ping monitoring failed.")


if __name__ == "__main__":
    main()
