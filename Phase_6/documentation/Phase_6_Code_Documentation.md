# Phase 6 — Code Documentation

## 1. Source File

`energy_model/energy_model.py` calculates estimated energy consumption for logical switches.

## 2. Imported Libraries

| Library | Purpose |
|---|---|
| argparse | Command-line arguments |
| json | Configuration and result serialization |
| pathlib | Filesystem paths |
| typing | Type annotations |

## 3. Configuration Paths

`PROJECT_ROOT` identifies the repository root.

`RESOURCE_FILE` points to the resource inventory JSON.

`POWER_FILE` points to the power parameters JSON.

## 4. Function: load_json()

Input: `file_path`, a Path object.

Purpose: Opens and parses a JSON configuration file.

Return: A Python dictionary containing parsed data.

Possible errors: FileNotFoundError for a missing file and json.JSONDecodeError for invalid JSON.

## 5. Function: calculate_energy()

Inputs: `duration_seconds`, `selected_path` and `scenario`.

Purpose: Calculates estimated energy for every inventoried switch.

Processing sequence:
1. Validates positive duration.
2. Loads resource and power configuration.
3. Validates scenario and path.
4. Retrieves switch identifiers.
5. Identifies switches on the selected path.
6. Classifies switches as active or idle.
7. Retrieves power assumptions.
8. Validates power values.
9. Calculates per-switch energy.
10. Aggregates total energy.
11. Returns structured results.

Active switches are identified using the intersection between the selected path nodes and inventoried switch identifiers.

Energy calculation: `energy_joules = power_watts * duration_seconds`.

Possible errors: ValueError, FileNotFoundError and json.JSONDecodeError.

## 6. Function: main()

Purpose: Provides the command-line interface.

| Argument | Purpose | Default |
|---|---|---|
| --duration | Duration in seconds | 60 |
| --path | Selected path | P3 |
| --scenario | low, nominal, high or all | all |
| --output | Optional JSON output file | None |

The function executes the requested scenario calculations, formats the results as JSON, optionally saves them and prints them to the terminal.

## 7. Main Entry Point

`if __name__ == '__main__':` calls main() when the file is executed directly.

## 8. Test File

`tests/test_energy_model.py` uses Python unittest to verify scenario calculations, path classification and invalid inputs.

## 9. Configuration Files

`resource_inventory.json` contains switches, DPIDs, links and paths.

`power_parameters.json` contains model scope, units, power values, sensitivity scenarios and assumptions.

## 10. Results File

`results/phase6_energy_results.json` stores scenario outputs, individual switch estimates and aggregate energy.

## 11. Reproducibility

Run the energy model with the same configuration, duration, path and scenario to reproduce the deterministic calculation.
