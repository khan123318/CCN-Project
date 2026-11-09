# Phase 7 — Consolidated Problem Analysis Report

**Project:** Energy-Aware Network Digital Twin  
**Phase:** 7 — Problem Analysis  
**Analysis duration:** 60 seconds per experiment  
**Experimental workloads:** Low (2 Mbps), Medium (5 Mbps), High (8 Mbps)  
**Repetitions:** 3 per workload  
**Measured path:** P3

---

## 1. Executive Summary

Phase 7 analyzes the monitored network experiments from Phase 5 and the modeled switch-energy estimates from Phase 6.

The analysis covers network performance, link utilization, logical-switch resource classification, and estimated energy consumption across candidate paths P1, P2, and P3.

The measured P3 results show that throughput increased with the configured workload, while average RTT and ICMP packet loss also increased. Both monitored P3 links showed utilization increasing from approximately 20% under low workload to approximately 80% under high workload.

The topology-based resource analysis identifies P1 as using two active logical switches, compared with three for P2 and P3. The Phase 6 energy model consequently estimates lower switch energy for P1 under all three power scenarios.

These results identify potential optimization opportunities. They do not establish that P1 provides better network performance, because P1 and P2 have not been experimentally measured.

## 2. Objectives

The objectives of Phase 7 are to:

- Analyze measured throughput, latency, and ICMP packet loss.
- Examine monitored link utilization under different workloads.
- Classify active and idle logical switches for candidate paths.
- Compare modeled switch-energy estimates across candidate paths.
- Identify evidence-based optimization opportunities for Phase 8.
- Document measurement limitations and modeling assumptions.

## 3. Data Sources and Methodology

### 3.1 Phase 5 experimental data

The performance and utilization analysis uses the official Phase 5 monitored dataset:

| Workload | Target bandwidth | Repetitions | Duration per run |
|---|---:|---:|---:|
| Low | 2 Mbps | 3 | 60 seconds |
| Medium | 5 Mbps | 3 | 60 seconds |
| High | 8 Mbps | 3 | 60 seconds |

The monitored path was P3:

H1 → S1 → S3 → S4 → H2

The analysis uses iperf3 JSON output, ping measurements, and OVS interface statistics.

### 3.2 Performance metrics

The performance analyzer evaluates:

- Sender throughput (Mbps).
- Receiver throughput (Mbps).
- Average RTT (ms).
- ICMP packet loss (%).
- TCP retransmissions, where available.

Statistics include mean, minimum, maximum, and standard deviation across the three repetitions.

### 3.3 Link utilization

The utilization analyzer evaluates the monitored links:

- S1 to S3 (L5).
- S3 to S4 (L6).

The configured classification thresholds are:

| Classification | Utilization |
|---|---:|
| Low | Below 30% |
| Medium | 30% to 70%, inclusive |
| High | Above 70% |

These thresholds are project-defined analysis assumptions, not universal networking standards.

### 3.4 Resource classification

The resource analyzer uses configured topology path membership to classify logical switches as active or idle.

A switch is classified as active when it belongs to the candidate path. A switch not included in the path is classified as idle.

### 3.5 Energy analysis

The energy analyzer reuses the Phase 6 active-idle switch-energy model.

It evaluates P1, P2, and P3 for low, nominal, and high power scenarios over 60 seconds.

Energy values are model estimates, not physical power measurements.

## 4. Performance Analysis — Measured P3 Results

The following table presents mean results across three repetitions per workload.

| Metric | Low (2 Mbps) | Medium (5 Mbps) | High (8 Mbps) |
|---|---:|---:|---:|
| Sender throughput (Mbps) | 2.0096 | 5.0153 | 8.0034 |
| Receiver throughput (Mbps) | 2.0096 | 4.9996 | 7.9789 |
| Average RTT (ms) | 19.280 | 36.349 | 117.717 |
| ICMP packet loss (%) | 0.0000 | 0.1203 | 0.2377 |
| TCP retransmissions (mean) | 0.3333 | 0 | 0.3333 |

### 4.1 Findings

- Receiver throughput increased with the configured workload.
- Average RTT increased from 19.280 ms under low workload to 117.717 ms under high workload.
- ICMP packet loss was zero in the low workload and nonzero on average in medium and high workloads.
- Mean TCP retransmissions were low in all three workload groups.

The high-workload RTT is notably higher than the low-workload RTT. This indicates increased delay under the tested high-load conditions.

These findings describe the tested P3 experiments only. They do not establish a comparison between P1, P2, and P3.

**Visualization:** `visualizations/p3_throughput_and_latency.png`

## 5. Link Utilization Analysis — Measured P3 Results

Mean utilization across three repetitions:

| Workload | S1 to S3 (L5) | Classification | S3 to S4 (L6) | Classification |
|---|---:|---|---:|---|
| Low | 20.3119% | Low | 20.2673% | Low |
| Medium | 50.0752% | Medium | 50.3438% | Medium |
| High | 80.1243% | High | 80.1710% | High |

### 5.1 Findings

- Both monitored links exhibited similar mean utilization.
- Utilization increased consistently with workload.
- Under high workload, both links crossed the configured 70% high-utilization threshold.
- The observations suggest that higher offered traffic is associated with greater link activity in the tested P3 path.

OVS utilization measures network traffic activity. It does not directly measure electrical power consumption.

**Visualization:** `visualizations/p3_link_utilization.png`

## 6. Resource Analysis — Candidate Paths

The topology contains four logical switches: S1, S2, S3, and S4.

| Candidate path | Active switches | Idle switches | Active (%) | Idle (%) |
|---|---:|---:|---:|---:|
| P1 | 2 (S1, S4) | 2 (S2, S3) | 50% | 50% |
| P2 | 3 (S1, S2, S4) | 1 (S3) | 75% | 25% |
| P3 | 3 (S1, S3, S4) | 1 (S2) | 75% | 25% |

### 6.1 Findings

- P1 uses the fewest logical switches in the configured topology.
- P2 and P3 each use three active logical switches.
- P1 has two switches classified as idle, compared with one for P2 and P3.

This classification is based on topology membership only. Idle switches remain powered and available; they are not physically switched off.

The analysis does not measure CPU utilization, memory utilization, hardware activity, or physical power.

**Visualization:** `visualizations/path_resource_classification.png`

## 7. Energy Analysis — Modeled Estimates

The Phase 6 energy model was evaluated for a 60-second duration.

| Candidate path | Low scenario (J) | Nominal scenario (J) | High scenario (J) |
|---|---:|---:|---:|
| P1 | 1080 | 1440 | 1800 |
| P2 | 1140 | 1560 | 1980 |
| P3 | 1140 | 1560 | 1980 |

### 7.1 Findings

- P1 has the lowest modeled energy estimate in all three scenarios.
- P2 and P3 have equal modeled energy estimates in all three scenarios.
- The difference follows from the active-idle switch classification: P1 has two active and two idle switches, whereas P2 and P3 have three active and one idle switch.

These values are estimates calculated using the configured Phase 6 power assumptions. They are not measured energy consumption.

The model represents logical virtual OVS switches, not four independently metered physical devices. Link energy is not included, and Phase 5 link utilization is not converted into watts.

**Visualization:** `visualizations/modeled_energy_comparison.png`

## 8. Combined Interpretation

The Phase 7 results provide several observations:

1. The tested P3 path delivered receiver throughput close to the configured workload targets.
2. Average RTT increased substantially under the high workload.
3. Both monitored P3 links reached approximately 80% mean utilization under high workload.
4. P1 has fewer active logical switches than P2 and P3 in the configured topology.
5. The Phase 6 model estimates lower switch energy for P1 under all three scenarios.

However, these observations must be interpreted separately.

The performance and utilization findings are measurements from P3. The resource classifications are derived from topology definitions. The energy values are model estimates.

Therefore, the lower modeled energy for P1 does not demonstrate that P1 is the best-performing or most suitable operational route. A complete path comparison requires comparable performance experiments on P1, P2, and P3.

## 9. Limitations and Assumptions

The following limitations apply to this analysis:

1. **P1 and P2 performance is unmeasured.** Phase 5 performance experiments currently provide measurements for P3 only. No performance superiority claim can be made for P1 or P2.

2. **Energy is modeled, not physically measured.** Phase 6 uses configured active and idle power assumptions. No physical power-meter measurements were collected.

3. **QoS thresholds are not calibrated.** Minimum throughput, maximum latency, and maximum packet-loss policy values remain unset. Formal QoS compliance or violation is therefore not established.

4. **Utilization thresholds are project assumptions.** The 30% and 70% classification boundaries are configurable project assumptions, not universal networking standards.

5. **Resource classification is topology-based.** Active and idle status is determined by candidate-path membership. It does not represent measured CPU, memory, hardware utilization, or physical switch power state.

6. **ICMP loss is not TCP loss.** Ping-derived packet loss must not be interpreted as TCP packet loss.

7. **The experiment has three repetitions per workload.** Results describe the available experiments and do not establish broad statistical generalization.

8. **The energy model excludes link energy.** It also does not infer electrical power from network utilization.

9. **Phase 7 does not implement optimization.** Routing changes, OpenFlow rule installation, switch power management, and operational rerouting are outside this phase.

## 10. Optimization Opportunities for Phase 8

Based on the available evidence, the following areas can be considered in Phase 8:

- Investigate the increase in RTT under high workload.
- Examine the high utilization observed on L5 and L6 under the high workload.
- Evaluate candidate paths using comparable performance experiments before making routing decisions.
- Investigate whether a topology-aware path choice can reduce modeled switch energy while preserving measured network performance.
- Define and justify QoS policy thresholds before using them as hard optimization constraints.
- Validate any proposed optimization through controlled before-and-after measurements.

These are investigation targets, not claims that an optimization has already been achieved.

## 11. Testing and Software Verification

The Phase 7 automated test suite contains 29 tests.

**Result: 29 passed.**

The tests cover:

- iperf3, ping, and OVS data parsing.
- Loading the official Phase 5 monitored dataset.
- Performance statistics and analysis.
- Utilization classification and analysis.
- Active-idle resource classification.
- Energy model integration and expected calculations.
- Integration of the Phase 7 analysis modules.

The test execution log is available at:

`Phase_7/reports/phase7_test_results.txt`

Passing tests verifies the tested software behavior. It does not independently validate the physical accuracy of the network measurements or energy assumptions.

## 12. Conclusion

Phase 7 successfully implements a structured analysis of the available Phase 5 network measurements and Phase 6 energy estimates.

The measured P3 experiments show increasing RTT and link utilization as workload increases. The topology-based resource analysis identifies P1 as using fewer active logical switches. The energy model estimates lower switch energy for P1 than P2 and P3 under all configured scenarios.

The analysis also establishes important evidence limitations: P1 and P2 performance remains unmeasured, energy results are estimates, and QoS thresholds have not been calibrated.

Phase 7 therefore provides a documented analytical foundation for Phase 8, where potential optimization strategies can be evaluated and validated without treating modeled results as physical measurements.

---

## 13. Deliverable Inventory

| Deliverable | Location |
|---|---|
| Analysis configuration | `Phase_7/config/analysis_config.json` |
| Data loader | `Phase_7/analysis/data_loader.py` |
| Performance analyzer | `Phase_7/analysis/performance_analyzer.py` |
| Utilization analyzer | `Phase_7/analysis/utilization_analyzer.py` |
| Resource analyzer | `Phase_7/analysis/resource_analyzer.py` |
| Energy analyzer | `Phase_7/analysis/energy_analyzer.py` |
| Performance results | `Phase_7/results/performance_analysis.json` |
| Utilization results | `Phase_7/results/utilization_analysis.json` |
| Resource results | `Phase_7/results/resource_analysis.json` |
| Energy results | `Phase_7/results/energy_analysis.json` |
| Automated tests | `Phase_7/tests/test_phase7.py` |
| Test execution log | `Phase_7/reports/phase7_test_results.txt` |
| Analysis report | `Phase_7/reports/phase7_analysis_report.md` |
| Consolidated report | `Phase_7/reports/phase7_consolidated_report.md` |
| Visualization generator | `Phase_7/visualizations/generate_visualizations.py` |
| Throughput and latency chart | `Phase_7/visualizations/p3_throughput_and_latency.png` |
| Link utilization chart | `Phase_7/visualizations/p3_link_utilization.png` |
| Resource classification chart | `Phase_7/visualizations/path_resource_classification.png` |
| Modeled energy chart | `Phase_7/visualizations/modeled_energy_comparison.png` |
