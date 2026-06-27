# Command Reference

Quick reference for all available commands.

## Generate Command

Generate a new dataset from a schema.

```bash
python3 generate.py generate [OPTIONS]
```

### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--schema` | path | **required** | Path to schema JSON file |
| `--size` | choice | small | Dataset size: small, medium, large |
| `--count` | int | from size | Override record count |
| `--seed` | int | 12345 | Random seed for reproducibility |
| `--output` | path | auto | Output file path |
| `--validate` | flag | false | Validate dataset after generation |

### Examples

```bash
# Generate with defaults
python3 generate.py generate --schema schemas/user-dataset.json

# Generate medium dataset
python3 generate.py generate --schema schemas/user-dataset.json --size medium

# Generate with custom count
python3 generate.py generate --schema schemas/user-dataset.json --size small --count 100

# Generate with specific seed (reproducible)
python3 generate.py generate --schema schemas/user-dataset.json --seed 999

# Generate to custom location
python3 generate.py generate --schema schemas/user-dataset.json --output my-data.json

# Generate and validate
python3 generate.py generate --schema schemas/user-dataset.json --validate

# Generate product dataset
python3 generate.py generate --schema schemas/product-dataset.json --size medium

# All options combined
python3 generate.py generate \
  --schema schemas/user-dataset.json \
  --size large \
  --count 500000 \
  --seed 42 \
  --output large-users.json \
  --validate
```

## Validate Command

Validate an existing dataset against a schema.

```bash
python3 generate.py validate [OPTIONS]
```

### Options

| Option | Type | Description |
|--------|------|-------------|
| `--dataset` | path | **required** Path to dataset JSON file |
| `--schema` | path | **required** Path to schema JSON file |

### Examples

```bash
# Validate a dataset
python3 generate.py validate \
  --dataset datasets/small/data.json \
  --schema schemas/user-dataset.json

# Validate custom dataset
python3 generate.py validate \
  --dataset my-data.json \
  --schema schemas/user-dataset.json
```

### Output

```
Validation Report: VALID
Schema: User Dataset
Records: 500
Errors: 0
```

If validation fails, shows first 10 errors and total count.

## List Sizes Command

Display available dataset sizes and configurations.

```bash
python3 generate.py list-sizes
```

### Output

```
Available dataset sizes:

  SMALL
    Description: Development and unit testing
    Default count: 500
    Range: [100, 1000]

  MEDIUM
    Description: Integration testing and demos
    Default count: 50000
    Range: [10000, 100000]

  LARGE
    Description: Performance testing and benchmarks
    Default count: 1000000
    Range: [1000000, 10000000]
```

## Help Command

Display help information.

```bash
python3 generate.py --help
python3 generate.py generate --help
python3 generate.py validate --help
```

## Common Workflows

### Development/Testing

```bash
# Quick small dataset for unit tests
python3 generate.py generate --schema schemas/user-dataset.json --size small

# With validation to ensure quality
python3 generate.py generate --schema schemas/user-dataset.json --validate
```

### Integration Testing

```bash
# Medium dataset with consistent seed
python3 generate.py generate \
  --schema schemas/user-dataset.json \
  --size medium \
  --seed 12345
```

### Performance Testing

```bash
# Large dataset for benchmarking
python3 generate.py generate \
  --schema schemas/user-dataset.json \
  --size large

# Or custom large count
python3 generate.py generate \
  --schema schemas/user-dataset.json \
  --count 5000000
```

### Reproducible Datasets

```bash
# Generate with specific seed
python3 generate.py generate \
  --schema schemas/user-dataset.json \
  --size small \
  --seed 999

# Later, regenerate identical dataset
python3 generate.py generate \
  --schema schemas/user-dataset.json \
  --size small \
  --seed 999
```

### Custom Location

```bash
# Save to specific path
python3 generate.py generate \
  --schema schemas/user-dataset.json \
  --output /var/data/users.json

# Save to different directory
python3 generate.py generate \
  --schema schemas/user-dataset.json \
  --output ./backups/users-backup.json
```

### Multiple Datasets

```bash
# Generate users
python3 generate.py generate --schema schemas/user-dataset.json --output users.json

# Generate products
python3 generate.py generate --schema schemas/product-dataset.json --output products.json

# Validate both
python3 generate.py validate --dataset users.json --schema schemas/user-dataset.json
python3 generate.py validate --dataset products.json --schema schemas/product-dataset.json
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Validation failed or invalid arguments |
| 127 | Command not found |

## Environment

### Python Version
- Requires: Python 3.6+
- Tested on: Python 3.13

### Dependencies
- Core: None (standard library only)
- Testing: pytest, pytest-cov (optional)

### Files Generated
- Datasets: `datasets/{size}/data.json`
- Metadata: Included in dataset JSON
- Log files: None by default

## Tips & Tricks

### Quick Test
```bash
python3 generate.py generate --schema schemas/user-dataset.json --size small --count 10
```

### Verbose Output
```bash
python3 generate.py generate --schema schemas/user-dataset.json --validate
# Shows validation report
```

### Different Seeds
```bash
# Generate multiple versions
for seed in 42 99 999; do
  python3 generate.py generate \
    --schema schemas/user-dataset.json \
    --seed $seed \
    --output data-seed-$seed.json
done
```

### Batch Generation
```bash
# Small for tests
python3 generate.py generate --schema schemas/user-dataset.json --size small --output small.json

# Medium for staging
python3 generate.py generate --schema schemas/user-dataset.json --size medium --output medium.json

# Large for production test
python3 generate.py generate --schema schemas/user-dataset.json --size large --output large.json
```

### Monitor Progress
```bash
# Watch file size grow
watch -n 1 'ls -lh datasets/*/data.json'

# In a separate terminal while generating large dataset
```

## Troubleshooting

### Command Not Found
```bash
# Make sure you're in the correct directory
cd /path/to/goldenDataSet
python3 generate.py --help
```

### Schema Not Found
```bash
# Check schema path
ls -la schemas/user-dataset.json

# Verify path is correct
python3 generate.py generate --schema ./schemas/user-dataset.json
```

### Validation Errors
```bash
# Run with validation to see errors
python3 generate.py generate --schema schemas/user-dataset.json --validate

# Validate existing dataset
python3 generate.py validate --dataset data.json --schema schemas/user-dataset.json
```

### Memory Issues
```bash
# Generate smaller size
python3 generate.py generate --schema schemas/user-dataset.json --size small

# Reduce count for large size
python3 generate.py generate --schema schemas/user-dataset.json --size large --count 100000
```

---

For more information, see:
- README.md - Full documentation
- QUICKSTART.md - 5-minute guide
- BEST_PRACTICES.md - Best practices
- examples/USAGE.md - Detailed usage guide
