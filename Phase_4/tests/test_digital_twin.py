
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(
    0,
    str(PROJECT_ROOT / "Phase_4" / "digital_twin")
)

from digital_twin import DigitalTwin


CONFIG = (
    PROJECT_ROOT
    / "Phase_4"
    / "config"
    / "twin_config.json"
)


def test_topology():
    twin = DigitalTwin(CONFIG)

    assert set(twin.get_hosts().keys()) == {
        "H1",
        "H2"
    }

    assert set(twin.get_switches().keys()) == {
        "S1",
        "S2",
        "S3",
        "S4"
    }

    assert len(twin.get_links()) == 7


def test_paths():
    twin = DigitalTwin(CONFIG)

    paths = twin.get_available_paths()

    assert set(paths.keys()) == {
        "P1",
        "P2",
        "P3"
    }


def test_selected_path():
    twin = DigitalTwin(CONFIG)

    assert twin.get_selected_path() == "P1"

    twin.set_selected_path("P2")

    assert twin.get_selected_path() == "P2"


def test_invalid_path():
    twin = DigitalTwin(CONFIG)

    try:
        twin.set_selected_path("P4")
        assert False, "Invalid path was accepted."
    except ValueError:
        pass


def test_traffic_state():
    twin = DigitalTwin(CONFIG)

    twin.update_traffic_state(
        level="low"
    )

    assert (
        twin.get_traffic_state()["level"]
        == "low"
    )


def test_utilization():
    twin = DigitalTwin(CONFIG)

    twin.update_link_utilization(
        "L3",
        50
    )

    utilization = twin.get_utilization_state()

    assert (
        utilization["links"]["L3"]
        ["utilization_percent"]
        == 50
    )


def test_energy_parameters():
    twin = DigitalTwin(CONFIG)

    twin.set_energy_parameters(
        active_power_watts=100,
        idle_power_watts=60
    )

    parameters = twin.get_energy_parameters()

    assert parameters["active_power_watts"] == 100
    assert parameters["idle_power_watts"] == 60


def test_validation():
    twin = DigitalTwin(CONFIG)

    errors = twin.validate()

    assert errors == []


if __name__ == "__main__":

    tests = [
        test_topology,
        test_paths,
        test_selected_path,
        test_invalid_path,
        test_traffic_state,
        test_utilization,
        test_energy_parameters,
        test_validation
    ]

    for test in tests:
        test()

    print(
        "\nAll Phase 4 Digital Twin tests PASSED."
    )
