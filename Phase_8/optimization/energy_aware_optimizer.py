import argparse
import csv
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from Phase_6.energy_model.energy_model import calculate_energy

RESOURCE_FILE = PROJECT_ROOT / "Phase_6/config/resource_inventory.json"

PATH_LINKS = {
    "P1": ["L7"],
    "P2": ["L3", "L4"],
    "P3": ["L5", "L6"]
}

MONITORED_LINKS = {
    "s1_to_s2": "L3",
    "s2_to_s4": "L4",
    "s1_to_s3": "L5",
    "s3_to_s4": "L6",
    "s1_to_s4": "L7"
}


def load_latest_telemetry(csv_path):
    latest = {}

    with open(csv_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        required = {"link", "tx_mbps"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("CSV must contain link and tx_mbps columns.")

        for row in reader:
            latest[row["link"]] = float(row["tx_mbps"])

    missing = set(MONITORED_LINKS) - set(latest)
    if missing:
        raise ValueError(
            f"Missing telemetry for links: {sorted(missing)}"
        )

    return {
        MONITORED_LINKS[name]: value
        for name, value in latest.items()
        if name in MONITORED_LINKS
    }


def optimize(csv_path, demand_mbps, duration, scenario):
    with open(RESOURCE_FILE, encoding="utf-8") as file:
        inventory = json.load(file)

    capacities = {
        link["id"]: link["capacity_mbps"]
        for link in inventory["links"]
        if link["capacity_mbps"] is not None
    }

    telemetry = load_latest_telemetry(csv_path)
    candidates = []

    for path, links in PATH_LINKS.items():
        link_results = []
        feasible = True

        for link_id in links:
            capacity = capacities[link_id]
            existing_load = telemetry[link_id]

            # Conservative admission: existing traffic remains
            # while the additional demand is introduced.
            projected_load = existing_load + demand_mbps
            projected_utilization = (
                projected_load / capacity
            ) * 100

            link_feasible = projected_load <= capacity
            feasible = feasible and link_feasible

            link_results.append({
                "link": link_id,
                "capacity_mbps": capacity,
                "observed_tx_mbps": round(existing_load, 4),
                "additional_demand_mbps": demand_mbps,
                "projected_load_mbps": round(projected_load, 4),
                "projected_utilization_percent": round(
                    projected_utilization, 2
                ),
                "feasible": link_feasible
            })

        energy = calculate_energy(duration, path, scenario)

        candidates.append({
            "path": path,
            "feasible": feasible,
            "estimated_energy_joules": energy["total_energy_joules"],
            "active_switches": energy["active_switches"],
            "link_evaluation": link_results
        })

    feasible_candidates = [
        item for item in candidates if item["feasible"]
    ]

    selected = (
        min(
            feasible_candidates,
            key=lambda item: item["estimated_energy_joules"]
        )
        if feasible_candidates else None
    )

    return {
        "project": "Energy-Aware Network Digital Twin",
        "phase": 8,
        "optimization": "QoS-constrained energy-aware path selection",
        "measurement_type": "simulation_estimate",
        "selection_mode": "recommendation_only",
        "demand_mbps": demand_mbps,
        "duration_seconds": duration,
        "power_scenario": scenario,
        "capacity_constraint": "projected_load <= configured_link_capacity",
        "selected_path": selected["path"] if selected else None,
        "selected_energy_joules": (
            selected["estimated_energy_joules"] if selected else None
        ),
        "candidates": candidates,
        "limitations": [
            "Path selection is a recommendation; Ryu rules are not changed.",
            "Only configured link capacity is enforced as a QoS constraint.",
            "TX telemetry represents one direction, not bidirectional traffic.",
            "Projected load assumes existing traffic remains during admission.",
            "Energy values are simulation estimates, not physical measurements."
        ]
    }


def main():
    parser = argparse.ArgumentParser(
        description="QoS-constrained energy-aware path optimizer."
    )
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--demand-mbps", required=True, type=float)
    parser.add_argument("--duration", type=float, default=5)
    parser.add_argument(
        "--scenario",
        choices=["low", "nominal", "high"],
        default="nominal"
    )
    args = parser.parse_args()

    if args.demand_mbps <= 0 or args.duration <= 0:
        parser.error("Demand and duration must be greater than zero.")

    result = optimize(
        args.csv,
        args.demand_mbps,
        args.duration,
        args.scenario
    )

    output = (
        PROJECT_ROOT / "Phase_8/results/phase8_optimization.json"
    )

    if output.exists():
        raise FileExistsError(
            f"{output} already exists. Refusing to overwrite it."
        )

    output.write_text(json.dumps(result, indent=4) + "\n",
                      encoding="utf-8")

    print(json.dumps(result, indent=4))
    print(f"\nResults saved to: {output}")


if __name__ == "__main__":
    main()
