
import csv
import json
import sys
from pathlib import Path

import pytest

# Make Phase 7 analysis modules importable.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ANALYSIS_DIR = PROJECT_ROOT / "Phase_7" / "analysis"

sys.path.insert(0, str(ANALYSIS_DIR))
sys.path.insert(0, str(PROJECT_ROOT))

import data_loader
import performance_analyzer
import utilization_analyzer
import resource_analyzer
import energy_analyzer


# ---------------------------------------------------------
# Shared controlled test dataset
# ---------------------------------------------------------

def create_test_dataset():

    runs = []

    workload_values = {
        "low": 2.0,
        "medium": 5.0,
        "high": 8.0
    }

    for workload, bandwidth in workload_values.items():

        for run_number in range(1, 4):

            runs.append({
                "workload": workload,
                "run_number": run_number,

                "iperf": {
                    "sender_throughput_mbps": bandwidth + 0.1,
                    "receiver_throughput_mbps": bandwidth,
                    "tcp_retransmissions": run_number
                },

                "ping": {
                    "icmp_packets_transmitted": 100,
                    "icmp_packets_received": 99,
                    "icmp_packet_loss_percent": 1.0,
                    "rtt_min_ms": 10.0,
                    "rtt_average_ms": 20.0 + run_number,
                    "rtt_max_ms": 30.0,
                    "rtt_mdev_ms": 2.0
                },

                "ovs": {
                    "s1_to_s3": {
                        "sample_count": 60,
                        "average_utilization_percent": 20.0 + run_number,
                        "minimum_utilization_percent": 18.0,
                        "maximum_utilization_percent": 25.0,
                        "average_tx_mbps": bandwidth,
                        "maximum_tx_mbps": bandwidth + 0.5
                    }
                }
            })

    return {
        "project": "Energy-Aware Network Digital Twin",

        "configuration": {
            "utilization_thresholds": {
                "low_percent": 30.0,
                "high_percent": 70.0
            }
        },

        "runs": runs
    }


# =========================================================
# 1. DATA LOADER TESTS
# =========================================================

def test_parse_iperf_json(tmp_path):

    file_path = tmp_path / "iperf.json"

    sample = {
        "end": {
            "sum_sent": {
                "bits_per_second": 2_100_000,
                "retransmits": 3
            },
            "sum_received": {
                "bits_per_second": 2_000_000
            }
        }
    }

    file_path.write_text(json.dumps(sample))

    result = data_loader.parse_iperf_json(file_path)

    assert result["sender_throughput_mbps"] == pytest.approx(2.1)
    assert result["receiver_throughput_mbps"] == pytest.approx(2.0)
    assert result["tcp_retransmissions"] == 3


def test_parse_iperf_missing_summary(tmp_path):

    file_path = tmp_path / "invalid_iperf.json"
    file_path.write_text(json.dumps({}))

    with pytest.raises(data_loader.DataLoadingError):
        data_loader.parse_iperf_json(file_path)


def test_parse_ping_file(tmp_path):

    file_path = tmp_path / "ping.txt"

    content = """
100 packets transmitted, 99 received, 1% packet loss, time 10000ms
rtt min/avg/max/mdev = 10.000/20.000/30.000/2.000 ms
"""

    file_path.write_text(content)

    result = data_loader.parse_ping_file(file_path)

    assert result["icmp_packets_transmitted"] == 100
    assert result["icmp_packets_received"] == 99
    assert result["icmp_packet_loss_percent"] == 1.0
    assert result["rtt_min_ms"] == 10.0
    assert result["rtt_average_ms"] == 20.0
    assert result["rtt_max_ms"] == 30.0
    assert result["rtt_mdev_ms"] == 2.0


def test_parse_ping_invalid_file(tmp_path):

    file_path = tmp_path / "invalid_ping.txt"
    file_path.write_text("Invalid ping output")

    with pytest.raises(data_loader.DataLoadingError):
        data_loader.parse_ping_file(file_path)


def test_parse_ovs_csv(tmp_path):

    file_path = tmp_path / "ovs.csv"

    with file_path.open("w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "link",
                "tx_mbps",
                "utilization_percent",
                "elapsed_seconds"
            ]
        )

        writer.writeheader()

        writer.writerow({
            "link": "s1_to_s3",
            "tx_mbps": 2.0,
            "utilization_percent": 20.0,
            "elapsed_seconds": 1
        })

        writer.writerow({
            "link": "s1_to_s3",
            "tx_mbps": 3.0,
            "utilization_percent": 30.0,
            "elapsed_seconds": 2
        })

    result = data_loader.parse_ovs_csv(file_path)

    assert result["s1_to_s3"]["sample_count"] == 2
    assert result["s1_to_s3"]["average_utilization_percent"] == 25.0
    assert result["s1_to_s3"]["minimum_utilization_percent"] == 20.0
    assert result["s1_to_s3"]["maximum_utilization_percent"] == 30.0
    assert result["s1_to_s3"]["average_tx_mbps"] == 2.5


def test_parse_ovs_missing_columns(tmp_path):

    file_path = tmp_path / "invalid_ovs.csv"
    file_path.write_text("link,tx_mbps\ns1_to_s3,2\n")

    with pytest.raises(data_loader.DataLoadingError):
        data_loader.parse_ovs_csv(file_path)


def test_load_actual_phase5_dataset():

    dataset = data_loader.load_phase7_inputs()

    assert dataset["dataset_summary"]["total_runs"] == 9
    assert dataset["dataset_summary"]["measured_path"] == "P3"

    for workload in ("low", "medium", "high"):

        selected_runs = [
            run for run in dataset["runs"]
            if run["workload"] == workload
        ]

        assert len(selected_runs) == 3


# =========================================================
# 2. PERFORMANCE ANALYZER TESTS
# =========================================================

def test_calculate_statistics():

    result = performance_analyzer.calculate_statistics(
        [10, 20, 30]
    )

    assert result["mean"] == 20.0
    assert result["minimum"] == 10
    assert result["maximum"] == 30
    assert result["standard_deviation"] == 10.0


def test_calculate_statistics_single_value():

    result = performance_analyzer.calculate_statistics([15])

    assert result["mean"] == 15
    assert result["standard_deviation"] == 0.0


def test_analyze_performance():

    dataset = create_test_dataset()

    result = performance_analyzer.analyze_performance(dataset)

    assert result["measurement_path"] == "P3"

    for workload in ("low", "medium", "high"):

        metrics = result["workloads"][workload]

        assert metrics["run_count"] == 3

        assert metrics["receiver_throughput_mbps"]["mean"] == {
            "low": 2.0,
            "medium": 5.0,
            "high": 8.0
        }[workload]

        assert metrics["average_rtt_ms"]["mean"] == 22.0
        assert metrics["icmp_packet_loss_percent"]["mean"] == 1.0

        assert metrics["tcp_retransmissions"]["mean"] == 2.0


def test_performance_measurement_limitations():

    result = performance_analyzer.analyze_performance(
        create_test_dataset()
    )

    assert result["measurement_path"] == "P3"

    limitations = " ".join(result["limitations"])

    assert "P1" in limitations
    assert "P2" in limitations


# =========================================================
# 3. UTILIZATION ANALYZER TESTS
# =========================================================

@pytest.mark.parametrize(
    "value, expected",
    [
        (10.0, "low"),
        (29.9, "low"),
        (30.0, "medium"),
        (50.0, "medium"),
        (70.0, "medium"),
        (70.1, "high"),
        (90.0, "high")
    ]
)
def test_utilization_classification(value, expected):

    result = utilization_analyzer.classify_utilization(
        value,
        30.0,
        70.0
    )

    assert result == expected


def test_analyze_utilization():

    dataset = create_test_dataset()

    result = utilization_analyzer.analyze_utilization(dataset)

    assert result["measurement_path"] == "P3"

    for workload in ("low", "medium", "high"):

        metrics = result["workloads"][workload]["s1_to_s3"]

        assert metrics["run_count"] == 3
        assert metrics["mean_utilization_percent"] == 22.0
        assert metrics["minimum_utilization_percent"] == 21.0
        assert metrics["maximum_utilization_percent"] == 23.0
        assert metrics["sample_count"] == 180
        assert metrics["classification"] == "low"


# =========================================================
# 4. RESOURCE ANALYZER TESTS
# =========================================================

def test_resource_classification_p1():

    result = resource_analyzer.classify_resources("P1")

    assert result["active_switches"] == ["S1", "S4"]
    assert result["idle_switches"] == ["S2", "S3"]
    assert result["active_switch_count"] == 2
    assert result["idle_switch_count"] == 2
    assert result["active_resource_percentage"] == 50.0


def test_resource_classification_p2():

    result = resource_analyzer.classify_resources("P2")

    assert result["active_switches"] == ["S1", "S2", "S4"]
    assert result["idle_switches"] == ["S3"]
    assert result["active_resource_percentage"] == 75.0


def test_resource_classification_p3():

    result = resource_analyzer.classify_resources("P3")

    assert result["active_switches"] == ["S1", "S3", "S4"]
    assert result["idle_switches"] == ["S2"]
    assert result["active_resource_percentage"] == 75.0


def test_invalid_resource_path():

    with pytest.raises(ValueError):
        resource_analyzer.classify_resources("P4")


def test_analyze_all_resources():

    result = resource_analyzer.analyze_resources()

    assert set(result["path_analysis"].keys()) == {
        "P1", "P2", "P3"
    }

    assert result["resource_scope"] == "logical_switches"


# =========================================================
# 5. ENERGY ANALYZER TESTS
# =========================================================

def test_energy_analyzer_all_combinations():

    result = energy_analyzer.analyze_energy()

    assert result["candidate_paths"] == ["P1", "P2", "P3"]

    assert result["scenarios"] == [
        "low",
        "nominal",
        "high"
    ]

    assert result["duration_seconds"] == 60

    assert len(result["path_results"]) == 3

    for path in ("P1", "P2", "P3"):

        assert set(
            result["path_results"][path]["scenarios"].keys()
        ) == {"low", "nominal", "high"}


def test_energy_expected_totals():

    result = energy_analyzer.analyze_energy()

    expected = {
        "P1": {
            "low": 1080.0,
            "nominal": 1440.0,
            "high": 1800.0
        },
        "P2": {
            "low": 1140.0,
            "nominal": 1560.0,
            "high": 1980.0
        },
        "P3": {
            "low": 1140.0,
            "nominal": 1560.0,
            "high": 1980.0
        }
    }

    for path, scenarios in expected.items():

        for scenario, expected_energy in scenarios.items():

            actual = result["path_results"][path]["scenarios"][
                scenario
            ]["total_energy_joules"]

            assert actual == pytest.approx(expected_energy)


def test_energy_lowest_path():

    result = energy_analyzer.analyze_energy()

    for scenario in ("low", "nominal", "high"):

        comparison = result["scenario_comparisons"][scenario]

        assert comparison["lowest_energy_path"] == "P1"


def test_energy_results_are_estimates():

    result = energy_analyzer.analyze_energy()

    assert result["measurement_type"] == "simulation_estimate"

    for path in ("P1", "P2", "P3"):

        for scenario in ("low", "nominal", "high"):

            energy = result["path_results"][path]["scenarios"][
                scenario
            ]

            assert energy["physical_power_measurement"] is False


# =========================================================
# TEST SUMMARY
# =========================================================

def test_project_dataset_and_analyzers_integration():

    dataset = data_loader.load_phase7_inputs()

    performance = performance_analyzer.analyze_performance(dataset)
    utilization = utilization_analyzer.analyze_utilization(dataset)
    resources = resource_analyzer.analyze_resources()
    energy = energy_analyzer.analyze_energy()

    assert len(dataset["runs"]) == 9

    assert set(performance["workloads"].keys()) == {
        "low", "medium", "high"
    }

    assert set(utilization["workloads"].keys()) == {
        "low", "medium", "high"
    }

    assert set(resources["path_analysis"].keys()) == {
        "P1", "P2", "P3"
    }

    assert set(energy["path_results"].keys()) == {
        "P1", "P2", "P3"
    }
