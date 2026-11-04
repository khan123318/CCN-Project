# Phase 6 — Energy Model Implementation Documentation

## 1. Project Context

Phase 6 develops a reproducible active/idle energy model for the four logical switches in the Energy-Aware Network Digital Twin.

The outputs are simulation estimates based on explicitly configured power assumptions. They are not physical power measurements.

## 2. Objectives

1. Define the energy-model resource boundary.
2. Assign documented active and idle power assumptions.
3. Classify switches using the selected forwarding path.
4. Calculate per-switch and total energy.
5. Evaluate low, nominal and high sensitivity scenarios.
6. Validate calculations through automated tests.
7. Store results in JSON format.

## 3. Project Files

- `config/resource_inventory.json`: switches, links and paths.
- `config/power_parameters.json`: power assumptions and scenarios.
- `energy_model/energy_model.py`: calculation implementation.
- `tests/test_energy_model.py`: automated tests.
- `results/phase6_energy_results.json`: calculated results.
- `documentation/`: technical documentation.

## 4. Resource Inventory

The topology contains four logical switches (S1–S4) and seven links (L1–L7). The energy calculation includes the four switches. Links remain in the inventory but are excluded from energy summation.

## 5. Power Scenarios

| Scenario | Idle Power | Active Power |
|---|---:|---:|
| Low | 4 W | 5 W |
| Nominal | 5 W | 7 W |
| High | 6 W | 9 W |

These values are illustrative simulation assumptions, not vendor specifications or measured power values.

## 6. Initial Experiment

- Path: P3 (H1 → S1 → S3 → S4 → H2)
- Duration: 60 seconds
- Active switches: S1, S3, S4
- Idle switch: S2

## 7. Software Workflow

The energy module loads the configuration files, validates the path and scenario, classifies switches, calculates per-switch energy, aggregates the total and optionally saves JSON results.

## 8. Execution

```bash
python3 Phase_6/energy_model/energy_model.py --duration 60 --path P3 --scenario all --output Phase_6/results/phase6_energy_results.json
```

Run tests:

```bash
python3 -m unittest discover -s Phase_6/tests -p "test_*.py" -v
```

## 9. Limitations

The four OVS switches are virtual instances hosted on one Ubuntu VM, not four separately powered physical switches. Their assumed power values do not represent actual VM electricity consumption. Active/idle status represents path membership, not measured CPU utilization or verified hardware sleep states. The model does not physically turn off switches.

## 10. Deliverables

Resource inventory, power configuration, energy calculation module, JSON results, automated tests and technical documentation.
