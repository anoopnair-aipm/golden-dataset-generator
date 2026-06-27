# Golden Dataset Generator - Usage Guide

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Basic Usage

### 1. Generate a Small Dataset

```bash
python generate.py generate --schema schemas/user-dataset.json --size small
```

Output: `datasets/small/data.json`

### 2. Generate a Medium Dataset

```bash
python generate.py generate --schema schemas/user-dataset.json --size medium
```

### 3. Generate a Large Dataset

```bash
python generate.py generate --schema schemas/user-dataset.json --size large
```

## Advanced Usage

### Generate with Custom Record Count

```bash
python generate.py generate --schema schemas/user-dataset.json --size small --count 250
```

### Generate with Specific Seed (for Reproducibility)

```bash
python generate.py generate --schema schemas/user-dataset.json --size small --seed 99999
```

### Generate and Validate

```bash
python generate.py generate --schema schemas/user-dataset.json --size small --validate
```

### Save to Custom Location

```bash
python generate.py generate --schema schemas/user-dataset.json --size small --output /path/to/my-dataset.json
```

## Validation

### Validate Existing Dataset

```bash
python generate.py validate --dataset datasets/small/data.json --schema schemas/user-dataset.json
```

### View Validation Report

The validator generates a detailed report including:
- Total record count
- Number of validation errors
- Detailed error messages for first 100 issues
- Schema information

## List Available Sizes

```bash
python generate.py list-sizes
```

Output:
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

## Using Generated Datasets

### In Python

```python
import json

with open('datasets/small/data.json', 'r') as f:
    dataset = json.load(f)

print(f"Dataset: {dataset['metadata']['schema_name']}")
print(f"Records: {dataset['metadata']['record_count']}")

for record in dataset['data']:
    print(record)
```

### In JavaScript/Node.js

```javascript
const fs = require('fs');

const dataset = JSON.parse(fs.readFileSync('datasets/small/data.json', 'utf8'));

console.log(`Dataset: ${dataset.metadata.schema_name}`);
console.log(`Records: ${dataset.metadata.record_count}`);

dataset.data.forEach(record => console.log(record));
```

### Loading into Databases

#### PostgreSQL
```bash
psql -d mydb -c "\COPY users FROM STDIN WITH (FORMAT json)" < datasets/small/data.json
```

#### MongoDB
```bash
mongoimport --db mydb --collection users --file datasets/small/data.json
```

#### CSV Export
```python
import json
import csv

with open('datasets/small/data.json', 'r') as f:
    dataset = json.load(f)

with open('datasets/small/data.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=dataset['data'][0].keys())
    writer.writeheader()
    writer.writerows(dataset['data'])
```

## Programmatic Usage

### In Python

```python
from generators import DatasetGenerator, DatasetValidator
import json

# Load schema
with open('schemas/user-dataset.json', 'r') as f:
    schema = json.load(f)

# Generate dataset
generator = DatasetGenerator(schema, seed=12345)
dataset = generator.generate_dataset(1000)

# Validate
validator = DatasetValidator(schema)
report = validator.generate_report(dataset)

print(f"Validation Status: {report['status']}")
if report['errors']:
    for error in report['errors'][:5]:
        print(f"  - {error}")

# Save
generator.save_dataset(dataset, 'output.json')
```

## Best Practices

1. **Use Seeds for Reproducibility**
   - Always document the seed used to generate a dataset
   - Use the same seed to regenerate identical datasets

2. **Validate Generated Data**
   - Always validate datasets before using in production
   - Check for data quality issues

3. **Version Your Schemas**
   - Keep schemas in version control
   - Update version field when schema changes

4. **Document Use Cases**
   - Specify what the dataset is used for
   - Include use case notes in schema metadata

5. **Size Appropriately**
   - Use small datasets for development (fast feedback)
   - Use medium for integration testing
   - Use large for performance/load testing

6. **Test Reproducibility**
   - Verify same seed produces identical results
   - Critical for benchmarking and comparisons

## Troubleshooting

### Issue: "Cannot generate unique value"
- Reduce the number of records
- Check unique field constraints
- Verify generator can produce enough unique values

### Issue: "Validation errors in generated data"
- Check generator configuration
- Review validation rules
- Verify data types match

### Issue: Memory usage with large datasets
- Generate in batches
- Process streaming if possible
- Use appropriate size for your use case

## Examples by Use Case

### Unit Testing
```bash
python generate.py generate --schema schemas/user-dataset.json --size small --seed 42
```

### Integration Testing
```bash
python generate.py generate --schema schemas/user-dataset.json --size medium --validate
```

### Performance Benchmarking
```bash
python generate.py generate --schema schemas/user-dataset.json --size large --seed 12345
```

### Data Pipeline Testing
```bash
python generate.py generate --schema schemas/product-dataset.json --size medium --seed 999
```
