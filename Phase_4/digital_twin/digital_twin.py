
import json
from pathlib import Path
from datetime import datetime


class DigitalTwin:
    """
    Digital representation of the Energy-Aware Network.

    Phase 4 responsibilities:
    - Represent topology
    - Represent links
    - Represent traffic state
    - Represent utilization state
    - Represent routing state
    - Represent energy-model parameters

    Actual traffic measurements and energy calculations are
    introduced in later project phases.
    """

    def __init__(self, config_path):
        self.config_path = Path(config_path)
        self.state = self._load_config()

        self.state["metadata"] = {
            "created_at": datetime.now().isoformat(),
            "phase": "Phase 4",
            "model": "Energy-Aware Network Digital Twin"
        }

    def _load_config(self):
        """Load the initial Digital Twin state from JSON."""
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}"
            )

        with open(self.config_path, "r", encoding="utf-8") as file:
            return json.load(file)

    # ---------------------------------------------------------
    # Topology
    # ---------------------------------------------------------

    def get_hosts(self):
        """Return all hosts in the network."""
        return self.state["network"]["hosts"]

    def get_switches(self):
        """Return all switches in the network."""
        return self.state["network"]["switches"]

    def get_links(self):
        """Return all network links."""
        return self.state["links"]

    # ---------------------------------------------------------
    # Routing
    # ---------------------------------------------------------

    def get_available_paths(self):
        """Return all candidate paths."""
        return self.state["paths"]

    def get_selected_path(self):
        """Return currently selected path."""
        return self.state["routing"]["selected_path"]

    def set_selected_path(self, path_name):
        """
        Change the Digital Twin's selected routing state.

        This does NOT change the actual Mininet/Ryu network.
        It only changes the model state.
        """

        available_paths = self.state["routing"]["available_paths"]

        if path_name not in available_paths:
            raise ValueError(
                f"Invalid path '{path_name}'. "
                f"Available paths: {available_paths}"
            )

        self.state["routing"]["selected_path"] = path_name

    # ---------------------------------------------------------
    # Traffic
    # ---------------------------------------------------------

    def update_traffic_state(
        self,
        level=None,
        rate_mbps=None,
        duration_seconds=None
    ):
        """
        Update traffic information.

        Actual experimental values should be supplied later
        by the controlled traffic experiments.
        """

        traffic = self.state["traffic"]

        if level is not None:
            traffic["level"] = level

        if rate_mbps is not None:
            traffic["rate_mbps"] = rate_mbps

        if duration_seconds is not None:
            traffic["duration_seconds"] = duration_seconds

    def get_traffic_state(self):
        """Return current traffic state."""
        return self.state["traffic"]

    # ---------------------------------------------------------
    # Utilization
    # ---------------------------------------------------------

    def update_link_utilization(self, link_id, utilization_percent):
        """
        Store utilization information for a link.

        Expected value:
        0 <= utilization_percent <= 100
        """

        if not 0 <= utilization_percent <= 100:
            raise ValueError(
                "Link utilization must be between 0 and 100 percent."
            )

        self.state["utilization"]["links"][link_id] = {
            "utilization_percent": utilization_percent
        }

    def update_switch_utilization(
        self,
        switch_id,
        utilization_percent
    ):
        """
        Store utilization information for a switch.
        """

        if not 0 <= utilization_percent <= 100:
            raise ValueError(
                "Switch utilization must be between 0 and 100 percent."
            )

        self.state["utilization"]["switches"][switch_id] = {
            "utilization_percent": utilization_percent
        }

    def get_utilization_state(self):
        """Return current utilization state."""
        return self.state["utilization"]

    # ---------------------------------------------------------
    # Energy model parameters
    # ---------------------------------------------------------

    def set_energy_parameters(
        self,
        active_power_watts=None,
        idle_power_watts=None
    ):
        """
        Store energy-model parameters.

        These values should later be source-backed or explicitly
        documented as simulation assumptions.
        """

        parameters = self.state["energy"]["parameters"]

        if active_power_watts is not None:
            if active_power_watts < 0:
                raise ValueError(
                    "Active power cannot be negative."
                )

            parameters["active_power_watts"] = active_power_watts

        if idle_power_watts is not None:
            if idle_power_watts < 0:
                raise ValueError(
                    "Idle power cannot be negative."
                )

            parameters["idle_power_watts"] = idle_power_watts

    def get_energy_parameters(self):
        """Return energy-model parameters."""
        return self.state["energy"]["parameters"]

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------

    def validate(self):
        """
        Validate the Digital Twin against the known Phase 2/3
        network design.
        """

        errors = []

        hosts = self.get_hosts()
        switches = self.get_switches()
        links = self.get_links()
        paths = self.get_available_paths()

        # Host validation
        if "H1" not in hosts:
            errors.append("H1 is missing.")

        if "H2" not in hosts:
            errors.append("H2 is missing.")

        # Switch validation
        expected_switches = {"S1", "S2", "S3", "S4"}

        if set(switches.keys()) != expected_switches:
            errors.append(
                f"Switch set is incorrect: {set(switches.keys())}"
            )

        # Link validation
        if len(links) != 7:
            errors.append(
                f"Expected 7 physical links, found {len(links)}."
            )

        # Path validation
        expected_paths = {"P1", "P2", "P3"}

        if set(paths.keys()) != expected_paths:
            errors.append(
                f"Path set is incorrect: {set(paths.keys())}"
            )

        # Routing validation
        selected_path = self.get_selected_path()

        if selected_path not in expected_paths:
            errors.append(
                f"Invalid selected path: {selected_path}"
            )

        return errors

    # ---------------------------------------------------------
    # State management
    # ---------------------------------------------------------

    def get_state(self):
        """Return the complete Digital Twin state."""
        return self.state

    def save_state(self, output_path):
        """Save the current Digital Twin state to JSON."""

        output_path = Path(output_path)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                self.state,
                file,
                indent=4
            )

        print(
            f"Digital Twin state saved to: {output_path}"
        )

    def print_summary(self):
        """Print a human-readable summary."""

        print("\n========================================")
        print(" ENERGY-AWARE NETWORK DIGITAL TWIN")
        print(" PHASE 4 STATE MODEL")
        print("========================================")

        print("\nHosts:")
        for host, information in self.get_hosts().items():
            print(
                f"  {host}: "
                f"{information['ip']} "
                f"({information['role']})"
            )

        print("\nSwitches:")
        for switch, information in self.get_switches().items():
            print(
                f"  {switch}: "
                f"DPID {information['dpid']}"
            )

        print("\nLinks:")
        for link in self.get_links():
            print(
                f"  {link['id']}: "
                f"{link['source']} -> {link['destination']} "
                f"| capacity = {link['capacity_mbps']} Mbps"
            )

        print("\nCandidate Paths:")
        for path, nodes in self.get_available_paths().items():
            print(
                f"  {path}: "
                + " -> ".join(nodes)
            )

        print("\nRouting:")
        print(
            f"  Selected path: "
            f"{self.get_selected_path()}"
        )

        print("\nTraffic State:")
        print(
            f"  Source: "
            f"{self.state['traffic']['source']}"
        )
        print(
            f"  Destination: "
            f"{self.state['traffic']['destination']}"
        )
        print(
            f"  Level: "
            f"{self.state['traffic']['level']}"
        )
        print(
            f"  Rate: "
            f"{self.state['traffic']['rate_mbps']}"
        )
        print(
            f"  Duration: "
            f"{self.state['traffic']['duration_seconds']}"
        )

        print("\nEnergy Parameters:")
        print(
            f"  Active power: "
            f"{self.state['energy']['parameters']['active_power_watts']}"
        )
        print(
            f"  Idle power: "
            f"{self.state['energy']['parameters']['idle_power_watts']}"
        )

        print("\n========================================\n")


# -------------------------------------------------------------
# Main program
# -------------------------------------------------------------

if __name__ == "__main__":

    project_root = Path(__file__).resolve().parents[2]

    config_file = (
        project_root
        / "Phase_4"
        / "config"
        / "twin_config.json"
    )

    output_file = (
        project_root
        / "Phase_4"
        / "results"
        / "digital_twin_state.json"
    )

    twin = DigitalTwin(config_file)

    # Validate the model
    validation_errors = twin.validate()

    if validation_errors:

        print("\nDigital Twin validation FAILED:")

        for error in validation_errors:
            print(f"  - {error}")

        raise SystemExit(1)

    print("\nDigital Twin validation PASSED.")

    twin.print_summary()

    # Save initial state
    twin.save_state(output_file)
