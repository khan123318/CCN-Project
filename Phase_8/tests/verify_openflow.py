import json
import re
import subprocess
import sys
import urllib.request

COOKIE = "cookie=0x504841534538"

PATHS = {
    "P1": [(1, 1, 4), (4, 4, 1)],
    "P2": [(1, 1, 2), (2, 1, 2), (4, 2, 1)],
    "P3": [(1, 1, 3), (3, 1, 2), (4, 3, 1)]
}


def get_controller_status():
    url = "http://127.0.0.1:8081/phase8/status"
    with urllib.request.urlopen(url, timeout=5) as response:
        return json.loads(response.read().decode())


def get_switch_flows(switch):
    result = subprocess.run(
        ["sudo", "ovs-ofctl", "-O", "OpenFlow13",
         "dump-flows", switch],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            "Cannot inspect {}: {}".format(switch, result.stderr)
        )

    return [
        line for line in result.stdout.splitlines()
        if COOKIE in line
    ]


def get_ports(line, switch):
    ingress = re.search(
        r'in_port=(?:"{}-eth(\d+)"|(\d+))'.format(switch),
        line
    )

    output = re.search(
        r'actions=.*?output:(?:"{}-eth(\d+)"|(\d+))'.format(switch),
        line
    )

    if not ingress or not output:
        return None

    in_port = int(ingress.group(1) or ingress.group(2))
    out_port = int(output.group(1) or output.group(2))

    return in_port, out_port


def main():
    status = get_controller_status()
    path = status.get("selected_path")

    if path not in PATHS:
        raise RuntimeError("Unknown controller path: {}".format(path))

    if set(status.get("connected_switches", [])) != {1, 2, 3, 4}:
        raise RuntimeError("Not all four switches are connected.")

    expected = {i: [] for i in range(1, 5)}

    for dpid, ingress, egress in PATHS[path]:
        expected[dpid] = [
            (ingress, egress),
            (egress, ingress)
        ]

    print("\nController selected path:", path)
    print("Connected switches:", status["connected_switches"])
    print("\n========== OPENFLOW VERIFICATION ==========")

    failures = []

    for dpid in range(1, 5):
        switch = "s{}".format(dpid)
        flows = get_switch_flows(switch)

        print("\n{}:".format(switch))
        print("Phase 8 flow entries:", len(flows))

        observed = {}

        for line in flows:
            ports = get_ports(line, switch)
            if ports:
                observed[ports] = observed.get(ports, 0) + 1

        expected_pairs = expected[dpid]

        if not expected_pairs:
            if flows:
                failures.append(
                    "{} contains unexpected Phase 8 rules".format(switch)
                )
            else:
                print("PASS: No Phase 8 rules expected.")
            continue

        if len(flows) != 4:
            failures.append(
                "{} expected 4 rules, found {}".format(
                    switch, len(flows)
                )
            )

        for pair in expected_pairs:
            count = observed.get(pair, 0)

            if count == 2:
                print("PASS: {} -> {} (2 rules)".format(*pair))
            else:
                failures.append(
                    "{} expected 2 rules for {} -> {}, found {}".format(
                        switch, pair[0], pair[1], count
                    )
                )

    print("\n========== FINAL RESULT ==========")

    if failures:
        print("FAIL: OpenFlow verification found problems.")
        for failure in failures:
            print("-", failure)
        sys.exit(1)

    print("PASS: All observed Phase 8 flow entries match", path)
    print("Controller state and OVS flow tables are consistent.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("VERIFICATION ERROR:", error)
        sys.exit(1)
