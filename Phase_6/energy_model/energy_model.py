"""
Module: energy_model.py
Project: Energy-Aware Network Digital Twin
Phase: 6 - Energy Model

Purpose:
    Estimate energy consumption for the logical switches in the
    network topology using an active/idle power model.

Method:
    Each switch on the selected forwarding path is classified as active.
    All other inventoried switches are classified as idle.

    Energy is calculated independently for each switch:

        Energy (Joules) = Power (Watts) * Duration (Seconds)

    Total network-level modeled energy is the sum of switch energy.

Important limitations:
    - Power values are illustrative simulation assumptions.
    - No physical power meter is used.
    - Logical switches are virtual OVS instances hosted on one VM.
    - Results must not be interpreted as measured VM or hardware energy.
    - Link energy is excluded from this model.

Usage:
    python3 Phase_6/energy_model/energy_model.py \
        --duration 60 --path P3 --scenario all
"""

import argparse
import json
from pathlib import Path
from typing import Any, Dict


# Resolve the repository root from this source file's location.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Configuration files provide topology and power assumptions.
RESOURCE_FILE = PROJECT_ROOT / "Phase_6/config/resource_inventory.json"
POWER_FILE = PROJECT_ROOT / "Phase_6/config/power_parameters.json"


def load_json(file_path: Path) -> Dict[str, Any]:
    """
    Load and parse a JSON configuration file.

    Args:
        file_path: Path to the JSON file.

    Returns:
        Dictionary containing the parsed JSON data.

    Raises:
        FileNotFoundError: If the configuration file does not exist.
        json.JSONDecodeError: If the file contains invalid JSON.
    """
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_energy(
    duration_seconds: float,
    selected_path: str,
    scenario: str
) -> Dict[str, Any]:
    """
    Calculate estimated energy consumption for all inventoried switches.

    Switches present in the selected path are classified as active.
    Remaining inventoried switches are classified as idle.

    The energy of each switch is calculated using:

        E_i = P_i * t

    Total energy is:

        E_total = sum(E_i)

    Args:
        duration_seconds: Experiment duration in seconds.
        selected_path: Valid topology path identifier (P1, P2 or P3).
        scenario: Power scenario (low, nominal or high).

    Returns:
        Dictionary containing:
            - Selected path and experiment duration.
            - Active and idle switch classifications.
            - Per-switch power and energy estimates.
            - Total estimated energy in joules.
            - Explicit indication that results are not physical measurements.

    Raises:
        ValueError: If duration, path, scenario or power parameters are invalid.
        FileNotFoundError: If a required configuration file is missing.
        json.JSONDecodeError: If a configuration file contains invalid JSON.
    """
    if duration_seconds <= 0:
        raise ValueError("Experiment duration must be greater than zero.")

    resources = load_json(RESOURCE_FILE)
    power_config = load_json(POWER_FILE)

    # Validate the requested sensitivity scenario.
    if scenario not in power_config["sensitivity_scenarios"]:
        raise ValueError(f"Unknown scenario: {scenario}")

    # Validate the selected path against the topology inventory.
    if selected_path not in resources["paths"]:
        raise ValueError(f"Unknown path: {selected_path}")

    switches = [item["id"] for item in resources["switches"]]
    path_nodes = resources["paths"][selected_path]

    # Only inventoried switches appearing on the path are active.
    active_switches = set(path_nodes).intersection(switches)

    if not active_switches:
        raise ValueError("Selected path does not contain any known switches.")

    # Retrieve the power assumptions for the selected scenario.
    power = power_config["sensitivity_scenarios"][scenario]

    idle_power = power["idle_power_watts"]
    active_power = power["active_power_watts"]

    if idle_power < 0 or active_power < idle_power:
        raise ValueError(
            "Power parameters must be non-negative and "
            "active power must be >= idle power."
        )

    switch_results = []
    total_energy = 0.0

    for switch_id in switches:

        # Determine the modeled operating state of this switch.
        state = "active" if switch_id in active_switches else "idle"

        # Select the corresponding assumed power value.
        power_watts = active_power if state == "active" else idle_power

        # Apply E = P * t, where watts multiplied by seconds gives joules.
        energy_joules = power_watts * duration_seconds

        total_energy += energy_joules

        switch_results.append({
            "switch_id": switch_id,
            "state": state,
            "power_watts": power_watts,
            "duration_seconds": duration_seconds,
            "energy_joules": round(energy_joules, 4)
        })

    return {
        "model_type": "active_idle",
        "measurement_type": "simulation_estimate",
        "scenario": scenario,
        "selected_path": selected_path,
        "path_nodes": path_nodes,
        "duration_seconds": duration_seconds,
        "active_switches": sorted(active_switches),
        "idle_switches": sorted(set(switches) - active_switches),
        "idle_power_watts": idle_power,
        "active_power_watts": active_power,
        "switch_results": switch_results,
        "total_energy_joules": round(total_energy, 4),
        "energy_unit": "joules",
        "physical_power_measurement": False
    }


def main() -> None:
    """
    Parse command-line arguments and execute energy calculations.

    Supported options:
        --duration: Experiment duration in seconds.
        --path: Selected network path.
        --scenario: low, nominal, high or all.
        --output: Optional path for saving JSON results.

    Returns:
        None. Results are printed and optionally saved to a JSON file.
    """
    parser = argparse.ArgumentParser(
        description="Calculate estimated logical-switch energy."
    )

    parser.add_argument(
        "--duration",
        type=float,
        default=60.0,
        help="Experiment duration in seconds (default: 60)."
    )

    parser.add_argument(
        "--path",
        default="P3",
        help="Selected network path: P1, P2 or P3 (default: P3)."
    )

    parser.add_argument(
        "--scenario",
        choices=["low", "nominal", "high", "all"],
        default="all",
        help="Power sensitivity scenario (default: all)."
    )

    parser.add_argument(
        "--output",
        type=Path,
        help="Optional output JSON file path."
    )

    args = parser.parse_args()

    # Expand "all" into the three configured sensitivity scenarios.
    scenarios = (
        ["low", "nominal", "high"]
        if args.scenario == "all"
        else [args.scenario]
    )

    results = {
        "project": "Energy-Aware Network Digital Twin",
        "model_scope": "logical_switches",
        "results": [
            calculate_energy(args.duration, args.path, scenario)
            for scenario in scenarios
        ]
    }

    formatted_results = json.dumps(results, indent=4)

    # Save the results when an output path is provided.
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            formatted_results + "\n",
            encoding="utf-8"
        )
        print(f"Results saved to: {args.output}")

    print(formatted_results)


if __name__ == "__main__":
    main()
