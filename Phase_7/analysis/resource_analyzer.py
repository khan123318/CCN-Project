
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Established paths from the Phase 4 topology.
PATHS = {
    "P1": ["S1", "S4"],
    "P2": ["S1", "S2", "S4"],
    "P3": ["S1", "S3", "S4"],
}

# Logical switches included in the Phase 6 resource inventory.
SWITCHES = ["S1", "S2", "S3", "S4"]


def classify_resources(selected_path):
    """
    Classify logical switches as active or idle for a selected path.

    A switch is active if it belongs to the selected path.
    Other switches are classified as idle, not powered off.
    """

    if selected_path not in PATHS:
        raise ValueError(
            f"Invalid path: {selected_path}. "
            f"Expected one of {list(PATHS.keys())}."
        )

    active_switches = PATHS[selected_path]
    idle_switches = [
        switch for switch in SWITCHES
        if switch not in active_switches
    ]

    total_switches = len(SWITCHES)
    active_count = len(active_switches)
    idle_count = len(idle_switches)

    return {
        "selected_path": selected_path,
        "path_switches": active_switches,
        "active_switches": active_switches,
        "idle_switches": idle_switches,
        "total_switch_count": total_switches,
        "active_switch_count": active_count,
        "idle_switch_count": idle_count,
        "active_resource_percentage": round(
            (active_count / total_switches) * 100, 4
        ),
        "idle_resource_percentage": round(
            (idle_count / total_switches) * 100, 4
        ),
    }


def analyze_resources():
    """
    Analyze logical switch allocation for all configured paths.
    """

    results = {}

    for path_name in PATHS:
        results[path_name] = classify_resources(path_name)

    return {
        "analysis_type": "logical_switch_resource_allocation",
        "measurement_type": "topology_based_classification",
        "resource_scope": "logical_switches",
        "switch_inventory": SWITCHES,
        "path_definitions": PATHS,
        "path_analysis": results,
        "limitations": [
            "Resource classification is based on configured path membership.",
            "Active means included in the selected path.",
            "Idle means not included in the selected path; it does not mean powered off.",
            "This analysis does not measure CPU, memory, physical power, or hardware utilization.",
            "The four logical switches are virtual OVS switches and are not four separately powered physical devices."
        ]
    }


def main():
    results = analyze_resources()

    output_file = (
        PROJECT_ROOT /
        "Phase_7/results/resource_analysis.json"
    )

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("PHASE 7 RESOURCE ANALYSIS: SUCCESS")
    print("=" * 45)

    for path_name, metrics in results["path_analysis"].items():
        print(f"\n{path_name}")
        print("Active switches:", metrics["active_switches"])
        print("Idle switches:", metrics["idle_switches"])
        print("Active resources:",
              metrics["active_resource_percentage"], "%")
        print("Idle resources:",
              metrics["idle_resource_percentage"], "%")

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()
