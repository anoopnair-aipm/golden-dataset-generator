# Golden Dataset Generator

[![Python 3.6+](https://img.shields.io/badge/python-3.6+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests Passing](https://img.shields.io/badge/tests-20%2F20%20passing-brightgreen)](tests/)
[![Code Style: PEP 8](https://img.shields.io/badge/code%20style-pep8-blue.svg)](https://pep8.org/)

A **production-ready, language-agnostic framework** for creating benchmark and reference datasets in JSON format. Perfect for testing, benchmarking, and data pipeline validation.

## ✨ Features

- ✅ **Schema-driven generation** - Define data structures with validation rules
- ✅ **Configurable sizes** - Small (500), Medium (50K), Large (1M) records
- ✅ **Built-in validators** - Field and dataset-level validation with detailed error reporting
- ✅ **Reproducible output** - Seed-based generation for consistent results
- ✅ **11 Generator types** - UUID, email, names, integers, dates, choices, booleans, arrays
- ✅ **Zero dependencies** - Pure Python, JSON output
- ✅ **Extensible architecture** - Plugin system for custom generators
- ✅ **Industry best practices** - Complete documentation and guidelines

## 🚀 Quick Start

```bash
# Generate a small user dataset (500 records)
python3 generate.py generate --schema schemas/user-dataset.json --size small

# Validate the dataset
python3 generate.py validate --dataset datasets/small/data.json --schema schemas/user-dataset.json

# Generate with reproducible seed
python3 generate.py generate --schema schemas/user-dataset.json --seed 42

# List available sizes
python3 generate.py list-sizes
```

**Output**: `datasets/small/data.json` with metadata and 500 user records in JSON format

## 📦 What's Included

| Component | Details |
|-----------|---------|
| **Core Engine** | 1,100 lines of Python, 11 generator types |
| **Validators** | Field and dataset-level validation |
| **Schemas** | User (12 fields) and Product (13 fields) examples |
| **Tests** | 20 comprehensive tests, 100% passing |
| **Documentation** | 6 guides + architecture overview |
| **Examples** | Sample datasets and usage patterns |

## 📊 Dataset Sizes

| Size | Records | Use Case | Generation Time |
|------|---------|----------|-----------------|
| **small** | 500 | Development & unit tests | < 1 second |
| **medium** | 50,000 | Integration testing | 5-30 seconds |
| **large** | 1,000,000 | Performance benchmarking | 2-10 minutes |

## 🎯 Use Cases

✅ Unit and integration testing  
✅ API testing with realistic data  
✅ Database migration testing  
✅ Performance benchmarking  
✅ Data pipeline validation  
✅ System load testing  

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [**QUICKSTART.md**](QUICKSTART.md) | Get running in 5 minutes |
| [**COMMANDS.md**](COMMANDS.md) | Complete command reference |
| [**BEST_PRACTICES.md**](BEST_PRACTICES.md) | Industry guidelines (15 sections) |
| [**CONTRIBUTING.md**](CONTRIBUTING.md) | Extend with custom generators |
| [**PROJECT_STRUCTURE.md**](PROJECT_STRUCTURE.md) | Architecture overview |
| [**examples/USAGE.md**](examples/USAGE.md) | Detailed usage guide |

## 🏗️ Architecture

```
User Input (CLI)
    ↓
DatasetGenerator (Load schema, create generators)
    ↓
Field Generators (UUID, email, names, dates, etc.)
    ↓
Record Generation (Apply uniqueness constraints)
    ↓
Optional: DatasetValidator (Quality checks)
    ↓
JSON Output (datasets/ + metadata)
```

## 💻 Installation

**Requirements**: Python 3.6+ (tested on 3.13)

```bash
# Clone the repository
git clone https://github.com/anoopnair-aipm/golden-dataset-generator.git
cd golden-dataset-generator

# No installation needed! Just run:
python3 generate.py --help

# Optional: Install test dependencies
pip install pytest pytest-cov
python3 -m pytest tests/ -v
```

## 🔧 Creating Custom Datasets

1. Copy `schemas/user-dataset.json`
2. Define your fields and generators
3. Add validation rules
4. Generate:
   ```bash
   python3 generate.py generate --schema schemas/your-schema.json --validate
   ```

See [schemas/README.md](schemas/README.md) for detailed schema creation guide.

## 📋 Generator Types

```
Simple:  uuid, email, first_name, last_name

Configurable:
  • username (with prefix)
  • integer_range (min/max)
  • choice (values with optional weights)
  • datetime (date range)
  • datetime_derived (offset from another field)
  • boolean (with probability)
  • array (select from items)
```

## ✅ Validation Rules

**Field-Level**:
- Type checking (string, integer, boolean, array)
- String: min_length, max_length, pattern (regex), enum
- Integer: min, max
- DateTime: ISO 8601 format

**Dataset-Level** (Cross-Field):
- Temporal ordering (created_at < updated_at)
- Duplicate detection (no_duplicate_ids)
- Custom business rules

## 📈 Statistics

- **Code**: 1,100 lines (core logic)
- **Tests**: 20 tests, 100% passing
- **Documentation**: 2,500+ lines
- **Generator Types**: 11 built-in
- **Example Schemas**: 2 (user, product)
- **Files**: 26 total

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Creating custom field generators
- Adding custom validators
- Building new schemas
- Running tests

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙋 Support & Feedback

- **Issues**: [GitHub Issues](https://github.com/anoopnair-aipm/golden-dataset-generator/issues)
- **Documentation**: See the docs/ folder and markdown files
- **Quick Questions**: Check [QUICKSTART.md](QUICKSTART.md) or [COMMANDS.md](COMMANDS.md)

---

**Ready to get started?** → [Read QUICKSTART.md](QUICKSTART.md)

**Want the full picture?** → [Read PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)
