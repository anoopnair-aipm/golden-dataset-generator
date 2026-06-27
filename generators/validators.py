import re
from typing import Dict, Any, List, Tuple
from datetime import datetime


class ValidationError:
    """Represents a validation error."""

    def __init__(self, field: str, record_idx: int, rule: str, message: str):
        self.field = field
        self.record_idx = record_idx
        self.rule = rule
        self.message = message

    def __str__(self):
        return f"Record {self.record_idx}, Field '{self.field}': {self.message}"


class FieldValidator:
    """Validates individual field values against schema rules."""

    @staticmethod
    def validate_field(
        field_name: str, value: Any, field_definition: Dict[str, Any], record_idx: int
    ) -> List[ValidationError]:
        """
        Validate a single field value.

        Args:
            field_name: Name of the field
            value: The value to validate
            field_definition: Field definition from schema
            record_idx: Index of the record being validated

        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        validation_rules = field_definition.get("validation", {})
        field_type = field_definition.get("type")

        # Check required fields
        if field_definition.get("required", False) and value is None:
            errors.append(
                ValidationError(
                    field_name, record_idx, "required", f"Required field is missing"
                )
            )
            return errors  # Skip further validation if required field is missing

        if value is None:
            return errors  # Optional field, skip validation

        # Type validation
        type_errors = FieldValidator._validate_type(
            field_name, value, field_type, record_idx
        )
        errors.extend(type_errors)

        if type_errors:
            return errors  # Skip further validation if type is wrong

        # String validations
        if field_type == "string":
            if "min_length" in validation_rules:
                if len(value) < validation_rules["min_length"]:
                    errors.append(
                        ValidationError(
                            field_name,
                            record_idx,
                            "min_length",
                            f"Length {len(value)} is less than minimum {validation_rules['min_length']}",
                        )
                    )

            if "max_length" in validation_rules:
                if len(value) > validation_rules["max_length"]:
                    errors.append(
                        ValidationError(
                            field_name,
                            record_idx,
                            "max_length",
                            f"Length {len(value)} is greater than maximum {validation_rules['max_length']}",
                        )
                    )

            if "pattern" in validation_rules:
                pattern = validation_rules["pattern"]
                if not re.match(pattern, value):
                    errors.append(
                        ValidationError(
                            field_name,
                            record_idx,
                            "pattern",
                            f"Value '{value}' does not match pattern '{pattern}'",
                        )
                    )

            if "enum" in validation_rules:
                if value not in validation_rules["enum"]:
                    errors.append(
                        ValidationError(
                            field_name,
                            record_idx,
                            "enum",
                            f"Value '{value}' is not in allowed values: {validation_rules['enum']}",
                        )
                    )

        # Integer validations
        elif field_type == "integer":
            if "min" in validation_rules:
                if value < validation_rules["min"]:
                    errors.append(
                        ValidationError(
                            field_name,
                            record_idx,
                            "min",
                            f"Value {value} is less than minimum {validation_rules['min']}",
                        )
                    )

            if "max" in validation_rules:
                if value > validation_rules["max"]:
                    errors.append(
                        ValidationError(
                            field_name,
                            record_idx,
                            "max",
                            f"Value {value} is greater than maximum {validation_rules['max']}",
                        )
                    )

        # DateTime validations
        elif field_type == "string" and "format" in validation_rules:
            if validation_rules["format"] == "date-time":
                if not FieldValidator._is_valid_datetime(value):
                    errors.append(
                        ValidationError(
                            field_name,
                            record_idx,
                            "format",
                            f"Value '{value}' is not a valid ISO 8601 datetime",
                        )
                    )

        return errors

    @staticmethod
    def _validate_type(
        field_name: str, value: Any, field_type: str, record_idx: int
    ) -> List[ValidationError]:
        """Validate that value matches the field type."""
        errors = []
        type_map = {
            "string": str,
            "integer": int,
            "boolean": bool,
            "array": list,
        }

        expected_type = type_map.get(field_type)
        if expected_type and not isinstance(value, expected_type):
            errors.append(
                ValidationError(
                    field_name,
                    record_idx,
                    "type",
                    f"Expected {field_type} but got {type(value).__name__}",
                )
            )

        return errors

    @staticmethod
    def _is_valid_datetime(value: str) -> bool:
        """Check if value is a valid ISO 8601 datetime."""
        try:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
            return True
        except (ValueError, AttributeError):
            return False


class DatasetValidator:
    """Validates entire datasets against schema rules."""

    def __init__(self, schema: Dict[str, Any]):
        self.schema = schema

    def validate_dataset(self, dataset: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate an entire dataset.

        Args:
            dataset: Dataset to validate (should have 'data' key with records)

        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []
        records = dataset.get("data", [])
        fields = self.schema["schema"]["fields"]

        # Validate each record
        for record_idx, record in enumerate(records):
            for field in fields:
                field_name = field.get("name")
                value = record.get(field_name)

                field_errors = FieldValidator.validate_field(
                    field_name, value, field, record_idx
                )
                errors.extend([str(e) for e in field_errors])

        # Check cross-field rules
        cross_field_errors = self._validate_cross_field_rules(records)
        errors.extend(cross_field_errors)

        is_valid = len(errors) == 0
        return is_valid, errors

    def _validate_cross_field_rules(self, records: List[Dict[str, Any]]) -> List[str]:
        """Validate rules that span multiple fields."""
        errors = []
        quality_rules = self.schema.get("quality_rules", {}).get("rules", [])

        for rule in quality_rules:
            rule_name = rule.get("name")

            if rule_name == "created_before_updated":
                for idx, record in enumerate(records):
                    created = record.get("created_at")
                    updated = record.get("updated_at")
                    if created and updated:
                        try:
                            created_dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                            updated_dt = datetime.fromisoformat(updated.replace("Z", "+00:00"))
                            if created_dt > updated_dt:
                                errors.append(
                                    f"Record {idx}: created_at ({created}) is after updated_at ({updated})"
                                )
                        except ValueError:
                            pass

            elif rule_name == "no_duplicate_ids":
                ids = {}
                for idx, record in enumerate(records):
                    record_id = record.get("id")
                    if record_id:
                        if record_id in ids:
                            errors.append(
                                f"Record {idx}: Duplicate ID '{record_id}' (also found in record {ids[record_id]})"
                            )
                        else:
                            ids[record_id] = idx

        return errors

    def generate_report(self, dataset: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a validation report for a dataset.

        Args:
            dataset: Dataset to validate

        Returns:
            Validation report as dictionary
        """
        is_valid, errors = self.validate_dataset(dataset)

        metadata = dataset.get("metadata", {})
        records = dataset.get("data", [])

        report = {
            "status": "VALID" if is_valid else "INVALID",
            "summary": {
                "total_records": len(records),
                "total_errors": len(errors),
                "schema_name": metadata.get("schema_name"),
                "generated_at": metadata.get("generated_at"),
            },
            "errors": errors[:100],  # Limit to first 100 errors
            "error_count_truncated": len(errors) > 100,
        }

        if errors and len(errors) > 100:
            report["summary"]["total_errors_note"] = f"Showing first 100 of {len(errors)} errors"

        return report
