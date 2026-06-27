"""
Tests for the validators module.
"""

import pytest
import json
from pathlib import Path

from generators import FieldValidator, DatasetValidator


@pytest.fixture
def sample_schema():
    """Load sample user schema for testing."""
    schema_path = Path(__file__).parent.parent / "schemas" / "user-dataset.json"
    with open(schema_path, "r") as f:
        return json.load(f)


@pytest.fixture
def sample_field():
    """Get a sample field definition."""
    return {
        "name": "email",
        "type": "string",
        "required": True,
        "validation": {"pattern": "^[^@]+@[^@]+\\.[^@]+$"},
    }


class TestFieldValidator:
    """Test field validation."""

    def test_valid_email(self, sample_field):
        """Test validation of a valid email."""
        errors = FieldValidator.validate_field("email", "user@example.com", sample_field, 0)
        assert len(errors) == 0

    def test_invalid_email(self, sample_field):
        """Test validation of invalid email."""
        errors = FieldValidator.validate_field("email", "invalid-email", sample_field, 0)
        assert len(errors) > 0
        assert "pattern" in str(errors[0])

    def test_missing_required_field(self, sample_field):
        """Test validation of missing required field."""
        errors = FieldValidator.validate_field("email", None, sample_field, 0)
        assert len(errors) > 0
        assert "Required" in str(errors[0]) or "required" in str(errors[0])

    def test_string_length_validation(self):
        """Test string length validation."""
        field = {
            "name": "username",
            "type": "string",
            "required": True,
            "validation": {"min_length": 3, "max_length": 20},
        }

        # Valid length
        errors = FieldValidator.validate_field("username", "validuser", field, 0)
        assert len(errors) == 0

        # Too short
        errors = FieldValidator.validate_field("username", "ab", field, 0)
        assert len(errors) > 0

        # Too long
        errors = FieldValidator.validate_field("username", "a" * 21, field, 0)
        assert len(errors) > 0

    def test_integer_range_validation(self):
        """Test integer range validation."""
        field = {"name": "age", "type": "integer", "required": False, "validation": {"min": 0, "max": 150}}

        # Valid
        errors = FieldValidator.validate_field("age", 25, field, 0)
        assert len(errors) == 0

        # Too low
        errors = FieldValidator.validate_field("age", -1, field, 0)
        assert len(errors) > 0

        # Too high
        errors = FieldValidator.validate_field("age", 151, field, 0)
        assert len(errors) > 0

    def test_enum_validation(self):
        """Test enum validation."""
        field = {
            "name": "status",
            "type": "string",
            "required": True,
            "validation": {"enum": ["active", "inactive", "suspended"]},
        }

        # Valid
        errors = FieldValidator.validate_field("status", "active", field, 0)
        assert len(errors) == 0

        # Invalid
        errors = FieldValidator.validate_field("status", "unknown", field, 0)
        assert len(errors) > 0

    def test_type_validation(self):
        """Test type validation."""
        field = {"name": "age", "type": "integer", "required": True, "validation": {}}

        # Wrong type
        errors = FieldValidator.validate_field("age", "not_a_number", field, 0)
        assert len(errors) > 0
        # Check if error is about type mismatch
        assert "Expected" in str(errors[0]) or "type" in str(errors[0]).lower()


class TestDatasetValidator:
    """Test dataset-level validation."""

    def test_valid_dataset(self, sample_schema):
        """Test validation of a valid dataset."""
        validator = DatasetValidator(sample_schema)

        dataset = {
            "metadata": {"schema_name": "User Dataset", "record_count": 2},
            "data": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "username": "user_test_1",
                    "email": "test1@example.com",
                    "first_name": "John",
                    "last_name": "Doe",
                    "status": "active",
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-02T00:00:00Z",
                    "verified": True,
                },
                {
                    "id": "223e4567-e89b-12d3-a456-426614174001",
                    "username": "user_test_2",
                    "email": "test2@example.com",
                    "first_name": "Jane",
                    "last_name": "Smith",
                    "status": "inactive",
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-02T00:00:00Z",
                    "verified": False,
                },
            ],
        }

        is_valid, errors = validator.validate_dataset(dataset)
        assert is_valid
        assert len(errors) == 0

    def test_cross_field_validation(self, sample_schema):
        """Test cross-field validation rules."""
        validator = DatasetValidator(sample_schema)

        # created_at after updated_at should fail
        dataset = {
            "metadata": {"schema_name": "User Dataset", "record_count": 1},
            "data": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "username": "user_test_1",
                    "email": "test1@example.com",
                    "first_name": "John",
                    "last_name": "Doe",
                    "status": "active",
                    "created_at": "2024-01-02T00:00:00Z",
                    "updated_at": "2024-01-01T00:00:00Z",  # Before created_at
                    "verified": True,
                }
            ],
        }

        is_valid, errors = validator.validate_dataset(dataset)
        assert not is_valid
        assert any("created_at" in error for error in errors)

    def test_duplicate_id_detection(self, sample_schema):
        """Test detection of duplicate IDs."""
        validator = DatasetValidator(sample_schema)

        dataset = {
            "metadata": {"schema_name": "User Dataset", "record_count": 2},
            "data": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",  # Duplicate
                    "username": "user_test_1",
                    "email": "test1@example.com",
                    "first_name": "John",
                    "last_name": "Doe",
                    "status": "active",
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-02T00:00:00Z",
                    "verified": True,
                },
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",  # Duplicate
                    "username": "user_test_2",
                    "email": "test2@example.com",
                    "first_name": "Jane",
                    "last_name": "Smith",
                    "status": "active",
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-02T00:00:00Z",
                    "verified": True,
                },
            ],
        }

        is_valid, errors = validator.validate_dataset(dataset)
        assert not is_valid
        assert any("Duplicate ID" in error for error in errors)

    def test_validation_report(self, sample_schema):
        """Test validation report generation."""
        validator = DatasetValidator(sample_schema)

        dataset = {
            "metadata": {"schema_name": "User Dataset", "record_count": 1, "generated_at": "2024-01-01T00:00:00Z"},
            "data": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "username": "user_test_1",
                    "email": "test1@example.com",
                    "first_name": "John",
                    "last_name": "Doe",
                    "status": "active",
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-02T00:00:00Z",
                    "verified": True,
                }
            ],
        }

        report = validator.generate_report(dataset)

        assert "status" in report
        assert "summary" in report
        assert "errors" in report
        assert report["status"] == "VALID"
