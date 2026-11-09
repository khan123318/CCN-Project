# Phase 7 — Problem Analysis

## 1. Purpose

Phase 7 analyzes the experimental network measurements collected in Phase 5 and the modeled energy estimates produced in Phase 6. Its purpose is to evaluate network performance, link utilization, resource activity, and estimated energy consumption, identify potential optimization opportunities, and establish an evidence-based starting point for Phase 8.

## 2. Analysis Components

The Phase 7 implementation contains five analysis modules:

- **Data Loader:** Loads and parses the official Phase 5 monitored experiment data and Phase 6 configuration inputs.
- **Performance Analyzer:** Analyzes throughput, latency, ICMP packet loss, and TCP retransmissions where available.
- **Utilization Analyzer:** Evaluates monitored link utilization and classifies utilization using configurable thresholds.
- **Resource Analyzer:** Identifies active and idle logical switches for candidate paths P1, P2, and P3.
- **Energy Analyzer:** Compares modeled energy estimates for candidate paths under low, nominal, and high power scenarios.

The analysis configuration and generated outputs are maintained in the `config/` and `results/` directories.

## 3. Testing and Verification

The Phase 7 automated test suite contains 29 tests. All 29 tests passed.

Test results are recorded in:

`Phase_7/reports/phase7_test_results.txt`

The tests cover data parsing, dataset loading, performance statistics, utilization classification, resource classification, energy calculations, and integration of the analysis modules.

Passing software tests verifies the tested implementation behavior. It does not establish physical network performance or physical energy consumption.

## 4. Important Limitations and Assumptions

The following limitations must be considered when interpreting Phase 7 results:

1. **Performance measurements cover P3 only.** The Phase 5 performance experiments currently provide measurements for P3. P1 and P2 have not been experimentally measured. Therefore, the analysis must not claim that their network performance has been validated or compare their measured performance against P3.

2. **Energy values are modeled estimates.** Phase 6 energy values are calculated using configured power assumptions. They are not measurements from physical power meters or actual hardware. Results must be described as estimated or modeled energy consumption.

3. **QoS thresholds are not calibrated.** Minimum throughput, maximum latency, and maximum packet-loss policy values are currently unset. Consequently, Phase 7 does not claim formal QoS compliance or violation.

4. **Utilization thresholds are project assumptions.** The 30% low-utilization threshold and 70% high-utilization threshold are configurable analysis assumptions. They are not universal networking standards and should not be presented as such.

5. **Phase 7 identifies opportunities but does not implement optimization.** This phase performs analysis and identifies potential optimization opportunities. It does not change routing, install OpenFlow rules, switch off network devices, or implement power management. Such operational optimization belongs to Phase 8.

## 5. Interpretation Notes

- OVS link utilization represents observed traffic activity; it is not a direct measurement of electrical power.
- ICMP packet loss is not equivalent to TCP packet loss.
- A switch classified as idle is still powered and available in the modeled topology; idle classification does not mean that the switch has been physically powered off.
- The topology represents four logical virtual OVS switches, not four independently metered physical switches.
- Energy comparisons alone do not establish that a candidate path meets network performance requirements.
- Any future comparison of P1, P2, and P3 performance requires corresponding experiments under controlled and comparable conditions.

## 6. Phase 8 Handoff

Phase 7 provides analysis outputs and identifies areas for potential optimization. Phase 8 should use these findings as inputs when evaluating and demonstrating optimization strategies. Any claims of improved performance or reduced energy must be supported by appropriate before-and-after measurements or clearly identified modeling results.
