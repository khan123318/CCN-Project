# Phase 6 — Results and Analysis

## 1. Experiment Configuration

The initial Phase 6 experiment used the following configuration:

- Selected path: P3
- Path: H1-S1-S3-S4-H2
- Duration: 60 seconds
- Inventoried logical switches: 4
- Active switches: 3 (S1, S3 and S4)
- Idle switches: 1 (S2)
- Model: active-idle
- Measurement type: simulation estimate

## 2. Scenario Results

| Scenario | Active energy | Idle energy | Total energy |
|---|---:|---:|---:|
| Low | 900 J | 240 J | 1140 J |
| Nominal | 1260 J | 300 J | 1560 J |
| High | 1620 J | 360 J | 1980 J |

## 3. Calculation Details

Low scenario:
- Active: 3 x 5 W x 60 s = 900 J
- Idle: 1 x 4 W x 60 s = 240 J
- Total: 1140 J

Nominal scenario:
- Active: 3 x 7 W x 60 s = 1260 J
- Idle: 1 x 5 W x 60 s = 300 J
- Total: 1560 J

High scenario:
- Active: 3 x 9 W x 60 s = 1620 J
- Idle: 1 x 6 W x 60 s = 360 J
- Total: 1980 J

## 4. Interpretation

The estimated energy increases from the low to the high scenario because the assumed active and idle power values increase. The nominal scenario provides the central configured estimate for this initial experiment.

The results demonstrate that the calculation responds to the configured power assumptions and the active-idle switch classification.

## 5. Per-Switch Nominal Results

| Switch | State on P3 | Assumed power | Estimated energy |
|---|---|---:|---:|
| S1 | Active | 7 W | 420 J |
| S2 | Idle | 5 W | 300 J |
| S3 | Active | 7 W | 420 J |
| S4 | Active | 7 W | 420 J |

## 6. Relationship to Traffic Workloads

Phase 5 measured low, medium and high traffic workloads. Its mean utilization values across the monitored links were approximately:

| Workload | Mean utilization |
|---|---:|
| Low | 20.29% |
| Medium | 50.21% |
| High | 80.15% |

These utilization values describe observed network activity. They are not electrical power readings and were not used as direct wattage inputs in the current Phase 6 energy calculation.

## 7. Important Qualification

The reported joule values are logical-switch simulation estimates calculated from assumed power profiles. They must not be described as physical measurements, actual VM electricity consumption, or proven energy savings.

## 8. Conclusion

Phase 6 establishes a configurable and tested active-idle energy estimation baseline for the project's logical switches. It supports low, nominal and high sensitivity scenarios and produces reproducible results for the selected path and experiment duration. Later phases can use this baseline when evaluating energy-aware path decisions, provided performance trade-offs and model limitations are reported.
