# Changelog

All notable changes to the Golden Dataset Generator will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-06-27

### Added

#### Web Application
- Full browser-based UI built with Flask and vanilla HTML/CSS/JavaScript
- Schema selector dropdown with live field preview (field names shown as chips)
- Dataset size selector (Small / Medium / Large / Custom)
- Seed input for reproducible generation
- Validate toggle — runs full quality checks before download
- Generated data preview table (first 10 records)
- Dataset statistics panel (total records, fields per record, sample size)
- Validation results panel (VALID / INVALID with error list)
- Download JSON button — saves the complete dataset with metadata
- Responsive design — works on desktop, tablet, and mobile
- Loading indicators and graceful error handling

#### REST API (7 endpoints)
- `GET  /api/health` — Health check and schema count
- `GET  /api/schemas` — List all loaded schemas
- `GET  /api/schema/<id>` — Schema details and field list
- `GET  /api/sizes` — Available size options with descriptions
- `POST /api/generate` — Generate dataset (returns preview + dataset_id)
- `GET  /api/download/<id>` — Download full dataset as JSON
- CORS enabled for cross-origin API access

#### Documentation
- `WEB_GUIDE.md` — Complete web application usage guide
- `DEPLOYMENT.md` — 8 deployment options (Heroku, Railway, Docker, AWS, DigitalOcean, PythonAnywhere, Replit, Glitch)

### Fixed

#### Bug: Username length violations (~350 validation errors)
- **Root cause**: `UsernameGenerator` produced names up to 23 chars (e.g. `user_bright_phoenix_999`) but the schema enforced `max_length: 20`
- **Fix**: Added `username = username[:20]` truncation in `UsernameGenerator.generate()` to guarantee compliance with the schema constraint
- **Impact**: Eliminated all username-related validation errors across all dataset sizes

#### Bug: `updated_at` double timezone suffix (`+00:00Z`)
- **Root cause**: `DerivedDateTimeGenerator.generate()` called `datetime.isoformat()` on a timezone-aware object (which already appends `+00:00`) and then appended `"Z"`, resulting in `2023-08-31T19:32:21.760527+00:00Z`
- **Fix**: Strip timezone info before formatting — `new_dt.replace(tzinfo=None).isoformat() + "Z"` — producing the correct `2023-08-31T19:32:21.760527Z`
- **Impact**: All datetime fields now produce clean ISO 8601 format

#### Bug: SKU uniqueness failure on medium/large datasets
- **Root cause**: `DatasetGenerator` passed `seed=self.seed` to every field generator it created. Each generator's `__init__` called `random.seed()`, resetting the global random state. `DerivedDateTimeGenerator` was the worst offender — created fresh for every record — effectively rewinding the random sequence on every row. This caused UUID generators to produce the same values repeatedly, exhausting the 1000-attempt uniqueness retry limit.
- **Fix**: Seed is set exactly **once** in `DatasetGenerator.__init__`. All field generators created inside `DatasetGenerator` now receive `seed=None`, so they never reset the global random state.
- **Impact**: 50,000-record Product Catalog now generates in < 1 second with 50,000 unique SKUs and zero validation errors (previously crashed with uniqueness error)

### Changed
- `app.py` default port changed from 5000 to 5001 to avoid conflict with macOS AirPlay Receiver

---

## [1.0.0] - 2024-01-15

### Added

#### Core Framework
- Schema-driven dataset generation system
- Command-line interface with 3 main commands:
  - `generate` - Create datasets from schemas
  - `validate` - Validate existing datasets
  - `list-sizes` - Display available sizes
- Deterministic, seed-based generation for reproducibility
- Dataset metadata tracking (schema version, generation time, seed used)

#### Field Generators (11 types)
- `uuid` - UUID v4 identifiers
- `email` - Email addresses with realistic domains
- `first_name` - First names from curated list
- `last_name` - Last names from curated list
- `username` - Customizable usernames with prefix
- `integer_range` - Integers within min/max bounds
- `choice` - Selection from list of values with optional weights
- `datetime` - Timestamps within configurable date range
- `datetime_derived` - Timestamps derived from other fields with offset
- `boolean` - True/false with configurable probability
- `array` - Arrays with configurable items and count

#### Validation Framework
- Field-level validation:
  - Type checking (string, integer, boolean, array)
  - String constraints (min/max length, regex pattern, enum)
  - Integer constraints (min/max values)
  - DateTime format validation
- Dataset-level validation:
  - Cross-field constraint checking
  - Temporal ordering validation (created_at < updated_at)
  - Duplicate ID detection
  - Comprehensive error reporting with detailed messages

#### Dataset Sizes
- **Small**: 500 records (development/testing)
- **Medium**: 50,000 records (integration testing)
- **Large**: 1,000,000 records (performance benchmarking)
- Customizable record counts via CLI

#### Example Schemas
- **User Dataset** (12 fields):
  - id, username, email, first_name, last_name, age, country
  - status, created_at, updated_at, verified, tags
  - Includes weighted status distribution, realistic data patterns
  
- **Product Dataset** (13 fields):
  - sku, name, category, price, cost, description
  - stock_quantity, reorder_level, rating, reviews_count
  - is_active, created_at, updated_at
  - E-commerce focused with pricing constraints

#### Configuration
- Configurable size definitions (config/sizes.json)
- Generation parameters (seed, random behavior, batch size)
- Output formatting options (JSON pretty-print)

#### Documentation (6 comprehensive guides)
- **README.md** - Project overview, features, quick start
- **QUICKSTART.md** - 5-minute getting started guide
- **COMMANDS.md** - Complete command reference with examples
- **BEST_PRACTICES.md** - 15 sections of industry guidelines
  - Schema design principles
  - Data quality guidelines
  - Reproducibility strategies
  - Size selection guidelines
  - Generator patterns
  - Storage and distribution
  - Performance considerations
  - Privacy and security
  - Integration examples
  
- **CONTRIBUTING.md** - How to extend the framework
  - Creating custom generators
  - Adding custom validators
  - Building new schemas
  - Testing custom implementations
  
- **PROJECT_STRUCTURE.md** - Complete architecture overview
  - Directory layout
  - File descriptions
  - Data flow diagrams
  - Integration points

- **Additional Files**:
  - SUMMARY.md - Implementation summary
  - CODE_OF_CONDUCT.md - Community guidelines
  - CHANGELOG.md - This file
  - schemas/README.md - Schema creation guide
  - examples/USAGE.md - Detailed usage examples

#### Testing
- 20 comprehensive tests (100% passing)
- Unit tests for field generators
- Integration tests for dataset generation
- Validation tests (field and dataset level)
- Reproducibility verification
- Uniqueness constraint validation

#### Examples
- Sample generated user dataset (sample-users.json)
- Detailed usage guide (examples/USAGE.md)
- Database import examples (PostgreSQL, MongoDB, CSV)
- Language-specific usage (Python, JavaScript)

### Features

- ✅ Language-agnostic (pure Python, JSON output)
- ✅ Zero external dependencies (core functionality)
- ✅ Reproducible with seeds
- ✅ Scalable (500 to 1M+ records)
- ✅ Extensible architecture (custom generators)
- ✅ Comprehensive validation
- ✅ Production-ready code quality
- ✅ Extensive documentation
- ✅ Full test coverage

### Verified Functionality

- ✓ Dataset generation from schemas
- ✓ Data validation with error reporting
- ✓ Reproducible generation with seeds
- ✓ Uniqueness constraint enforcement
- ✓ Cross-field validation rules
- ✓ Multiple dataset sizes
- ✓ JSON output with metadata
- ✓ CLI argument parsing
- ✓ Sample schema generation
- ✓ All 20 tests passing

## Future Roadmap

### Version 1.1 (Planned)
- [ ] Additional generator types (IP addresses, URLs, phone numbers)
- [ ] CSV/Parquet export formats
- [ ] Schema versioning system
- [ ] Batch generation API
- [ ] Performance metrics and profiling
- [ ] Database direct export (PostgreSQL, MongoDB)

### Version 1.2 (Planned)
- [ ] Hierarchical/nested data generation
- [ ] Time-series data support
- [ ] Graph/relationship data generation
- [ ] Real-time data generation streaming
- [ ] Web UI for schema creation
- [ ] Docker containerization

### Version 2.0 (Future)
- [ ] Distributed generation for massive datasets
- [ ] Machine learning integration (realistic distributions)
- [ ] Real data privacy-preserving anonymization
- [ ] Schema composition and inheritance
- [ ] Plugin system for external generators
- [ ] Multi-language support (Node.js, Go, etc.)

## Notes

- This is the initial stable release
- All core functionality is implemented and tested
- Documentation is comprehensive and complete
- Framework is ready for production use
- Community feedback is welcome for improvements

---

For more details, see the individual documentation files in the repository.
