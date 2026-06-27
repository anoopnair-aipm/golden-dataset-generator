import json
import random
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional
from pathlib import Path

from .base_generator import (
    UUIDGenerator,
    UsernameGenerator,
    EmailGenerator,
    FirstNameGenerator,
    LastNameGenerator,
    IntegerRangeGenerator,
    ChoiceGenerator,
    DateTimeGenerator,
    DerivedDateTimeGenerator,
    BooleanGenerator,
    ArrayGenerator,
    FieldGenerator,
)


class DatasetGenerator:
    """Main class for generating golden datasets from schemas."""

    def __init__(self, schema: Dict[str, Any], seed: Optional[int] = None):
        """
        Initialize the generator with a schema.

        Args:
            schema: Dictionary containing the dataset schema definition
            seed: Random seed for reproducibility
        """
        self.schema = schema
        self.seed = seed or 12345
        random.seed(self.seed)
        self.generated_values = {}  # Track generated values for uniqueness
        self.field_generators = {}

    def _create_field_generator(self, field: Dict[str, Any]) -> FieldGenerator:
        """Create appropriate generator for a field based on its configuration."""
        generator_config = field.get("generator")

        # NOTE: We do NOT pass seed to individual field generators here.
        # The seed is set ONCE in DatasetGenerator.__init__ via random.seed(self.seed).
        # Passing seed to each generator would call random.seed() again, resetting the
        # global random state and causing duplicate values (e.g. SKU uniqueness failures).

        if isinstance(generator_config, str):
            # Simple generator type
            if generator_config == "uuid":
                return UUIDGenerator(seed=None)
            elif generator_config == "email":
                return EmailGenerator(seed=None)
            elif generator_config == "first_name":
                return FirstNameGenerator(seed=None)
            elif generator_config == "last_name":
                return LastNameGenerator(seed=None)
            else:
                raise ValueError(f"Unknown generator type: {generator_config}")

        elif isinstance(generator_config, dict):
            gen_type = generator_config.get("type")

            if gen_type == "username":
                prefix = generator_config.get("prefix", "user_")
                return UsernameGenerator(prefix=prefix, seed=None)

            elif gen_type == "integer_range":
                min_val = generator_config.get("min", 0)
                max_val = generator_config.get("max", 100)
                return IntegerRangeGenerator(min_val=min_val, max_val=max_val, seed=None)

            elif gen_type == "choice":
                values = generator_config.get("values", [])
                weights = generator_config.get("weights")
                return ChoiceGenerator(values=values, weights=weights, seed=None)

            elif gen_type == "datetime":
                start_date = generator_config.get("start_date", "2020-01-01")
                end_date = generator_config.get("end_date", "2025-12-31")
                fmt = generator_config.get("format", "iso")
                return DateTimeGenerator(
                    start_date=start_date, end_date=end_date, format=fmt, seed=None
                )

            elif gen_type == "datetime_derived":
                # This will be handled specially during generation
                return None

            elif gen_type == "boolean":
                true_prob = generator_config.get("true_probability", 0.5)
                return BooleanGenerator(true_probability=true_prob, seed=None)

            elif gen_type == "array":
                items = generator_config.get("items", [])
                min_items = generator_config.get("min_items", 0)
                max_items = generator_config.get("max_items", 5)
                return ArrayGenerator(
                    items=items, min_items=min_items, max_items=max_items, seed=None
                )

        raise ValueError(f"Cannot create generator for field: {field.get('name')}")

    def _generate_field_value(self, field: Dict[str, Any], record: Dict[str, Any]) -> Any:
        """
        Generate a value for a field.

        Args:
            field: Field definition from schema
            record: Current record being generated (for derived fields)

        Returns:
            Generated value
        """
        generator_config = field.get("generator")
        field_name = field.get("name")
        is_unique = field.get("unique", False)

        # Handle derived datetime fields
        if isinstance(generator_config, dict) and generator_config.get("type") == "datetime_derived":
            base_field = generator_config.get("base_field")
            base_value = record.get(base_field)
            offset_days_min = generator_config.get("offset_days_min", 0)
            offset_days_max = generator_config.get("offset_days_max", 365)
            fmt = generator_config.get("format", "iso")

            gen = DerivedDateTimeGenerator(
                base_value=base_value,
                offset_days_min=offset_days_min,
                offset_days_max=offset_days_max,
                format=fmt,
                seed=None,  # Never reset global random state mid-generation
            )
            return gen.generate()

        # Get or create generator
        if field_name not in self.field_generators:
            self.field_generators[field_name] = self._create_field_generator(field)

        generator = self.field_generators[field_name]
        if generator is None:
            return None

        # Generate value with uniqueness check
        if is_unique:
            if field_name not in self.generated_values:
                self.generated_values[field_name] = set()

            max_attempts = 1000
            for _ in range(max_attempts):
                value = generator.generate()
                if value not in self.generated_values[field_name]:
                    self.generated_values[field_name].add(value)
                    return value

            raise ValueError(
                f"Could not generate unique value for field {field_name} after {max_attempts} attempts"
            )

        return generator.generate()

    def generate_record(self) -> Dict[str, Any]:
        """Generate a single record."""
        record = {}
        fields = self.schema["schema"]["fields"]

        for field in fields:
            field_name = field.get("name")
            required = field.get("required", False)

            if required or random.random() > 0.3:  # 70% chance for optional fields
                value = self._generate_field_value(field, record)
                record[field_name] = value

        return record

    def generate_dataset(self, count: int) -> Dict[str, Any]:
        """
        Generate a complete dataset.

        Args:
            count: Number of records to generate

        Returns:
            Dictionary with metadata and records
        """
        records = []
        for _ in range(count):
            records.append(self.generate_record())

        dataset = {
            "metadata": {
                "schema_name": self.schema["metadata"]["name"],
                "schema_version": self.schema["metadata"]["version"],
                "description": self.schema["metadata"]["description"],
                "record_count": count,
                "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "generator_seed": self.seed,
                "data_quality_rules": len(
                    self.schema.get("quality_rules", {}).get("rules", [])
                ),
            },
            "data": records,
        }

        return dataset

    def save_dataset(self, dataset: Dict[str, Any], output_path: str) -> None:
        """
        Save dataset to a JSON file.

        Args:
            dataset: Generated dataset
            output_path: Path to save the dataset
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w") as f:
            json.dump(dataset, f, indent=2, default=str)

        print(f"Dataset saved to {output_path}")
