#!/usr/bin/env python3

import csv
import math
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]

SOURCE = ROOT / "Phase_9/results/phase9_experimental_measurements.csv"
OUT = ROOT / "Phase_9/results/statistical_evaluation"

T_CRITICAL_DF2 = 4.3026527299

if not SOURCE.is_file():
    raise FileNotFoundError(f"Source measurements not found: {SOURCE}")

if OUT.exists() and any(OUT.iterdir()):
    raise FileExistsError(
        f"Output directory is not empty; refusing to overwrite: {OUT}"
    )

OUT.mkdir(parents=True, exist_ok=True)

required = {
    "Path", "Trial", "Packet_Loss_Percent",
    "RTT_Avg_ms", "TCP_Throughput_Mbps"
}

with SOURCE.open(newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)

    if not required.issubset(reader.fieldnames or []):
        raise ValueError(
            f"Missing required columns: {required - set(reader.fieldnames or [])}"
        )

    rows = list(reader)

groups = defaultdict(list)

for row in rows:
    path = row["Path"].strip()
    groups[path].append({
        "Path": path,
        "Trial": int(row["Trial"]),
        "Throughput_Mbps": float(row["TCP_Throughput_Mbps"]),
        "Average_RTT_ms": float(row["RTT_Avg_ms"]),
        "Packet_Loss_Percent": float(row["Packet_Loss_Percent"]),
    })

paths = ["P1", "P2", "P3"]

if set(groups) != set(paths):
    raise ValueError(f"Expected P1, P2, P3; found {sorted(groups)}")

for path in paths:
    groups[path].sort(key=lambda x: x["Trial"])
    if len(groups[path]) != 3:
        raise ValueError(
            f"{path} has {len(groups[path])} trials; expected exactly 3."
        )

# Preserve a clean copy of the individual observations used.
trial_rows = [row for path in paths for row in groups[path]]

with (OUT / "baseline_trial_observations.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(trial_rows[0].keys()))
    writer.writeheader()
    writer.writerows(trial_rows)


def summarize(values):
    n = len(values)
    mean = sum(values) / n
    variance = sum((x - mean) ** 2 for x in values) / (n - 1)
    sd = math.sqrt(variance)
    margin = T_CRITICAL_DF2 * sd / math.sqrt(n)

    return {
        "n": n,
        "mean": mean,
        "sd": sd,
        "ci_low": mean - margin,
        "ci_high": mean + margin,
    }


metrics = {
    "Throughput_Mbps": "Throughput",
    "Average_RTT_ms": "Average RTT",
    "Packet_Loss_Percent": "Packet loss",
}

summary_rows = []

for path in paths:
    for column, label in metrics.items():
        values = [r[column] for r in groups[path]]
        stats = summarize(values)

        summary_rows.append({
            "Path": path,
            "Metric": label,
            "Trials": stats["n"],
            "Mean": stats["mean"],
            "Sample_SD": stats["sd"],
            "CI95_Lower": stats["ci_low"],
            "CI95_Upper": stats["ci_high"],
        })

with (OUT / "baseline_statistical_summary.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
    writer.writeheader()
    writer.writerows(summary_rows)


def one_way_anova(samples):
    """One-way ANOVA; returns F and p for 3 groups of 3 observations."""
    all_values = [x for group in samples for x in group]
    grand_mean = sum(all_values) / len(all_values)

    ss_between = sum(
        len(group) * (sum(group) / len(group) - grand_mean) ** 2
        for group in samples
    )

    ss_within = sum(
        sum((x - sum(group) / len(group)) ** 2 for x in group)
        for group in samples
    )

    df_between = len(samples) - 1
    df_within = len(all_values) - len(samples)

    if ss_within == 0:
        return None, None

    ms_between = ss_between / df_between
    ms_within = ss_within / df_within
    f_stat = ms_between / ms_within

    # Exact upper-tail probability for F distribution with df1=2, df2=6.
    if df_between != 2 or df_within != 6:
        raise ValueError("This implementation expects 3 groups with 3 trials each.")

    p_value = (df_within / (df_within + df_between * f_stat)) ** (
        df_within / 2
    )

    return f_stat, p_value


anova_rows = []

for column, label in [
    ("Throughput_Mbps", "Throughput"),
    ("Average_RTT_ms", "Average RTT"),
    ("Packet_Loss_Percent", "Packet loss"),
]:
    samples = [
        [row[column] for row in groups[path]]
        for path in paths
    ]

    f_stat, p_value = one_way_anova(samples)

    anova_rows.append({
        "Metric": label,
        "Test": "One-way ANOVA",
        "F_statistic": "" if f_stat is None else f_stat,
        "p_value": "" if p_value is None else p_value,
        "Degrees_of_freedom": "2,6",
        "Interpretation": (
            "Not computed: no within-group variation"
            if f_stat is None
            else (
                "No statistically significant difference at alpha=0.05"
                if p_value >= 0.05
                else "Statistically significant at alpha=0.05"
            )
        ),
    })

with (OUT / "baseline_anova_results.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(anova_rows[0].keys()))
    writer.writeheader()
    writer.writerows(anova_rows)


def fmt(value):
    return f"{value:.6f}"


report = [
    "# Phase 9 — Baseline Statistical Evaluation",
    "",
    "## 1. Data source and scope",
    "",
    "This analysis uses the nine existing observations in "
    "`phase9_experimental_measurements.csv`: three recorded trials for "
    "each of P1, P2, and P3. It does not represent additional experiments.",
    "",
    "The original Phase 9 measurements and report were not modified.",
    "",
    "## 2. Descriptive statistics",
    "",
    "The confidence intervals are two-sided 95% Student's t intervals. "
    "Each path has n=3 observations and 2 degrees of freedom; "
    "the t critical value is 4.302653.",
    "",
    "| Path | Metric | n | Mean | Sample SD | 95% CI |",
    "|---|---|---:|---:|---:|---:|",
]

for row in summary_rows:
    report.append(
        f"| {row['Path']} | {row['Metric']} | {row['Trials']} | "
        f"{fmt(row['Mean'])} | {fmt(row['Sample_SD'])} | "
        f"[{fmt(row['CI95_Lower'])}, {fmt(row['CI95_Upper'])}] |"
    )

report += [
    "",
    "## 3. Exploratory one-way ANOVA",
    "",
    "The following exploratory tests compare the three path groups. "
    "The analysis treats the trial-level observations as independent.",
    "",
    "| Metric | F(2,6) | p-value | Result at alpha=0.05 |",
    "|---|---:|---:|---|",
]

for row in anova_rows:
    if row["F_statistic"] == "":
        report.append(
            f"| {row['Metric']} | Not computed | Not computed | "
            f"No within-group variation |"
        )
    else:
        report.append(
            f"| {row['Metric']} | {float(row['F_statistic']):.4f} | "
            f"{float(row['p_value']):.4f} | {row['Interpretation']} |"
        )

report += [
    "",
    "Packet loss was 0% in every trial. Because there is no within-group "
    "variation, an ANOVA test for packet loss is not informative and was "
    "not computed.",
    "",
    "## 4. Interpretation",
    "",
    "- P1 recorded the highest mean throughput, but the observed differences "
    "between paths are small.",
    "- P2 recorded the lowest mean RTT in these observations.",
    "- P3 showed greater observed RTT variability than P1 and P2.",
    "- All paths recorded 0% packet loss in all three trials.",
    "- The exploratory ANOVA did not detect statistically significant "
    "differences in throughput or average RTT at the 0.05 level.",
    "",
    "Failure to detect a significant difference is not proof that the paths "
    "are equivalent.",
    "",
    "## 5. Statistical limitations",
    "",
    "1. Only three trials were recorded per path, giving low statistical power.",
    "2. The available CSV does not establish whether trial order was randomized.",
    "3. Independence of trials cannot be verified from the CSV alone.",
    "4. With n=3 per group, normality and equal-variance assumptions cannot "
    "be meaningfully assessed.",
    "5. The ANOVA results are exploratory and should not be treated as "
    "conclusive evidence of equivalence or superiority.",
    "6. These statistics describe measured network performance; they do not "
    "validate physical energy consumption or physical energy savings.",
    "",
    "## 6. Recommended further experiment",
    "",
    "Conduct additional independent trials for each path under the same "
    "traffic settings, duration, topology, and measurement procedure. "
    "Randomize or counterbalance path order, record trial order and "
    "environmental conditions, and analyze the new observations separately "
    "before combining them with the existing baseline.",
    "",
    "## 7. Reproducibility",
    "",
    "Analysis script: `Phase_9/scripts/analyze_baseline_statistics.py`",
    "",
    "Source: `Phase_9/results/phase9_experimental_measurements.csv`",
    "",
    "Generated files:",
    "- `baseline_trial_observations.csv`",
    "- `baseline_statistical_summary.csv`",
    "- `baseline_anova_results.csv`",
    "- `Phase_9_Statistical_Evaluation.md`",
    "",
]

(OUT / "Phase_9_Statistical_Evaluation.md").write_text(
    "\n".join(report), encoding="utf-8"
)

print("Statistical evaluation completed successfully.")
print("Output directory:", OUT)
for file in sorted(OUT.iterdir()):
    print(f"{file.name} — {file.stat().st_size} bytes")
