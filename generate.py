#!/usr/bin/env python3
"""
Golden Dataset Generator CLI

Command-line interface for generating benchmark and reference datasets.
"""

import argparse
import json
import sys
from pathlib import Path

from generators import DatasetGenerator, DatasetValidator


def load_schema(schema_path: str) -> dict:
    """Load and validate schema file."""
    try:
        with open(schema_path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Schema file not found: {schema_path}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in schema file: {e}", file=sys.stderr)
        sys.exit(1)


def load_config(config_path: str = "config/sizes.json") -> dict:
    """Load size configuration."""
    try:
        with open(config_path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: Config file not found: {config_path}", file=sys.stderr)
        return {}


def get_record_count(size: str, config: dict, custom_count: int = None) -> int:
    """Get record count for a given size."""
    if custom_count:
        return custom_count

    sizes = config.get("sizes", {})
    if size in sizes:
        return sizes[size].get("default_count", 1000)

    return 1000


def cmd_generate(args):
    """Handle generate command."""
    schema = load_schema(args.schema)
    config = load_config()

    record_count = get_record_count(args.size, config, args.count)
    print(f"Generating {record_count} records from schema: {args.schema}")

    generator = DatasetGenerator(schema, seed=args.seed)
    dataset = generator.generate_dataset(record_count)

    if args.validate:
        validator = DatasetValidator(schema)
        is_valid, errors = validator.validate_dataset(dataset)
        if not is_valid:
            print(f"Warning: Dataset has {len(errors)} validation errors:", file=sys.stderr)
            for error in errors[:5]:
                print(f"  - {error}", file=sys.stderr)
            if len(errors) > 5:
                print(f"  ... and {len(errors) - 5} more", file=sys.stderr)

    output_path = args.output or f"datasets/{args.size}/data.json"
    generator.save_dataset(dataset, output_path)

    print(f"Generated {record_count} records")
    print(f"Seed: {args.seed}")
    print(f"Output: {output_path}")


def cmd_validate(args):
    """Handle validate command."""
    schema = load_schema(args.schema)

    try:
        with open(args.dataset, "r") as f:
            dataset = json.load(f)
    except FileNotFoundError:
        print(f"Error: Dataset file not found: {args.dataset}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in dataset file: {e}", file=sys.stderr)
        sys.exit(1)

    validator = DatasetValidator(schema)
    report = validator.generate_report(dataset)

    print(f"Validation Report: {report['status']}")
    print(f"Schema: {report['summary']['schema_name']}")
    print(f"Records: {report['summary']['total_records']}")
    print(f"Errors: {report['summary']['total_errors']}")

    if report["errors"]:
        print("\nFirst errors:")
        for error in report["errors"][:10]:
            print(f"  - {error}")

        if len(report["errors"]) > 10:
            print(f"  ... and {len(report['errors']) - 10} more")

    sys.exit(0 if report["status"] == "VALID" else 1)


def cmd_list_sizes(args):
    """Handle list-sizes command."""
    config = load_config()
    sizes = config.get("sizes", {})

    print("Available dataset sizes:")
    for size, config_data in sizes.items():
        print(f"\n  {size.upper()}")
        print(f"    Description: {config_data.get('description')}")
        print(f"    Default count: {config_data.get('default_count')}")
        print(f"    Range: {config_data.get('record_count_range')}")


def main():
    parser = argparse.ArgumentParser(
        description="Golden Dataset Generator - Create benchmark datasets from schemas"
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Generate command
    gen_parser = subparsers.add_parser("generate", help="Generate a new dataset")
    gen_parser.add_argument(
        "--schema", required=True, help="Path to schema JSON file"
    )
    gen_parser.add_argument(
        "--size",
        default="small",
        choices=["small", "medium", "large"],
        help="Dataset size (small, medium, large)",
    )
    gen_parser.add_argument(
        "--count", type=int, help="Override record count for the size"
    )
    gen_parser.add_argument(
        "--seed", type=int, default=12345, help="Random seed for reproducibility"
    )
    gen_parser.add_argument(
        "--output", help="Output file path (default: datasets/{size}/data.json)"
    )
    gen_parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate dataset after generation",
    )
    gen_parser.set_defaults(func=cmd_generate)

    # Validate command
    val_parser = subparsers.add_parser("validate", help="Validate a dataset")
    val_parser.add_argument("--dataset", required=True, help="Path to dataset JSON file")
    val_parser.add_argument("--schema", required=True, help="Path to schema JSON file")
    val_parser.set_defaults(func=cmd_validate)

    # List sizes command
    list_parser = subparsers.add_parser("list-sizes", help="List available dataset sizes")
    list_parser.set_defaults(func=cmd_list_sizes)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
