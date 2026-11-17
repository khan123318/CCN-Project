# Phase 9 — Baseline Statistical Evaluation

## 1. Data source and scope

This analysis uses the nine existing observations in `phase9_experimental_measurements.csv`: three recorded trials for each of P1, P2, and P3. It does not represent additional experiments.

The original Phase 9 measurements and report were not modified.

## 2. Descriptive statistics

The confidence intervals are two-sided 95% Student's t intervals. Each path has n=3 observations and 2 degrees of freedom; the t critical value is 4.302653.

| Path | Metric | n | Mean | Sample SD | 95% CI |
|---|---|---:|---:|---:|---:|
| P1 | Throughput | 3 | 9.556667 | 0.015275 | [9.518721, 9.594612] |
| P1 | Average RTT | 3 | 0.091667 | 0.006110 | [0.076488, 0.106845] |
| P1 | Packet loss | 3 | 0.000000 | 0.000000 | [0.000000, 0.000000] |
| P2 | Throughput | 3 | 9.550000 | 0.010000 | [9.525159, 9.574841] |
| P2 | Average RTT | 3 | 0.082000 | 0.001000 | [0.079516, 0.084484] |
| P2 | Packet loss | 3 | 0.000000 | 0.000000 | [0.000000, 0.000000] |
| P3 | Throughput | 3 | 9.546667 | 0.011547 | [9.517982, 9.575351] |
| P3 | Average RTT | 3 | 0.092333 | 0.020008 | [0.042630, 0.142037] |
| P3 | Packet loss | 3 | 0.000000 | 0.000000 | [0.000000, 0.000000] |

## 3. Exploratory one-way ANOVA

The following exploratory tests compare the three path groups. The analysis treats the trial-level observations as independent.

| Metric | F(2,6) | p-value | Result at alpha=0.05 |
|---|---:|---:|---|
| Throughput | 0.5000 | 0.6297 | No statistically significant difference at alpha=0.05 |
| Average RTT | 0.6862 | 0.5391 | No statistically significant difference at alpha=0.05 |
| Packet loss | Not computed | Not computed | No within-group variation |

Packet loss was 0% in every trial. Because there is no within-group variation, an ANOVA test for packet loss is not informative and was not computed.

## 4. Interpretation

- P1 recorded the highest mean throughput, but the observed differences between paths are small.
- P2 recorded the lowest mean RTT in these observations.
- P3 showed greater observed RTT variability than P1 and P2.
- All paths recorded 0% packet loss in all three trials.
- The exploratory ANOVA did not detect statistically significant differences in throughput or average RTT at the 0.05 level.

Failure to detect a significant difference is not proof that the paths are equivalent.

## 5. Statistical limitations

1. Only three trials were recorded per path, giving low statistical power.
2. The available CSV does not establish whether trial order was randomized.
3. Independence of trials cannot be verified from the CSV alone.
4. With n=3 per group, normality and equal-variance assumptions cannot be meaningfully assessed.
5. The ANOVA results are exploratory and should not be treated as conclusive evidence of equivalence or superiority.
6. These statistics describe measured network performance; they do not validate physical energy consumption or physical energy savings.

## 6. Recommended further experiment

Conduct additional independent trials for each path under the same traffic settings, duration, topology, and measurement procedure. Randomize or counterbalance path order, record trial order and environmental conditions, and analyze the new observations separately before combining them with the existing baseline.

## 7. Reproducibility

Analysis script: `Phase_9/scripts/analyze_baseline_statistics.py`

Source: `Phase_9/results/phase9_experimental_measurements.csv`

Generated files:
- `baseline_trial_observations.csv`
- `baseline_statistical_summary.csv`
- `baseline_anova_results.csv`
- `Phase_9_Statistical_Evaluation.md`
