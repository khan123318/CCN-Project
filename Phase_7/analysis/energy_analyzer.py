
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from Phase_6.energy_model.energy_model import calculate_energy

CONFIG_FILE = PROJECT_ROOT / "Phase_7/config/analysis_config.json"
OUTPUT_FILE = PROJECT_ROOT / "Phase_7/results/energy_analysis.json"


def load_analysis_config():
    """Load Phase 7 energy analysis settings."""

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        config = json.load(file)

    energy_config = config["energy_analysis"]

    return {
        "candidate_paths": energy_config["candidate_paths"],
        "scenarios": energy_config["scenarios"],
        "duration_seconds": energy_config["duration_seconds"]
    }


def analyze_energy():
    """
    Compare estimated energy consumption across all configured
    candidate paths and power scenarios using the Phase 6 model.
    """

    settings = load_analysis_config()

    candidate_paths = settings["candidate_paths"]
    scenarios = settings["scenarios"]
    duration_seconds = settings["duration_seconds"]

    path_results = {}

    # Calculate energy for every path-scenario combination.
    for path in candidate_paths:

        path_results[path] = {
            "scenarios": {}
        }

        for scenario in scenarios:

            result = calculate_energy(
                duration_seconds=duration_seconds,
                selected_path=path,
                scenario=scenario
            )

            path_results[path]["scenarios"][scenario] = result

    # Compare paths within each energy scenario.
    scenario_comparisons = {}

    for scenario in scenarios:

        rankings = []

        for path in candidate_paths:

            energy = path_results[path]["scenarios"][scenario][
                "total_energy_joules"
            ]

            rankings.append({
                "path": path,
                "total_energy_joules": energy
            })

        rankings.sort(key=lambda item: item["total_energy_joules"])

        scenario_comparisons[scenario] = {
            "ranking_lowest_energy_first": rankings,
            "lowest_energy_path": rankings[0]["path"]
        }

    return {
        "analysis_type": "phase6_energy_model_reuse",
        "measurement_type": "simulation_estimate",
        "duration_seconds": duration_seconds,
        "candidate_paths": candidate_paths,
        "scenarios": scenarios,
        "path_results": path_results,
        "scenario_comparisons": scenario_comparisons,
        "limitations": [
            "Energy values are estimates from the Phase 6 active-idle model.",
            "Power parameters are documented simulation assumptions.",
            "No physical electrical power measurements are performed.",
            "The model covers logical switches, not total VM or host energy.",
            "Phase 5 link utilization is not converted directly into watts.",
            "P1, P2 and P3 energy comparisons do not establish their network performance.",
            "Actual traffic routing must be independently verified before attributing measured performance to a path."
        ]
    }


def main():

    results = analyze_energy()

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("PHASE 7 ENERGY ANALYSIS: SUCCESS")
    print("=" * 55)

    print("Candidate paths:", ", ".join(results["candidate_paths"]))
    print("Scenarios:", ", ".join(results["scenarios"]))
    print("Duration:", results["duration_seconds"], "seconds")

    for scenario in results["scenarios"]:

        print(f"\n{scenario.upper()} SCENARIO")

        for item in results["scenario_comparisons"][scenario][
            "ranking_lowest_energy_first"
        ]:
            print(
                f"  {item['path']}: "
                f"{item['total_energy_joules']} J"
            )

        print(
            "  Lowest estimated energy:",
            results["scenario_comparisons"][scenario][
                "lowest_energy_path"
            ]
        )

    print("\nResults saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
