# Phase 9 — Final Experimental Evaluation

## 1. Objective

Phase 9 evaluated the Energy-Aware Network Digital Twin using controlled
network experiments, link-level traffic monitoring, and continuous
optimization with the existing Phase 8 controller.

## 2. Baseline performance

Three trials were conducted for each path.

| Metric | P1 | P2 | P3 |
|---|---:|---:|---:|
| Mean throughput (Mbps) | 9.5567 | 9.5500 | 9.5467 |
| Throughput standard deviation (Mbps) | 0.0153 | 0.0100 | 0.0115 |
| Average RTT (ms) | 0.0917 | 0.0820 | 0.0923 |
| Packet loss | 0% | 0% | 0% |

The measured throughput was very similar across all three paths.
P2 recorded the lowest average RTT in these trials. These small
differences do not establish a substantial performance advantage.

## 3. Controlled link-utilization evaluation

The controlled traffic tests identified the expected active links:

- P1: direct link L14.
- P2: links L12 and L24.
- P3: links L13 and L34.

Maximum source-side TX utilization recorded:

| Path | Active links | Maximum TX utilization |
|---|---|---:|
| P1 | L14 | 100.0651% |
| P2 | L12 and L24 | 100.7139% |
| P3 | L13 and L34 | 97.2865% |

These are sampling-based utilization estimates relative to nominal
10 Mbps link capacity. Values slightly above 100% should not be
interpreted as proof that the physical links exceeded their capacity.

The measurements support path-specific forwarding and traffic isolation.

## 4. Dynamic optimization evaluation

The continuous optimizer completed 37 iterations over approximately
86 seconds. Its recorded action counts were:

- already_selected: 10
- cooldown_active: 21
- path_changed: 6

Recorded transitions:

1. Iteration 9: P1 to P2.
2. Iteration 14: P2 to P1.
3. Iteration 19: P1 to P2.
4. Iteration 24: P2 to P1.
5. Iteration 29: P1 to P2.
6. Iteration 34: P2 to P1.

The controller's final reported selection was P1, with all four
switches connected. The controller accepted the path-change requests.

The optimizer's feasibility decisions used measured link traffic and
an additional requested demand of 1 Mbps. This was an admission-control
test; it was not a second generated traffic stream.

P3 was tested in the controlled baseline and utilization experiments,
but was not selected in this dynamic run.

## 5. Dynamic telemetry validation

The dynamic telemetry CSV contained 185 records: 37 samples for each
of five monitored links.

- s1_to_s2: 18 non-zero TX samples; maximum 10.201533 Mbps.
- s2_to_s4: 18 non-zero TX samples; maximum 9.969680 Mbps.
- s1_to_s4: 17 non-zero TX samples; maximum 9.664705 Mbps.
- s1_to_s3: no non-zero TX samples.
- s3_to_s4: no non-zero TX samples.

The two P3 links remained at zero in this run because P3 was not
selected. The telemetry therefore supports traffic observations on
P1 and P2, but does not demonstrate dynamic traffic on P3.

## 6. Energy evaluation and limitations

The optimizer uses a simulated energy model to compare feasible paths.
Energy values are estimates produced by the model, not direct physical
power measurements.

The experiments do not establish measured electrical energy savings.
Other limitations include:

- The controlled baseline contains three trials per path.
- Dynamic optimization was demonstrated on P1 and P2, not P3.
- Utilization is calculated from sampled counters and nominal capacity.
- The additional 1 Mbps demand is an admission request, not an
  independently generated traffic flow.
- The dynamic telemetry CSV contains aggregate samples; it does not
  independently establish per-path throughput for every switching
  interval.
- The optimizer's energy estimates depend on its configured model
  and assumptions.

## 7. Overall conclusion

The Phase 9 experiments demonstrate that the network topology supports
three distinct paths, that controlled traffic uses the expected links,
and that the continuous optimizer can change the selected path through
the Phase 8 controller while applying a cooldown mechanism.

Baseline throughput and packet loss were comparable across paths.
The dynamic experiment demonstrated six accepted P1/P2 path changes.
The energy-aware component provides model-based energy estimates;
physical energy savings have not been experimentally verified.

## 8. Generated artifacts

- baseline_comparison.csv
- link_utilization_comparison.csv
- dynamic_path_transitions.csv
- baseline_throughput.png
- baseline_rtt.png
- maximum_link_utilization.png
- dynamic_path_selection.png
