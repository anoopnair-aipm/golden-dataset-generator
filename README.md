# Golden Dataset Generator

A language-agnostic framework for creating benchmark and reference datasets in JSON format. Designed following industry best practices for data reproducibility, validation, and versioning.

## Features

- **Schema-driven generation** - Define data structures with validation rules
- **Configurable sizes** - Support for small, medium, and large datasets
- **Built-in validators** - Schema validation and data quality checks
- **Reproducible output** - Seeded randomization for consistent results
- **Metadata tracking** - Dataset versioning and lineage information
- **Industry best practices** - Data quality, documentation, and audit trails

## Quick Start

```bash
# Generate a small user dataset
python generate.py --schema schemas/user-dataset.json --size small

# Generate a medium dataset with custom seed
python generate.py --schema schemas/user-dataset.json --size medium --seed 42

# Validate an existing dataset
python generate.py --validate datasets/small/users.json --schema schemas/user-dataset.json
```

## Directory Structure

- **schemas/** - Data structure definitions in JSON format
- **generators/** - Python implementation of generation logic
- **datasets/** - Generated datasets organized by size
- **config/** - Configuration files for sizes and generation parameters
- **examples/** - Usage examples and sample outputs
- **tests/** - Test suite for validators and generators

## Configuration Sizes

- **small**: 100-1,000 records (development/testing)
- **medium**: 10,000-100,000 records (integration testing)
- **large**: 1,000,000+ records (performance testing/benchmarks)

## Creating Custom Datasets

1. Define a schema in `schemas/your-dataset.json`
2. Configure generation parameters in the schema
3. Run the generator with your desired size
4. Validate the output

See examples in `schemas/` for detailed schema definitions.
