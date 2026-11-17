import argparse
import csv
import json
import os
import re
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from Phase_5.monitoring.ovs_monitor import get_tx_bytes
from Phase_8.optimization.energy_aware_optimizer import optimize

REST_URL = "http://127.0.0.1:8081"
OUTPUT = PROJECT_ROOT / "Phase_8/results/phase8_integrated_validation.json"

HOST_PIDS = {"h1": 4838, "h2": 4840}

PATH_INTERFACES = {
    "P1": [("s1", "s1-eth4")],
    "P2": [("s1", "s1-eth2"), ("s2", "s2-eth2")],
    "P3": [("s1", "s1-eth3"), ("s3", "s3-eth2")],
}

LINK_IDS = {
    ("s1", "s1-eth2"): "L3",
    ("s2", "s2-eth2"): "L4",
    ("s1", "s1-eth3"): "L5",
    ("s3", "s3-eth2"): "L6",
    ("s1", "s1-eth4"): "L7",
}

def host_command(host, command, timeout=20):
    result = subprocess.run(
        ["sudo", "mnexec", "-a", str(HOST_PIDS[host]), *command],
        capture_output=True, text=True, timeout=timeout
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"{host} command failed: {' '.join(command)}\n"
            f"{result.stderr}\n{result.stdout}"
        )
    return result.stdout

def get_status():
    with urllib.request.urlopen(REST_URL + "/phase8/status", timeout=5) as response:
        return json.loads(response.read().decode())

def select_path(path):
    body = json.dumps({"path": path}).encode()
    request = urllib.request.Request(
        REST_URL + "/phase8/path", data=body,
        headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        result = json.loads(response.read().decode())
    time.sleep(2)
    actual = get_status()["selected_path"]
    if actual != path:
        raise RuntimeError(f"Controller did not select {path}; reports {actual}")
    return result

def read_counters(path):
    return {
        interface: get_tx_bytes(*interface)
        for interface in PATH_INTERFACES[path]
    }

def counter_deltas(before, after):
    return {
        f"{switch}/{interface}": after[(switch, interface)] - value
        for (switch, interface), value in before.items()
    }

def parse_iperf_mbps(output):
    matches = re.findall(
        r"([\d.]+)\s+Mbits/sec", output, flags=re.IGNORECASE
    )
    if not matches:
        raise RuntimeError("Could not parse iperf throughput:\n" + output)
    return float(matches[-1])

def parse_ping_ms(output):
    match = re.search(
        r"rtt min/avg/max/(?:mdev|stddev)\s*=\s*[\d.]+/([\d.]+)/",
        output
    )
    if not match:
        raise RuntimeError("Could not parse ping latency:\n" + output)
    return float(match.group(1))

def run_path_measurement(path, duration):
    select_path(path)

    before = read_counters(path)

    ping_output = host_command(
        "h1", ["ping", "-c", "5", "-i", "0.2", "10.0.1.20"]
    )
    if "100% packet loss" in ping_output or "0 received" in ping_output:
        raise RuntimeError(f"Connectivity failed on {path}:\n{ping_output}")

    ping_avg = parse_ping_ms(ping_output)

    iperf_output = host_command(
        "h1", [
            "iperf", "-c", "10.0.1.20", "-p", "5201",
            "-t", str(duration)
        ],
        timeout=duration + 15
    )
    throughput = parse_iperf_mbps(iperf_output)

    after = read_counters(path)
    deltas = counter_deltas(before, after)

    return {
        "path": path,
        "connectivity": "passed",
        "average_latency_ms": ping_avg,
        "throughput_mbps": throughput,
        "path_link_tx_byte_deltas": deltas,
        "traffic_observed_on_all_path_links": all(v > 0 for v in deltas.values())
    }

def run_switching_connectivity_test():
    results = []
    for path in ("P2", "P3", "P1", "P2", "P1"):
        select_path(path)
        output = host_command(
            "h1", ["ping", "-c", "3", "-i", "0.2", "10.0.1.20"]
        )
        received = re.search(r"(\d+) received", output)
        count = int(received.group(1)) if received else 0
        results.append({
            "path": path,
            "received_packets": count,
            "connectivity_passed": count > 0
        })
    return results

def write_synthetic_capacity_csv(csv_path):
    rows = [
        ("s1_to_s2", "L3", 10.0),
        ("s2_to_s4", "L4", 10.0),
        ("s1_to_s3", "L5", 10.0),
        ("s3_to_s4", "L6", 10.0),
        ("s1_to_s4", "L7", 10.0),
    ]
    with csv_path.open("w", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=["link", "tx_mbps"]
        )
        writer.writeheader()
        for name, _, rate in rows:
            writer.writerow({"link": name, "tx_mbps": rate})

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=int, default=4)
    parser.add_argument("--demand-mbps", type=float, default=2.0)
    parser.add_argument("--scenario", choices=["low", "nominal", "high"],
                        default="nominal")
    args = parser.parse_args()

    if OUTPUT.exists():
        raise FileExistsError(
            f"{OUTPUT} already exists. Refusing to overwrite it."
        )

    if get_status()["connected_switches"] != [1, 2, 3, 4]:
        raise RuntimeError("Not all four switches are connected.")

    # Confirm host processes and H1-H2 reachability before testing.
    host_command("h1", ["ping", "-c", "2", "10.0.1.20"])

    print("Authenticating sudo for the test...")
    subprocess.run(["sudo", "-v"], check=True)

    print("Starting iperf server on H2 port 5201...")
    server = subprocess.Popen(
        ["sudo", "mnexec", "-a", str(HOST_PIDS["h2"]),
         "iperf", "-s", "-p", "5201"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    try:
        deadline = time.time() + 10
        while time.time() < deadline:
            if server.poll() is not None:
                raise RuntimeError("iperf server exited before becoming ready.")
            listening = host_command("h2", ["ss", "-ltn"])
            if ":5201" in listening:
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("iperf server did not listen on port 5201.")

        print("iperf server is ready.")
        switching = run_switching_connectivity_test()

        measurements = [
            run_path_measurement(path, args.duration)
            for path in ("P1", "P2", "P3")
        ]

        # All five links are assigned their full 10 Mbps capacity.
        # Adding the requested demand must make every candidate infeasible.
        synthetic_csv = PROJECT_ROOT / "Phase_8/results/no_feasible_test.csv"
        if synthetic_csv.exists():
            raise FileExistsError(
                f"{synthetic_csv} already exists; refusing to overwrite."
            )
        write_synthetic_capacity_csv(synthetic_csv)

        before_path = get_status()["selected_path"]
        no_feasible_result = optimize(
            csv_path=synthetic_csv,
            demand_mbps=args.demand_mbps,
            duration=args.duration,
            scenario=args.scenario
        )
        after_path = get_status()["selected_path"]

        no_feasible_passed = (
            no_feasible_result.get("selected_path") is None
            and before_path == after_path
        )

        report = {
            "measurement_type": "live OVS counters and controlled traffic",
            "switching_connectivity": switching,
            "switching_connectivity_passed": all(
                item["connectivity_passed"] for item in switching
            ),
            "per_path_measurements": measurements,
            "all_paths_carried_traffic": all(
                item["traffic_observed_on_all_path_links"]
                for item in measurements
            ),
            "no_feasible_path_test": {
                "optimizer_result": no_feasible_result,
                "controller_path_before": before_path,
                "controller_path_after": after_path,
                "passed": no_feasible_passed,
                "note": "Synthetic full-capacity telemetry was used for this case."
            },
            "limitations": [
                "Throughput and latency are measured after path selection; they are not optimizer-enforced QoS constraints.",
                "REST acceptance/status does not independently confirm OpenFlow barrier completion.",
                "The no-feasible case uses synthetic capacity telemetry, not live overload.",
                "OVS counters are virtual network measurements, not physical switch energy measurements."
            ]
        }

        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps(report, indent=2))
        print(json.dumps(report, indent=2))
        print(f"\nReport saved to: {OUTPUT}")

    finally:
        try:
            os.killpg(server.pid, signal.SIGTERM)
            server.wait(timeout=5)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            pass

if __name__ == "__main__":
    main()
