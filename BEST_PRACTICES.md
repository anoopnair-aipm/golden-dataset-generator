# Golden Dataset Generation - Best Practices

This guide outlines industry best practices for creating and managing golden datasets.

## 1. Schema Design

### Principles
- **Realism**: Generated data should mirror production data patterns
- **Completeness**: Include all fields that users/systems expect
- **Explicitness**: Document all generation rules and constraints
- **Flexibility**: Support different use cases with configuration

### Checklist
- [ ] Schema has clear metadata (name, version, description)
- [ ] All required fields are marked as required
- [ ] Primary key is explicitly defined
- [ ] Unique constraints are specified
- [ ] Field descriptions are detailed and clear
- [ ] Generators match realistic data patterns
- [ ] Validation rules cover edge cases

## 2. Data Quality

### Validation Rules
- Implement schema-level validation
- Define cross-field constraints (e.g., created_at < updated_at)
- Include enum constraints for categorical fields
- Validate data types and ranges

### Quality Metrics
- Run validation on all generated datasets
- Track validation error rates
- Document acceptable error thresholds
- Fix quality issues before use

### Data Distribution
- Use weighted distributions for categorical fields
- Match real-world frequency patterns
- Avoid uniform distributions unless appropriate
- Document distribution decisions

Example:
```json
{
  "type": "choice",
  "values": ["active", "inactive", "suspended"],
  "weights": [0.8, 0.15, 0.05]
}
```

## 3. Reproducibility

### Seeding Strategy
- **Always use seeds** for non-one-time generation
- **Document seeds** in dataset metadata
- **Use consistent seeds** across test runs
- **Rotate seeds** to test different data samples

### Versioning
```json
{
  "metadata": {
    "schema_version": "1.0.0",
    "generator_seed": 12345,
    "generated_at": "2024-01-15T10:30:00Z"
  }
}
```

### Audit Trail
- Record who generated the dataset
- Track generation parameters
- Store schema version used
- Keep generation history

## 4. Size Selection

### Development
- **Size**: Small (500-1,000 records)
- **Purpose**: Fast feedback, quick testing
- **Seed**: Use consistent seed for stability
- **Validation**: Optional

### Integration Testing
- **Size**: Medium (10,000-50,000 records)
- **Purpose**: Test realistic scenarios
- **Seed**: Use fixed seed for reproducible tests
- **Validation**: Required

### Performance/Benchmarking
- **Size**: Large (1,000,000+ records)
- **Purpose**: Load testing, performance profiling
- **Seed**: Use fixed seed for comparison
- **Validation**: Sample validation

## 5. Schema Maintenance

### Version Control
```json
{
  "metadata": {
    "version": "1.0.0",
    "changelog": [
      {
        "version": "1.0.0",
        "date": "2024-01-01",
        "changes": "Initial version"
      }
    ]
  }
}
```

### Backward Compatibility
- Major version for breaking changes
- Minor version for new fields
- Patch version for generator fixes
- Document migration path

### Schema Evolution
- Add new fields with required=false
- Deprecate old fields before removal
- Provide migration scripts
- Test with multiple schema versions

## 6. Generator Best Practices

### Field Generation

#### Unique Fields
```json
{
  "name": "id",
  "type": "string",
  "unique": true,
  "generator": "uuid"
}
```

#### Realistic Data
```json
{
  "name": "email",
  "generator": "email",
  "validation": {
    "pattern": "^[^@]+@[^@]+\\.[^@]+$"
  }
}
```

#### Derived Fields
```json
{
  "name": "updated_at",
  "type": "string",
  "generator": {
    "type": "datetime_derived",
    "base_field": "created_at",
    "offset_days_min": 0,
    "offset_days_max": 730
  }
}
```

### Distribution Patterns

#### Realistic Status Distribution
```json
{
  "name": "status",
  "generator": {
    "type": "choice",
    "values": ["active", "inactive", "suspended", "deleted"],
    "weights": [0.8, 0.1, 0.05, 0.05]
  }
}
```

#### Age Distribution (Bell Curve Approximation)
```json
{
  "name": "age",
  "generator": {
    "type": "integer_range",
    "min": 18,
    "max": 80
  }
}
```

## 7. Documentation

### Schema Documentation
```json
{
  "metadata": {
    "name": "User Dataset",
    "description": "Production user accounts for testing",
    "use_cases": [
      "Authentication system testing",
      "User profile UI validation",
      "Reporting system benchmarking"
    ]
  }
}
```

### Field Documentation
```json
{
  "name": "verified_at",
  "type": "string",
  "description": "Email verification timestamp (ISO 8601). Null if email not verified.",
  "required": false
}
```

### README Guidelines
- Purpose of the dataset
- Recommended sizes for each use case
- Known limitations
- Example queries
- Related datasets

## 8. Storage and Distribution

### Organization
```
datasets/
├── small/
│   ├── users.json
│   └── products.json
├── medium/
│   ├── users.json
│   └── products.json
└── large/
    ├── users.json
    └── products.json
```

### Naming Convention
- Use meaningful names
- Include schema name
- Include size in path
- Use .json extension

### Git Management
```bash
# Commit schema definitions
git add schemas/

# Don't commit large datasets
echo "datasets/*.json" >> .gitignore

# Document generation process
git add examples/USAGE.md
```

### Dataset Sharing
- Document generation command
- Share schema and seed
- Include metadata
- Provide validation report

## 9. Performance Considerations

### Generation Time
- Small: < 1 second
- Medium: 5-30 seconds
- Large: 2-10 minutes
- Profile and optimize slow generators

### Memory Usage
- Monitor RAM during generation
- Process in batches if needed
- Stream output for very large datasets
- Use generators efficiently

### Storage
- JSON: Human-readable, larger file size
- JSONL: One record per line, streamable
- CSV: Tabular format, smaller size
- Consider compression for storage

## 10. Quality Assurance

### Pre-Release Checklist
- [ ] Schema is validated
- [ ] All generators work correctly
- [ ] Validation rules are comprehensive
- [ ] Generated data passes validation
- [ ] Documentation is complete
- [ ] Reproducibility verified
- [ ] Performance tested
- [ ] Edge cases covered

### Continuous Validation
```bash
# Regularly validate generated datasets
python generate.py generate --schema schemas/users.json --size small --validate

# Compare with previous versions
python generate.py validate --dataset datasets/small/users.json --schema schemas/users.json
```

### Testing Against Real Data
- Sample real production data (with privacy controls)
- Compare distributions
- Verify realistic relationships
- Update generators based on findings

## 11. Privacy and Security

### Data Sensitivity
- Don't include real PII in examples
- Use realistic but synthetic data
- Document any sensitive patterns
- Follow data minimization principle

### Access Control
- Version control for schemas
- Limit access to large datasets
- Encrypt sensitive datasets
- Audit access logs

## 12. Common Patterns

### User Dataset
```bash
python generate.py generate --schema schemas/user-dataset.json --size medium --validate
```

### Product Catalog
```bash
python generate.py generate --schema schemas/product-dataset.json --size large
```

### Time-Series Data
- Use `datetime_derived` for temporal sequences
- Ensure chronological consistency
- Validate ordering constraints

### Hierarchical Data
- Use foreign key references
- Maintain referential integrity
- Document relationships

## 13. Troubleshooting

### Issue: Slow Generation
- Profile generator code
- Reduce complex field generators
- Use batch processing
- Consider parallel generation

### Issue: Memory Exhaustion
- Reduce batch size
- Stream output
- Generate in parts
- Process separately

### Issue: Data Doesn't Match Reality
- Compare with real data samples
- Update weights/distributions
- Add new generator types
- Document differences

### Issue: Validation Failures
- Check field definitions
- Verify generators
- Update validation rules
- Fix schema conflicts

## 14. Integration Examples

### Unit Test Setup
```python
from generators import DatasetGenerator
import json

schema = json.load(open('schemas/user-dataset.json'))
gen = DatasetGenerator(schema, seed=42)
test_data = gen.generate_dataset(10)
```

### Database Seeding
```bash
# Generate and load into PostgreSQL
python generate.py generate --schema schemas/user-dataset.json --size medium \
  --output /tmp/users.json \
  && cat /tmp/users.json | jq -r '.data[] | [.id, .email] | @csv' > /tmp/users.csv \
  && psql -c "\\COPY users FROM /tmp/users.csv"
```

### API Testing
```bash
# Generate, then use with API test framework
python generate.py generate --schema schemas/user-dataset.json --size small --seed 123
# Use datasets/small/data.json in test fixtures
```

## 15. Metrics and Monitoring

### Generation Metrics
- Records generated per second
- Memory usage during generation
- Validation pass rate
- Unique value success rate

### Quality Metrics
- Validation error rate
- Field coverage (% of records with field)
- Data distribution accuracy
- Schema compliance

### Usage Metrics
- Which schemas are used most
- Popular size configurations
- Seeds used
- Integration points
