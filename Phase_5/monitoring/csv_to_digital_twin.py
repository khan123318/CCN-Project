import argparse
import csv
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(
    0,
    str(PROJECT_ROOT / "Phase_4" / "digital_twin")
)

from digital_twin import DigitalTwin


LINK_MAPPING = {
    "s1_to_s2": "L3",
    "s2_to_s4": "L4",
    "s1_to_s3": "L5",
    "s3_to_s4": "L6",
    "s1_to_s4": "L7",
}


def main():
    parser = argparse.ArgumentParser(
        description="Update Digital Twin utilization from OVS telemetry CSV."
    )

    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    csv_file = Path(args.input)
    output_file = Path(args.output)

    config_file = (
        PROJECT_ROOT
        / "Phase_4"
        / "config"
        / "twin_config.json"
    )

    if not csv_file.is_file():
        raise FileNotFoundError(
            f"Telemetry CSV not found: {csv_file}"
        )

    if output_file.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing Twin state: {output_file}"
        )

    latest_samples = {}

    with csv_file.open("r", newline="") as file:
        reader = csv.DictReader(file)

        required_columns = {
            "link",
            "utilization_percent",
            "timestamp",
        }

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError(
                "Telemetry CSV is missing required columns: "
                + ", ".join(sorted(required_columns))
            )

        for row in reader:
            link_name = row["link"]

            if link_name not in LINK_MAPPING:
                continue

            latest_samples[link_name] = row

    missing_links = (
        set(LINK_MAPPING) - set(latest_samples)
    )

    if missing_links:
        raise ValueError(
            "Telemetry is missing these links: "
            + ", ".join(sorted(missing_links))
        )

    twin = DigitalTwin(config_file)

    validation_errors = twin.validate()

    if validation_errors:
        raise RuntimeError(
            "Digital Twin validation failed: "
            + "; ".join(validation_errors)
        )

    for link_name, link_id in LINK_MAPPING.items():
        sample = latest_samples[link_name]

        utilization = float(
            sample["utilization_percent"]
        )

        twin.update_link_utilization(
            link_id,
            utilization
        )

        print(
            f"{link_name} -> {link_id}: "
            f"{utilization:.2f}% "
            f"(sample: {sample['timestamp']})"
        )

    twin.save_state(output_file)

    print("\nDigital Twin telemetry update completed.")


if __name__ == "__main__":
    main()
