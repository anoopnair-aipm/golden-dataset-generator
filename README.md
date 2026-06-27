# Golden Dataset Generator

[![Python 3.6+](https://img.shields.io/badge/python-3.6+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests Passing](https://img.shields.io/badge/tests-20%2F20%20passing-brightgreen)](tests/)
[![Flask](https://img.shields.io/badge/web%20app-Flask-lightgrey.svg)](https://flask.palletsprojects.com/)
[![Code Style: PEP 8](https://img.shields.io/badge/code%20style-pep8-blue.svg)](https://pep8.org/)

A **production-ready, language-agnostic framework** for creating benchmark and reference datasets in JSON format. Available as both a **web application** (browser-based, no code needed) and a **command-line tool**.

## ✨ Features

- ✅ **Web UI** — Generate datasets from any browser, no coding required
- ✅ **REST API** — 7 endpoints for programmatic integration
- ✅ **Schema-driven generation** — Define data structures with validation rules
- ✅ **Configurable sizes** — Small (500), Medium (50K), Large (1M) records
- ✅ **Built-in validators** — Field and dataset-level validation with detailed reporting
- ✅ **Reproducible output** — Seed-based generation for consistent results across teams
- ✅ **11 Generator types** — UUID, email, names, integers, dates, choices, booleans, arrays
- ✅ **Zero collisions** — Unique-field enforcement works correctly at all dataset sizes
- ✅ **Extensible architecture** — Add custom schemas and generators easily
- ✅ **Industry best practices** — Complete documentation, tests, and guidelines

---

## 🌐 Web Application (Recommended)

The easiest way to use this tool — point any browser at the local server.

### Start the web app

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
python3 app.py

# Open in browser
open http://localhost:5001
```

### Web UI walkthrough

| Step | Action |
|------|--------|
| **1. Schema** | Pick a dataset type (User or Product Catalog) |
| **2. Size** | Choose Small / Medium / Large or enter a custom count |
| **3. Seed** | Set a seed number for reproducible results (same seed = same data) |
| **4. Validate** | Leave checked to run automatic quality checks on every generated field |
| **5. Generate** | Click Generate — results appear instantly with a preview table |
| **6. Download** | Click Download JSON to save the full dataset |

### REST API endpoints

```
GET  /api/health               Health check
GET  /api/schemas              List available schemas
GET  /api/schema/<id>          Get schema details and field list
GET  /api/sizes                Get size options with descriptions
POST /api/generate             Generate a dataset
GET  /api/download/<id>        Download a previously generated dataset
```

**Example API call:**

```bash
curl -X POST http://localhost:5001/api/generate \
  -H "Content-Type: application/json" \
  -d '{"schema_id": "user", "size": "small", "seed": 12345, "validate": true}'
```

---

## 💻 Command-Line Interface

```bash
# Generate a small user dataset (500 records)
python3 generate.py generate --schema schemas/user-dataset.json --size small

# Generate with reproducible seed
python3 generate.py generate --schema schemas/user-dataset.json --seed 42

# Validate an existing dataset
python3 generate.py validate --dataset datasets/small/data.json --schema schemas/user-dataset.json

# List available sizes
python3 generate.py list-sizes
```

**Output**: `datasets/small/data.json` with metadata and records in JSON format.

---

## 📦 What's Included

| Component | Details |
|-----------|---------|
| **Web Application** | Flask server + responsive single-page UI |
| **REST API** | 7 endpoints, JSON responses |
| **Core Engine** | 1,100+ lines of Python, 11 generator types |
| **Validators** | Field-level and cross-field dataset validation |
| **Schemas** | User (12 fields) and Product Catalog (13 fields) |
| **Tests** | 20 comprehensive tests, 100% passing |
| **Documentation** | 8 guides covering setup, deployment, and best practices |

---

## 📊 Dataset Sizes

| Size | Records | Generation Time | Best For |
|------|---------|-----------------|----------|
| **small** | 500 | < 1 second | Development, unit tests, UI demos |
| **medium** | 50,000 | < 1 second | Integration testing |
| **large** | 1,000,000 | 2–10 minutes | Performance & load testing |
| **custom** | Any number | Varies | Specific test requirements |

---

## 🎯 Use Cases

✅ Unit and integration testing
✅ API testing with realistic data
✅ Database migration validation
✅ Performance and load benchmarking
✅ Data pipeline validation
✅ CI/CD pipelines with reproducible test data
✅ Demos and prototypes (no real customer data needed)

---

## 🏗️ Architecture

```
Browser / API Client
        ↓
  Flask Web Server (app.py)
        ↓
DatasetGenerator (Load schema → create field generators)
        ↓
Field Generators (UUID, email, username, datetime, choice, etc.)
        ↓
Record Generation (Uniqueness constraints, optional field handling)
        ↓
DatasetValidator (Field checks + cross-field rules)
        ↓
JSON Response (preview + dataset_id) → Download endpoint
```

---

## 💻 Installation

**Requirements**: Python 3.6+ (tested on 3.13), Flask

```bash
# Clone the repository
git clone https://github.com/anoopnair-aipm/golden-dataset-generator.git
cd golden-dataset-generator

# Install dependencies (for web app)
pip install -r requirements.txt

# Run web app
python3 app.py

# Or use CLI directly (no install needed)
python3 generate.py --help

# Run tests
python3 -m pytest tests/ -v
```

---

## 📋 Generator Types

```
Simple:       uuid, email, first_name, last_name

Configurable:
  username         — with configurable prefix
  integer_range    — min/max bounds
  choice           — list of values with optional weighted distribution
  datetime         — random timestamp within a date range
  datetime_derived — timestamp offset from another field (e.g. updated_at after created_at)
  boolean          — true/false with configurable probability
  array            — N items sampled from a list
```

---

## ✅ Validation Rules

**Field-Level:**
- Type checking (string, integer, boolean, array)
- String: min_length, max_length, regex pattern, enum
- Integer: min, max
- DateTime: ISO 8601 format (clean `Z` suffix)

**Dataset-Level (Cross-Field):**
- Temporal ordering — `created_at` is always before `updated_at`
- Duplicate detection — `no_duplicate_ids`, `no_duplicate_skus`
- Custom business rules (e.g. `price > cost`)

---

## 🔧 Creating Custom Schemas

1. Copy an existing schema from `schemas/`
2. Define your fields, generators, and validation rules
3. Restart the Flask app — your schema appears in the dropdown automatically
4. Or use the CLI:
   ```bash
   python3 generate.py generate --schema schemas/your-schema.json --validate
   ```

See [schemas/README.md](schemas/README.md) for the full schema creation guide.

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [**WEB_GUIDE.md**](WEB_GUIDE.md) | Complete web application guide |
| [**DEPLOYMENT.md**](DEPLOYMENT.md) | Deploy to Heroku, Railway, Docker, AWS, and more |
| [**QUICKSTART.md**](QUICKSTART.md) | Get running in 5 minutes |
| [**COMMANDS.md**](COMMANDS.md) | Complete CLI command reference |
| [**BEST_PRACTICES.md**](BEST_PRACTICES.md) | Industry guidelines (15 sections) |
| [**CONTRIBUTING.md**](CONTRIBUTING.md) | Extend with custom generators and validators |
| [**PROJECT_STRUCTURE.md**](PROJECT_STRUCTURE.md) | Architecture and directory layout |
| [**CHANGELOG.md**](CHANGELOG.md) | Version history and release notes |

---

## 📈 Stats

- **Code**: 1,100+ lines (core logic)
- **Tests**: 20 tests, 100% passing
- **Documentation**: 3,000+ lines across 8 guides
- **Generator Types**: 11 built-in
- **Example Schemas**: 2 (User, Product Catalog)
- **API Endpoints**: 7
- **Deployment Options**: 8 (Heroku, Railway, Docker, AWS, DigitalOcean, and more)

---

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Creating custom field generators
- Adding custom validators
- Building new schemas
- Running the test suite

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙋 Support & Feedback

- **Issues**: [GitHub Issues](https://github.com/anoopnair-aipm/golden-dataset-generator/issues)
- **Web app guide**: [WEB_GUIDE.md](WEB_GUIDE.md)
- **Deployment help**: [DEPLOYMENT.md](DEPLOYMENT.md)
- **Quick questions**: [QUICKSTART.md](QUICKSTART.md)

---

**New here?** → Start the web app: `python3 app.py` then open http://localhost:5001

**Prefer the terminal?** → `python3 generate.py --help`

**Want to deploy?** → [Read DEPLOYMENT.md](DEPLOYMENT.md)
