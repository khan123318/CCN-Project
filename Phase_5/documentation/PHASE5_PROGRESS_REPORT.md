# Phase 5 Progress Report
## Traffic Generation and Network Performance Monitoring

**Project:** Energy-Aware Network Digital Twin
**Phase:** 5 – Traffic Generation and Monitoring
**Date:** 31 October 2026
**Status:** In Progress

---

## 1. Introduction

Phase 5 focuses on generating controlled network traffic and collecting performance measurements from the Software-Defined Networking (SDN) environment developed in the previous phases.

The purpose is to establish a baseline performance dataset under different traffic intensities. This dataset will support subsequent analysis of network performance and energy-aware optimization.

The current implementation uses Mininet, Open vSwitch (OVS), the Ryu SDN controller, and iperf3.

## 2. Experimental Environment

The following environment has been prepared and verified:

| Component | Configuration |
|---|---|
| Operating System | Ubuntu 26.04.1 LTS |
| Network Emulator | Mininet 2.3.0 |
| SDN Controller | Ryu 4.34 |
| Open vSwitch | 3.7.1 |
| Traffic Generation | iperf3 3.20 |
| Programming Language | Python |
| Data Analysis | pandas, NumPy, matplotlib |
| Python Version for Analysis | 3.12.16 |
| Ryu Python Environment | Python 3.8.20 |

Separate Python virtual environments are maintained for Ryu and Phase 5 data analysis to avoid dependency conflicts.

## 3. Existing Network Topology

The topology implemented in Phase 3 is being reused without modification.

It consists of:

- Two end hosts: h1 and h2.
- Four OpenFlow switches: s1, s2, s3, and s4.
- Multiple interconnected paths between the switches.
- OpenFlow 1.3 communication with the Ryu controller.
- 10 Mbps configured bandwidth on the inter-switch links.

The host configurations are:

| Host | IP Address |
|---|---|
| h1 | 10.0.1.10/24 |
| h2 | 10.0.1.20/24 |

The selected forwarding path remains P3:

**h1 → s1 → s3 → s4 → h2**

The existing controller configuration was retained to maintain consistency with the previous phase.

## 4. Phase 5 Directory Structure

The following directory structure has been created:

```text
Phase_5/
├── traffic_generation/
├── monitoring/
├── data/
│   ├── raw/
│   └── processed/
├── results/
├── tests/
└── documentation/
    └── PHASE5_IMPLEMENTATION_LOG.md
```

The raw data directory is being used to store the original experimental outputs. Processed datasets and graphs will be maintained separately.

## 5. Experimental Design

A controlled TCP traffic-generation experiment has been selected.

The planned traffic levels are:

| Traffic Level | Target Bitrate | Duration | Repetitions |
|---|---:|---:|---:|
| Low | 2 Mbps | 60 seconds | 3 |
| Medium | 5 Mbps | 60 seconds | 3 |
| High | 8 Mbps | 60 seconds | 3 |

**Total planned experiments: 9 runs.**

All experiments use the same source and destination hosts, forwarding path, protocol, and duration.

The target bitrate represents the configured traffic-generation rate. Actual throughput is measured from the iperf3 results and may differ from the target.

## 6. Implemented and Verified Activities

### 6.1 Environment Preparation

The Phase 5 Python virtual environment was created and tested.

The following libraries were successfully imported:

- pandas
- NumPy
- matplotlib

The Ryu environment was also verified separately.

### 6.2 Network Connectivity Verification

The existing Mininet topology and Ryu controller were started.

The iperf3 server was launched on h2 using:

```bash
h2 iperf3 -s -D
```

The server process was verified as running.

Basic connectivity was tested using:

```bash
h1 ping -c 3 h2
```

The observed result was:

- Packets transmitted: 3
- Packets received: 3
- Packet loss: 0%
- Average RTT: 1.181 ms

This confirmed that h1 could communicate successfully with h2 before traffic generation.

### 6.3 First Low-Traffic Experiment

The first low-traffic TCP experiment was executed using:

```bash
h1 iperf3 -c 10.0.1.20 -b 2M -t 60 -i 1 -J > /home/rameenkhan/CCN-Project/Phase_5/data/raw/low_run1.json
```

The command configured:

- Destination: 10.0.1.20
- Target bitrate: 2 Mbps
- Duration: 60 seconds
- Reporting interval: 1 second
- Output format: JSON

The output file was successfully generated and its existence verified.

### 6.4 First Experiment Results

The JSON output was inspected using Python.

The following measurements were obtained:

| Metric | Observed Result |
|---|---:|
| Target bitrate | 2 Mbps |
| Sender throughput | 2.0096 Mbps |
| Receiver throughput | 2.0096 Mbps |
| TCP retransmissions | 0 |
| iperf3 error | None |

The measured receiver throughput was approximately 2.01 Mbps, which was close to the configured target bitrate.

### 7.1 Low-Traffic Experimental Results

All three planned low-traffic TCP experiments have been completed.

The experiments used a target bitrate of 2 Mbps, a duration of 60 seconds, and a one-second reporting interval.

| Metric | Run 1 | Run 2 | Run 3 |
|---|---:|---:|---:|
| Sender throughput (Mbps) | 2.0096 | 2.0094 | 2.0094 |
| Receiver throughput (Mbps) | 2.0096 | 1.9895 | 2.0094 |
| TCP retransmissions | 0 | 0 | 0 |
| iperf3 error | None | None | None |

**Statistical Summary**

- Mean sender throughput: approximately 2.0095 Mbps.
- Mean receiver throughput: approximately 2.0028 Mbps.
- Receiver throughput sample standard deviation: approximately 0.0115 Mbps.
- Total TCP retransmissions: 0.

All three experiments completed without iperf3 errors. Run 2 showed slightly lower receiver throughput than Runs 1 and 3.

The three repetitions establish the initial low-traffic TCP throughput baseline.

### 7.2 Generated Raw Data

```text
Phase_5/data/raw/
├── low_run1.json
├── low_run2.json
└── low_run3.json
```

### 7.3 Updated Progress

- Low-traffic Run 1: Completed and validated.
- Low-traffic Run 2: Completed and validated.
- Low-traffic Run 3: Completed and validated.
- Medium-traffic experiments: Pending.
- High-traffic experiments: Pending.
- Latency, packet-loss, and OVS utilization monitoring: Pending.


### Generated Raw Data

```text
Phase_5/data/raw/
└── low_run1.json
```

The JSON file contains the detailed iperf3 output for the first experiment.

## 8. Remaining Implementation Tasks

The following tasks are still pending:

1. Complete the second and third low-traffic experiments.
2. Complete all three medium-traffic experiments.
3. Complete all three high-traffic experiments.
4. Collect latency measurements during traffic generation.
5. Record packet-loss measurements using ping.
6. Collect OVS interface statistics for the selected forwarding path.
7. Process and organize the raw experimental data.
8. Calculate relevant performance metrics.
9. Generate throughput, latency, packet-loss, and utilization graphs.
10. Validate the measurements and document experimental observations.

## 9. Experimental Considerations

- The same topology and forwarding path must be maintained across experiments.
- All traffic-generation runs must use the same duration and measurement procedure.
- Actual throughput must be taken from the experimental output rather than assumed from the configured bitrate.
- ICMP packet loss measured through ping must be distinguished from TCP retransmissions reported by iperf3.
- OVS interface counters are cumulative and must be sampled appropriately to calculate link utilization.
- Experimental results must be recorded without inventing or estimating missing measurements.

## 10. Current Status

Phase 5 environment preparation, directory creation, network connectivity verification, iperf3 server setup, and two low-traffic TCP experiments have been completed.

The two experiments achieved receiver throughput values of 2.0096 Mbps and 1.9895 Mbps, respectively. Both reported zero TCP retransmissions and no iperf3 errors.

The third low-traffic repetition, medium- and high-traffic experiments, latency and packet-loss monitoring, OVS utilization collection, and data visualization remain pending.

**Phase 5 is partially implemented and remains ongoing.**



### Low Monitored Experiment — Run 1

- Target bandwidth: 2 Mbps
- Duration: 60 seconds
- Sender throughput: 2.0097 Mbps
- Receiver throughput: 2.0096 Mbps
- TCP retransmissions: 0
- Ping packets: 275 transmitted, 275 received
- ICMP packet loss: 0%
- Minimum RTT: 0.044 ms
- Average RTT: 17.254 ms
- Maximum RTT: 231.607 ms
- RTT mdev: 38.079 ms

Link utilization:
- s1_to_s3: 20.28% average, 31.08% maximum
- s3_to_s4: 20.29% average, 31.09% maximum
- Samples per link: 51

Output files:
- low_monitored_run1.json
- low_monitored_run1_ping.txt
- low_monitored_run1_ovs.csv

Status: Successfully completed and validated.




### Low Monitored Experiment — Run 2

- Target bandwidth: 2 Mbps
- Duration: 60 seconds
- Sender throughput: 2.0097 Mbps
- Receiver throughput: 2.0097 Mbps
- TCP retransmissions: 1
- Ping packets: 271 transmitted, 271 received
- ICMP packet loss: 0%
- Minimum RTT: 0.045 ms
- Average RTT: 20.338 ms
- Maximum RTT: 398.455 ms
- RTT mdev: 47.344 ms

Link utilization:
- s1_to_s3: 20.43% average, 35.12% maximum
- s3_to_s4: 20.29% average, 29.14% maximum
- Samples per link: 52

Output files:
- low_monitored_run2.json
- low_monitored_run2_ping.txt
- low_monitored_run2_ovs.csv

Status: Successfully completed and validated.



### Low Monitored Experiment — Run 3

- Target bandwidth: 2 Mbps
- Duration: 60 seconds
- Sender throughput: 2.0094 Mbps
- Receiver throughput: 2.0094 Mbps
- TCP retransmissions: 0
- Ping packets: 275 transmitted, 275 received
- ICMP packet loss: 0%
- Minimum RTT: 0.032 ms
- Average RTT: 20.248 ms
- Maximum RTT: 396.565 ms
- RTT mdev: 49.455 ms

Link utilization:
- s1_to_s3: 20.23% average, 27.74% maximum
- s3_to_s4: 20.22% average, 29.68% maximum
- Samples per link: 52

Output files:
- low_monitored_run3.json
- low_monitored_run3_ping.txt
- low_monitored_run3_ovs.csv

Status: Successfully completed and validated.

### Low Workload — Preliminary Aggregate Results

Number of repetitions: 3
Target bandwidth: 2 Mbps
Duration per repetition: 60 seconds

- Mean sender throughput: 2.0096 Mbps
- Mean receiver throughput: 2.0096 Mbps
- Mean average RTT: 19.280 ms
- Mean maximum RTT: 342.209 ms
- Mean s1_to_s3 utilization: 20.31%
- Mean s3_to_s4 utilization: 20.27%
- Total TCP retransmissions: 1
- ICMP packet loss: 0% in all repetitions

All three monitored low-workload repetitions were completed
and their output files were validated.




### Medium Monitored Experiment — Run 1

- Target bandwidth: 5 Mbps
- Duration: 60 seconds
- Sender throughput: 5.0153 Mbps
- Receiver throughput: 4.9835 Mbps
- TCP retransmissions: 0
- Ping packets: 277 transmitted, 276 received
- ICMP packet loss: 0.361011%
- Minimum RTT: 0.038 ms
- Average RTT: 46.907 ms
- Maximum RTT: 317.056 ms
- RTT mdev: 56.211 ms

Link utilization:
- s1_to_s3: 50.05% average, 55.91% maximum
- s3_to_s4: 50.23% average, 55.91% maximum
- Samples per link: 52

Output files:
- medium_monitored_run1.json
- medium_monitored_run1_ping.txt
- medium_monitored_run1_ovs.csv

Status: Successfully completed and validated.



### Medium Monitored Experiment — Run 2

- Target bandwidth: 5 Mbps
- Duration: 60 seconds
- Sender throughput: 5.0156 Mbps
- Receiver throughput: 5.0084 Mbps
- TCP retransmissions: 0
- Ping packets: 278 transmitted, 278 received
- ICMP packet loss: 0%
- Minimum RTT: 0.042 ms
- Average RTT: 32.920 ms
- Maximum RTT: 185.298 ms
- RTT mdev: 42.812 ms

Link utilization:
- s1_to_s3: 49.90% average, 60.04% maximum
- s3_to_s4: 50.53% average, 64.36% maximum
- Samples per link: 52

Output files:
- medium_monitored_run2.json
- medium_monitored_run2_ping.txt
- medium_monitored_run2_ovs.csv

Status: Successfully completed and validated.



### Medium Monitored Experiment — Run 3

- Target bandwidth: 5 Mbps
- Duration: 60 seconds
- Sender throughput: 5.0150 Mbps
- Receiver throughput: 5.0069 Mbps
- TCP retransmissions: 0
- Ping packets: 276 transmitted, 276 received
- ICMP packet loss: 0%
- Minimum RTT: 0.032 ms
- Average RTT: 29.220 ms
- Maximum RTT: 268.612 ms
- RTT mdev: 47.019 ms

Link utilization:
- s1_to_s3: 50.28% average, 57.83% maximum
- s3_to_s4: 50.28% average, 63.04% maximum
- Samples per link: 53

Output files:
- medium_monitored_run3.json
- medium_monitored_run3_ping.txt
- medium_monitored_run3_ovs.csv

Status: Successfully completed and validated.



### Medium Workload — Preliminary Aggregate Results

Number of repetitions: 3
Target bandwidth: 5 Mbps
Duration per repetition: 60 seconds

- Mean sender throughput: 5.0153 Mbps
- Mean receiver throughput: 4.9996 Mbps
- Mean average RTT: 36.349 ms
- Mean maximum RTT: 256.989 ms
- Mean s1_to_s3 utilization: 50.08%
- Mean s3_to_s4 utilization: 50.35%
- Total TCP retransmissions: 0
- Total ICMP packets: 831 transmitted, 830 received
- Overall ICMP packet loss: approximately 0.120%

All three monitored medium-workload repetitions were
completed and their output files were validated.




### High Monitored Experiment — Run 1

- Target bandwidth: 8 Mbps
- Duration: 60 seconds
- Sender throughput: 8.0035 Mbps
- Receiver throughput: 8.0019 Mbps
- TCP retransmissions: 1
- Ping packets: 282 transmitted, 282 received
- ICMP packet loss: 0%
- Minimum RTT: 0.089 ms
- Average RTT: 136.343 ms
- Maximum RTT: 434.463 ms
- RTT mdev: 61.927 ms

Link utilization:
- s1_to_s3: 80.16% average, 92.38% maximum
- s3_to_s4: 80.06% average, 94.43% maximum
- Samples per link: 53

Output files:
- high_monitored_run1.json
- high_monitored_run1_ping.txt
- high_monitored_run1_ovs.csv

Status: Successfully completed and validated.




### High Monitored Experiment — Run 2

- Target bandwidth: 8 Mbps
- Duration: 60 seconds
- Sender throughput: 8.0037 Mbps
- Receiver throughput: 7.9691 Mbps
- TCP retransmissions: 0
- Ping packets: 278 transmitted, 277 received
- ICMP packet loss: 0.359712%
- Minimum RTT: 0.029 ms
- Average RTT: 114.845 ms
- Maximum RTT: 439.649 ms
- RTT mdev: 68.213 ms

Link utilization:
- s1_to_s3: 80.18% average, 89.66% maximum
- s3_to_s4: 80.33% average, 89.17% maximum
- Samples per link: 52

Output files:
- high_monitored_run2.json
- high_monitored_run2_ping.txt
- high_monitored_run2_ovs.csv

Status: Successfully completed and validated.




### High Monitored Experiment — Run 3

- Target bandwidth: 8 Mbps
- Duration: 60 seconds
- Sender throughput: 8.0031 Mbps
- Receiver throughput: 7.9657 Mbps
- TCP retransmissions: 0
- Ping packets: 283 transmitted, 282 received
- ICMP packet loss: 0.353357%
- Minimum RTT: 0.047 ms
- Average RTT: 101.963 ms
- Maximum RTT: 404.964 ms
- RTT mdev: 62.909 ms

Link utilization:
- s1_to_s3: 80.03% average, 93.82% maximum
- s3_to_s4: 80.12% average, 91.47% maximum
- Samples per link: 53

Output files:
- high_monitored_run3.json
- high_monitored_run3_ping.txt
- high_monitored_run3_ovs.csv

Status: Successfully completed and validated.


### High Workload — Preliminary Aggregate Results

Number of repetitions: 3
Target bandwidth: 8 Mbps
Duration per repetition: 60 seconds

- Mean sender throughput: 8.0034 Mbps
- Mean receiver throughput: 7.9789 Mbps
- Mean average RTT: 117.717 ms
- Mean maximum RTT: 426.359 ms
- Mean s1_to_s3 utilization: 80.12%
- Mean s3_to_s4 utilization: 80.17%
- Total TCP retransmissions: 1
- Total ICMP packets: 843 transmitted, 841 received
- Overall ICMP packet loss: approximately 0.237%

All three monitored high-workload repetitions were
completed and their output files were validated.
