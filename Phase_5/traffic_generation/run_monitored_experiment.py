
import argparse
import json
import os
import pathlib
import subprocess
import sys
import time
import uuid


PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[2]

MONITOR_DIR = PROJECT_ROOT / "Phase_5" / "monitoring"
RAW_DIR = PROJECT_ROOT / "Phase_5" / "data" / "raw"


def find_mininet_host_pid(host):
    """Find the PID of a Mininet host shell."""

    pattern = f"bash --norc --noediting -is mininet:{host}"

    result = subprocess.run(
        ["pgrep", "-f", pattern],
        capture_output=True,
        text=True
    )

    pids = [
        line.strip()
        for line in result.stdout.splitlines()
        if line.strip()
    ]

    if len(pids) != 1:
        raise RuntimeError(
            f"Expected exactly one PID for {host}, found: {pids}"
        )

    return pids[0]


def main():
    parser = argparse.ArgumentParser(
        description="Run a monitored Phase 5 traffic experiment."
    )

    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--level", default="low")
    parser.add_argument("--bandwidth", default="2M")
    parser.add_argument("--duration", type=int, default=60)
    parser.add_argument("--source", default="h1")
    parser.add_argument("--destination", default="10.0.1.20")

    args = parser.parse_args()

    if args.run < 1:
        raise ValueError("Run number must be at least 1.")

    if args.duration < 1:
        raise ValueError("Duration must be at least 1 second.")

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    prefix = f"{args.level}_monitored_run{args.run}"

    iperf_file = RAW_DIR / f"{prefix}.json"
    ping_file = RAW_DIR / f"{prefix}_ping.txt"
    ovs_file = RAW_DIR / f"{prefix}_ovs.csv"

    output_files = [iperf_file, ping_file, ovs_file]

    for output_file in output_files:
        if output_file.exists():
            raise FileExistsError(
                f"Output already exists; refusing to overwrite: "
                f"{output_file}"
            )

        signal_id = uuid.uuid4().hex

        signal_file = RAW_DIR / f".{prefix}_{signal_id}.start"
        ready_file = RAW_DIR / f".{prefix}_{signal_id}.ready"

    ping_process = None
    ovs_process = None

    print("Preparing synchronized experiment...")
    print(f"Run: {prefix}")
    print(f"Bandwidth: {args.bandwidth}")
    print(f"Duration: {args.duration} seconds")
    print(f"Source: {args.source}")
    print(f"Destination: {args.destination}")

    host_pid = find_mininet_host_pid(args.source)
    print(f"Mininet PID: {host_pid}")

    ping_command = [
        sys.executable,
        str(MONITOR_DIR / "ping_monitor.py"),
        "--source",
        args.source,
        "--destination",
        args.destination,
        "--duration",
        str(args.duration),
        "--output",
        str(ping_file),
        "--start-signal",
        str(signal_file),
    ]

    ovs_command = [
        "sudo",
        sys.executable,
        str(MONITOR_DIR / "ovs_monitor.py"),
        "--duration",
        str(args.duration),
        "--output",
        str(ovs_file),
        "--start-signal",
        str(signal_file),
        "--ready-signal",
        str(ready_file),
    ]

    iperf_command = [
        "sudo",
        "mnexec",
        "-a",
        host_pid,
        "iperf3",
        "-c",
        args.destination,
        "-b",
        args.bandwidth,
        "-t",
        str(args.duration),
        "-i",
        "1",
        "-J",
    ]

    try:
        # Check sudo access before starting the monitors.
        subprocess.run(
            ["sudo", "-n", "true"],
            check=True
        )

        # Start ping and OVS monitors. Both wait for the same signal.
        ping_process = subprocess.Popen(
            ping_command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        ovs_process = subprocess.Popen(
            ovs_command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        # Wait until OVS has captured its initial counter baseline.
        ready_timeout = 15
        ready_wait_start = time.monotonic()

        while not ready_file.exists():
            if ovs_process.poll() is not None:
                stdout, stderr = ovs_process.communicate()
                raise RuntimeError(
                    f"OVS monitor stopped before becoming ready.\n"
                    f"STDOUT: {stdout}\nSTDERR: {stderr}"
                )

            if time.monotonic() - ready_wait_start > ready_timeout:
                raise RuntimeError(
                    "Timed out waiting for OVS readiness signal."
                )

            time.sleep(0.05)

        if ping_process.poll() is not None:
            stdout, stderr = ping_process.communicate()
            raise RuntimeError(
                f"Ping monitor stopped before start.\n"
                f"STDOUT: {stdout}\nSTDERR: {stderr}"
            )

        if ovs_process.poll() is not None:
            stdout, stderr = ovs_process.communicate()
            raise RuntimeError(
                f"OVS monitor stopped before start.\n"
                f"STDOUT: {stdout}\nSTDERR: {stderr}"
            )

        print("\nReleasing shared experiment start signal...")

        # Release both monitoring processes.
        signal_file.touch()

        # Start traffic from the Mininet source host.
        experiment_start = time.time()

        iperf_result = subprocess.run(
            iperf_command,
            capture_output=True,
            text=True,
            timeout=args.duration + 30,
        )

        experiment_end = time.time()

        if iperf_result.returncode != 0:
            raise RuntimeError(
                f"iperf3 failed:\n{iperf_result.stderr}"
            )

        try:
            iperf_data = json.loads(iperf_result.stdout)
        except json.JSONDecodeError as error:
            raise RuntimeError(
                f"Could not parse iperf3 JSON: {error}"
            )

        # Wait for the monitoring processes to finish.
        ping_stdout, ping_stderr = ping_process.communicate(
            timeout=30
        )

        ovs_stdout, ovs_stderr = ovs_process.communicate(
            timeout=30
        )

        if ping_process.returncode != 0:
            raise RuntimeError(
                f"Ping monitor failed.\n"
                f"STDOUT: {ping_stdout}\n"
                f"STDERR: {ping_stderr}"
            )

        if ovs_process.returncode != 0:
            raise RuntimeError(
                f"OVS monitor failed.\n"
                f"STDOUT: {ovs_stdout}\n"
                f"STDERR: {ovs_stderr}"
            )

        # Validate iperf3 results.
        if "end" not in iperf_data:
            raise RuntimeError(
                "iperf3 JSON has no end summary."
            )

        # Validate the raw ping output saved by ping_monitor.py.
        if not ping_file.exists():
            raise RuntimeError(
                "Ping output file is missing."
            )

        ping_raw = ping_file.read_text()

        if "packets transmitted" not in ping_raw.lower():
            raise RuntimeError(
                "Ping packet statistics are missing."
            )

        # Validate OVS output.
        if not ovs_file.exists() or ovs_file.stat().st_size == 0:
            raise RuntimeError(
                "OVS output is missing or empty."
            )

        # Save iperf3 results only after validation.
        iperf_file.write_text(
            json.dumps(iperf_data, indent=2)
        )

        # Update the Digital Twin from the completed OVS telemetry.
        twin_output_dir = (
            PROJECT_ROOT / "Phase_5" / "data" / "processed"
        )
        twin_output_dir.mkdir(parents=True, exist_ok=True)

        twin_file = twin_output_dir / f"{prefix}_twin.json"

        twin_command = [
            sys.executable,
            str(MONITOR_DIR / "csv_to_digital_twin.py"),
            "--input",
            str(ovs_file),
            "--output",
            str(twin_file),
        ]

        twin_result = subprocess.run(
            twin_command,
            capture_output=True,
            text=True,
        )

        if twin_result.returncode != 0:
            print(
                "\nWARNING: Experiment data collection completed, "
                "but the Digital Twin update failed.",
                file=sys.stderr
            )
            print(twin_result.stdout, file=sys.stderr)
            print(twin_result.stderr, file=sys.stderr)
        else:
            print(twin_result.stdout)
            print(f"Digital Twin state: {twin_file}")

        print("\nExperiment data collection completed successfully.")
        print(f"iperf3 results: {iperf_file}")
        print(f"Ping results:   {ping_file}")
        print(f"OVS results:    {ovs_file}")
        print(
            f"Experiment start timestamp: {experiment_start}"
        )
        print(
            f"Experiment end timestamp:   {experiment_end}"
        )

    except Exception as error:
        print(
            f"\nExperiment failed: {error}",
            file=sys.stderr
        )

        # Stop any monitors that are still running.
        for process in [ping_process, ovs_process]:
            if process is not None and process.poll() is None:
                process.terminate()

                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()

        # Remove incomplete experiment outputs.
        for output_file in output_files:
            if output_file.exists():
                output_file.unlink()

        raise

    finally:
        for temporary_file in [signal_file, ready_file]:
            if temporary_file.exists():
                temporary_file.unlink()


if __name__ == "__main__":
    main()
