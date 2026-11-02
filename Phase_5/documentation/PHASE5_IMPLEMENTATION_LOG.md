# Phase 5 — Traffic Generation and Monitoring
## Implementation Log

### 1. Objective
Generate controlled low, medium and high traffic workloads and
collect throughput, latency, packet loss and network utilization
to establish a baseline dataset.

### 2. Environment
- Operating System: Ubuntu 26.04.1 LTS
- Mininet: 2.3.0
- Open vSwitch: 3.7.1
- Ryu: 4.34
- Python analysis environment: Python 3.12.16
- iperf3: 3.20
- Pandas: 3.1.0
- Matplotlib: 3.11.2
- NumPy: 2.5.4

### 3. Existing Network Configuration
- Hosts: h1 (10.0.1.10), h2 (10.0.1.20)
- Switches: s1, s2, s3, s4
- Routing paths: P1, P2, P3
- Selected routing path: P3
- Inter-switch link bandwidth: 10 Mbps
- Traffic direction: h1 to h2

### 4. Proposed Experiment Configuration
| Parameter | Configuration |
|---|---|
| Protocol | TCP |
| Low traffic | 2 Mbps |
| Medium traffic | 5 Mbps |
| High traffic | 8 Mbps |
| Duration | 60 seconds |
| Repetitions | 3 per traffic level |
| Total planned runs | 9 |

These are proposed target settings. Actual measured values
will be recorded separately.

### 5. Work Completed

#### 5.1 Repository Preparation
- Created Phase_5 directory structure.
- Created traffic_generation directory.
- Created monitoring directory.
- Created data/raw and data/processed directories.
- Created results, tests and documentation directories.
- Verified Git working tree was clean.

#### 5.2 Environment Verification
- Verified Python analysis environment.
- Verified Pandas, Matplotlib and NumPy imports.
- Verified iperf3 installation and options.
- Verified ping availability.

#### 5.3 Network and Controller Verification
- Confirmed Ryu controller configuration uses P3.
- Started Ryu controller successfully.
- Started Mininet topology successfully.
- Verified pingall: 0% packet loss.
- Verified h1 to h2 connectivity: 5/5 packets received.
- Initial ping average RTT: 0.472 ms.

#### 5.4 Traffic Server
- Started iperf3 server on h2.
- Verified server process was running.

### 6. Experiment Results
No iperf3 throughput experiment has been completed yet.
Actual results will be added after each run.

### 7. Issues and Observations
- The tree utility was unavailable; directory structure was
  verified using find instead.
- Python cache files were restored to maintain a clean Git state.

### 8. Pending Work
- Complete first low-traffic TCP test.
- Complete remaining low-traffic repetitions.
- Run medium and high traffic experiments.
- Collect latency and packet-loss measurements.
- Collect OVS interface utilization counters.
- Store raw data and generate processed datasets.
- Create result tables and graphs.
- Validate and document all experimental findings.


## 9. Progress Update — 31 October 2026

### 9.1 Low-Traffic TCP Experiments

All three planned low-traffic TCP experiments were successfully completed using iperf3.

The experimental configuration was:

| Parameter | Configuration |
|---|---|
| Source Host | h1 |
| Destination Host | h2 |
| Destination IP | 10.0.1.20 |
| Protocol | TCP |
| Target Bitrate | 2 Mbps |
| Duration | 60 seconds |
| Reporting Interval | 1 second |
| Repetitions | 3 |
| Forwarding Path | P3 |

The following command was used for traffic generation:

```bash
h1 iperf3 -c 10.0.1.20 -b 2M -t 60 -i 1 -J
```

### 9.2 Experimental Measurements

The following results were extracted from the generated iperf3 JSON files:

| Metric | Run 1 | Run 2 | Run 3 |
|---|---:|---:|---:|
| Target Bitrate (Mbps) | 2 | 2 | 2 |
| Sender Throughput (Mbps) | 2.0096 | 2.0094 | 2.0094 |
| Receiver Throughput (Mbps) | 2.0096 | 1.9895 | 2.0094 |
| TCP Retransmissions | 0 | 0 | 0 |
| iperf3 Error | None | None | None |

### 9.3 Statistical Analysis

The three repetitions were used to calculate the initial low-traffic throughput statistics.

| Statistical Metric | Result |
|---|---:|
| Mean Sender Throughput | 2.0095 Mbps |
| Mean Receiver Throughput | 2.0028 Mbps |
| Receiver Throughput Standard Deviation (Sample) | 0.0115 Mbps |
| Total TCP Retransmissions | 0 |

The receiver throughput remained close to the configured target bitrate across all three experiments.

Run 2 showed slightly lower receiver throughput compared with Runs 1 and 3. The sample standard deviation represents the observed variation across the three repetitions.

### 9.4 Raw Experimental Data

Three JSON output files were generated and successfully verified:

```text
Phase_5/data/raw/
├── low_run1.json
├── low_run2.json
└── low_run3.json
```

Each file contains detailed iperf3 measurements, including interval-level throughput information and final sender and receiver statistics.

### 9.5 Implementation Status

**Completed:**
- Phase 5 directory structure creation.
- Python data-analysis environment preparation.
- Verification of Mininet and Ryu environment.
- Network connectivity verification between h1 and h2.
- iperf3 server setup on h2.
- Low-traffic TCP Run 1.
- Low-traffic TCP Run 2.
- Low-traffic TCP Run 3.
- JSON output generation and validation.
- Extraction of sender throughput, receiver throughput, and TCP retransmissions.
- Calculation of low-traffic mean throughput and sample standard deviation.

**Pending:**
- Medium-traffic TCP experiments (5 Mbps, three repetitions).
- High-traffic TCP experiments (8 Mbps, three repetitions).
- Concurrent latency monitoring using ping.
- Packet-loss measurements under traffic load.
- OVS interface counter collection.
- Link utilization calculation.
- Processing and organization of the experimental dataset.
- Generation of performance graphs.
- Final experimental analysis and documentation.

### 9.6 Next Implementation Stage

The next stage will conduct three medium-traffic TCP experiments using a target bitrate of 5 Mbps and a duration of 60 seconds per run.

The same topology, forwarding path, traffic direction, protocol, and measurement duration will be maintained to ensure consistency between experiments.
