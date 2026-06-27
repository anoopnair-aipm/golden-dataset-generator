# Golden Dataset Generator - Quick Start

Get up and running with the golden dataset generator in 5 minutes.

## Installation

```bash
# No external dependencies required! The core generator runs with Python 3.6+
# Optional: Install pytest for running tests
pip install pytest pytest-cov
```

## 1. Generate Your First Dataset

```bash
python3 generate.py generate --schema schemas/user-dataset.json --size small
```

✅ Output: `datasets/small/data.json` (500 user records)

## 2. Validate the Dataset

```bash
python3 generate.py validate --dataset datasets/small/data.json --schema schemas/user-dataset.json
```

✅ Should show: `Validation Status: VALID`

## 3. View Generated Data

```bash
cat datasets/small/data.json | python3 -m json.tool | head -50
```

## Common Commands

### Generate Different Sizes

```bash
# Small: 500 records (for development)
python3 generate.py generate --schema schemas/user-dataset.json --size small

# Medium: 50,000 records (for integration testing)
python3 generate.py generate --schema schemas/user-dataset.json --size medium

# Large: 1,000,000 records (for performance testing)
python3 generate.py generate --schema schemas/user-dataset.json --size large
```

### Custom Record Count

```bash
python3 generate.py generate --schema schemas/user-dataset.json --size small --count 100
```

### Reproducible Datasets

```bash
# Generate with seed 999
python3 generate.py generate --schema schemas/user-dataset.json --size small --seed 999

# Generate exact same dataset again
python3 generate.py generate --schema schemas/user-dataset.json --size small --seed 999
```

### Save to Custom Location

```bash
python3 generate.py generate --schema schemas/user-dataset.json --size small --output my-users.json
```

## Available Schemas

### User Dataset
```bash
python3 generate.py generate --schema schemas/user-dataset.json --size small
```
- 12 fields: id, username, email, first_name, last_name, age, country, status, created_at, updated_at, verified, tags
- Perfect for: Authentication testing, user management systems

### Product Dataset
```bash
python3 generate.py generate --schema schemas/product-dataset.json --size small
```
- 13 fields: sku, name, category, price, cost, description, stock_quantity, reorder_level, rating, reviews_count, is_active, created_at, updated_at
- Perfect for: E-commerce testing, inventory management

## Using Generated Data

### In Python

```python
import json

# Load dataset
with open('datasets/small/data.json', 'r') as f:
    dataset = json.load(f)

# Access records
for record in dataset['data']:
    print(record['email'])

# Access metadata
print(f"Generated: {dataset['metadata']['generated_at']}")
print(f"Records: {dataset['metadata']['record_count']}")
```

### In JavaScript

```javascript
const fs = require('fs');
const dataset = JSON.parse(fs.readFileSync('datasets/small/data.json', 'utf8'));

dataset.data.forEach(record => console.log(record.email));
```

### Load into Database

#### PostgreSQL
```bash
# Create table first, then load
python3 -c "
import json
with open('datasets/small/data.json') as f:
    data = json.load(f)
for record in data['data']:
    print(\"INSERT INTO users VALUES (...)\")
" | psql -d mydb
```

#### MongoDB
```bash
# Convert JSON array format for mongoimport
python3 -c "
import json
with open('datasets/small/data.json') as f:
    data = json.load(f)
with open('users.jsonl', 'w') as out:
    for record in data['data']:
        out.write(json.dumps(record) + '\n')
"

mongoimport --db mydb --collection users --file users.jsonl
```

## Testing Your Setup

```bash
# Run all tests
python3 -m pytest tests/ -v

# Quick smoke test
python3 generate.py generate --schema schemas/user-dataset.json --size small --count 10 --validate
```

## Next Steps

1. **Explore Schemas** - Look at `schemas/user-dataset.json` and `schemas/product-dataset.json`
2. **Create Custom Schema** - Copy an existing schema and modify for your needs
3. **Read Best Practices** - See `BEST_PRACTICES.md` for industry guidelines
4. **Full Documentation** - Check `examples/USAGE.md` for advanced usage

## Common Questions

### Q: Can I create a custom schema?
A: Yes! Copy `schemas/user-dataset.json`, modify fields and generators, then use it:
```bash
python3 generate.py generate --schema schemas/my-custom-schema.json --size small
```

### Q: How do I ensure reproducible datasets?
A: Use the `--seed` flag:
```bash
python3 generate.py generate --schema schemas/user-dataset.json --size small --seed 42
```

### Q: Can I use this language-agnostic?
A: Yes! The core is pure Python, but output is JSON which every language can read. Only the CLI uses Python.

### Q: What about very large datasets?
A: Use `--size large` with `--count` to adjust. For truly massive datasets (100M+), generate in batches.

### Q: How do I modify generated data after creation?
A: Edit the JSON file directly, or write Python/JavaScript to transform it:
```python
import json

with open('datasets/small/data.json') as f:
    data = json.load(f)

# Modify records
for record in data['data']:
    record['email'] = record['email'].lower()

with open('datasets/small/data.json', 'w') as f:
    json.dump(data, f)
```

## Troubleshooting

### "Cannot generate unique value"
- Reduce record count
- Check schema unique constraints
- Verify generator produces enough unique values

### "Validation errors"
- Run with `--validate` flag to see errors
- Check field definitions match actual data
- Review validation rules in schema

### "Memory issues with large datasets"
- Use smaller size
- Generate in batches
- Process streaming if possible

## Support & Feedback

- Check `examples/USAGE.md` for detailed usage guide
- Read `BEST_PRACTICES.md` for comprehensive guidelines
- Review test files in `tests/` for code examples
- Examine schemas in `schemas/` for inspiration

## What's Included

```
goldenDataSet/
├── generate.py              # CLI tool
├── generators/              # Core generation engine
├── schemas/                 # Example schemas
├── tests/                   # Test suite (20 tests, all passing)
├── examples/                # Usage examples
├── config/                  # Configuration files
├── BEST_PRACTICES.md        # Industry best practices
├── README.md                # Full documentation
└── QUICKSTART.md            # This file
```

---

**Ready?** Start with: `python3 generate.py generate --schema schemas/user-dataset.json --size small`
