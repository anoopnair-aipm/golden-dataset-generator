"""
Tests for the data generator module.
"""

import pytest
import json
from pathlib import Path

from generators import (
    DatasetGenerator,
    UUIDGenerator,
    EmailGenerator,
    IntegerRangeGenerator,
    ChoiceGenerator,
)


@pytest.fixture
def sample_schema():
    """Load sample user schema for testing."""
    schema_path = Path(__file__).parent.parent / "schemas" / "user-dataset.json"
    with open(schema_path, "r") as f:
        return json.load(f)


class TestFieldGenerators:
    """Test individual field generators."""

    def test_uuid_generator(self):
        """Test UUID generation."""
        gen = UUIDGenerator(seed=12345)
        uuid1 = gen.generate()
        assert isinstance(uuid1, str)
        assert len(uuid1) == 36  # Standard UUID length
        assert uuid1.count("-") == 4

    def test_email_generator(self):
        """Test email generation."""
        gen = EmailGenerator(seed=12345)
        email = gen.generate()
        assert isinstance(email, str)
        assert "@" in email
        assert "." in email

    def test_integer_range_generator(self):
        """Test integer range generation."""
        gen = IntegerRangeGenerator(min_val=10, max_val=20, seed=12345)
        for _ in range(10):
            value = gen.generate()
            assert isinstance(value, int)
            assert 10 <= value <= 20

    def test_choice_generator(self):
        """Test choice generation."""
        choices = ["active", "inactive", "suspended"]
        gen = ChoiceGenerator(values=choices, seed=12345)
        for _ in range(10):
            value = gen.generate()
            assert value in choices

    def test_choice_generator_with_weights(self):
        """Test weighted choice generation."""
        choices = ["a", "b", "c"]
        weights = [0.7, 0.2, 0.1]
        gen = ChoiceGenerator(values=choices, weights=weights, seed=12345)

        counts = {"a": 0, "b": 0, "c": 0}
        for _ in range(1000):
            value = gen.generate()
            counts[value] += 1

        # Check that distribution roughly matches weights
        assert counts["a"] > counts["b"] > counts["c"]


class TestDatasetGenerator:
    """Test the main dataset generator."""

    def test_generate_single_record(self, sample_schema):
        """Test generating a single record."""
        gen = DatasetGenerator(sample_schema, seed=12345)
        record = gen.generate_record()

        assert isinstance(record, dict)
        assert "id" in record
        assert "email" in record
        assert "username" in record
        assert "first_name" in record
        assert "last_name" in record

    def test_generate_dataset(self, sample_schema):
        """Test generating a full dataset."""
        gen = DatasetGenerator(sample_schema, seed=12345)
        dataset = gen.generate_dataset(10)

        assert "metadata" in dataset
        assert "data" in dataset
        assert len(dataset["data"]) == 10
        assert dataset["metadata"]["record_count"] == 10
        assert dataset["metadata"]["schema_name"] == "User Dataset"

    def test_reproducibility(self, sample_schema):
        """Test that same seed produces same results."""
        gen1 = DatasetGenerator(sample_schema, seed=42)
        dataset1 = gen1.generate_dataset(5)

        gen2 = DatasetGenerator(sample_schema, seed=42)
        dataset2 = gen2.generate_dataset(5)

        # Check that records are identical
        for r1, r2 in zip(dataset1["data"], dataset2["data"]):
            assert r1 == r2

    def test_uniqueness_constraint(self, sample_schema):
        """Test that unique fields are actually unique."""
        gen = DatasetGenerator(sample_schema, seed=12345)
        dataset = gen.generate_dataset(100)

        ids = [r["id"] for r in dataset["data"]]
        assert len(ids) == len(set(ids)), "IDs are not unique"

        emails = [r.get("email") for r in dataset["data"] if "email" in r]
        assert len(emails) == len(set(emails)), "Emails are not unique"
