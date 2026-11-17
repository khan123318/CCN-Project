# Phase 10 — Baseline and Energy-Aware Comparative Analysis

## 1. Objective

Compare the measured performance of the three network paths with the
energy estimates and dynamic decisions produced by the energy-aware
optimizer.

## 2. Measured network performance

| Path | Throughput (Mbps) | Average RTT (ms) | Packet loss |
|---|---:|---:|---:|
| P1 | 9.5567 | 0.0917 | 0.00% |
| P2 | 9.5500 | 0.0820 | 0.00% |
| P3 | 9.5467 | 0.0923 | 0.00% |

These are Phase 9 controlled measurements. Throughput is similar across
the paths, and all three recorded zero packet loss. P2 recorded the
lowest average RTT in the available trials.

## 3. Modelled energy comparison

The Phase 6 active/idle logical-switch model was applied for a common
5-second interval.

| Path | Nominal estimated energy |
|---|---:|
| P1 | 120.00 J |
| P2 | 130.00 J |
| P3 | 130.00 J |

P1 has two active logical switches. P2 and P3 each have three.
The nominal model therefore estimates P1 at
7.69% less energy than P2 or P3
for the same interval.

These are model estimates, not measured electrical energy savings.
The model excludes link energy and uses illustrative switch power values.

## 4. Dynamic optimizer evaluation

The dynamic experiment contains 37 recorded decisions.

Action counts:
- already_selected: 10
- cooldown_active: 21
- path_changed: 6

Recommended path counts:
- P1: 25
- P2: 12

Controller-reported path counts:
- P1: 22
- P2: 15

The optimizer evaluates candidate paths using its configured energy model
and link-capacity feasibility checks. The dynamic experiment includes
controller-reported selections; this is distinct from the optimizer's
candidate energy estimates.

## 5. Energy-performance interpretation

The measurements show that the three paths have similar throughput and
zero packet loss in the controlled trials. P2 has the lowest measured
average RTT, while P1 has the lowest estimated logical-switch energy.

This represents a modelled energy-performance trade-off: P1 is the
lowest-energy candidate under the configured assumptions, while P2
recorded the lowest average RTT. The available experiments do not prove
that choosing P1 dynamically produces physical energy savings.

## 6. Sensitivity analysis

Low, nominal and high power assumptions were applied to all three paths.
See `energy_path_comparison.csv` and
`energy_sensitivity_comparison.png`.

The relative active-switch advantage of P1 remains under all three
configured scenarios because each scenario assigns the same power
profile to every logical switch.

## 7. Limitations

- Energy values are simulation estimates, not physical measurements.
- Link energy is excluded.
- All four logical switches remain powered; idle switches are not assumed
  to consume zero energy.
- The controlled performance measurements and dynamic optimizer run
  are different experimental records.
- The dynamic telemetry does not establish independent throughput
  measurements for every path-switching interval.
- The results do not establish a statistically significant performance
  advantage from the small observed differences.

## 8. Conclusion

Phase 9 established measured performance and dynamic path-selection
behaviour. Phase 10 adds a common-duration, three-scenario energy
comparison using the existing Phase 6 model.

P1 has the lowest estimated logical-switch energy, while P2 has the
lowest measured average RTT. The evidence supports a model-based
energy-performance comparison, but not a claim of physically measured
energy savings.

## 9. Generated artifacts

- energy_path_comparison.csv
- energy_savings_comparison.csv
- measured_performance_comparison.csv
- measured_utilization_comparison.csv
- dynamic_optimizer_summary.csv
- energy_sensitivity_comparison.png
- measured_throughput_comparison.png
- measured_latency_comparison.png
- Phase_10_Final_Report.md
