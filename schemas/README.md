# Schema Definitions

This directory contains JSON schema files that define the structure and generation rules for datasets.

## Schema Structure

Each schema file should follow this structure:

```json
{
  "metadata": {
    "name": "Display name",
    "version": "1.0.0",
    "description": "Description of the dataset",
    "created_by": "creator name",
    "use_cases": ["use case 1", "use case 2"]
  },
  "schema": {
    "entity_name": "entity_name",
    "primary_key": "field_name",
    "fields": [/* field definitions */]
  },
  "quality_rules": {
    "rules": [/* validation rules */]
  }
}
```

## Field Definition

Each field in the schema should include:

```json
{
  "name": "field_name",
  "type": "string|integer|boolean|array",
  "description": "Field description",
  "required": true|false,
  "generator": "generator_config",
  "unique": true|false,
  "validation": {
    /* validation rules */
  }
}
```

## Generator Types

### Simple Generators

- `uuid` - UUID v4
- `email` - Email address
- `first_name` - First name
- `last_name` - Last name

### Complex Generators

#### Username
```json
{
  "type": "username",
  "prefix": "user_"
}
```

#### Integer Range
```json
{
  "type": "integer_range",
  "min": 0,
  "max": 100
}
```

#### Choice
```json
{
  "type": "choice",
  "values": ["value1", "value2", "value3"],
  "weights": [0.6, 0.3, 0.1]  // Optional, for weighted selection
}
```

#### DateTime
```json
{
  "type": "datetime",
  "start_date": "2020-01-01",
  "end_date": "2025-12-31",
  "format": "iso"  // iso or custom format
}
```

#### Derived DateTime
```json
{
  "type": "datetime_derived",
  "base_field": "created_at",
  "offset_days_min": 0,
  "offset_days_max": 365,
  "format": "iso"
}
```

#### Boolean
```json
{
  "type": "boolean",
  "true_probability": 0.7
}
```

#### Array
```json
{
  "type": "array",
  "items": ["item1", "item2", "item3"],
  "min_items": 0,
  "max_items": 5
}
```

## Validation Rules

### String Validation
- `min_length` - Minimum string length
- `max_length` - Maximum string length
- `pattern` - Regex pattern
- `enum` - List of allowed values

### Number Validation
- `min` - Minimum value
- `max` - Maximum value

### Format Validation
- `format` - Format type (e.g., "date-time", "email")

## Quality Rules

Define dataset-level validation rules:

```json
{
  "name": "rule_name",
  "description": "Rule description",
  "severity": "error|warning"
}
```

Supported rules:
- `created_before_updated` - Validates created_at is before updated_at
- `no_duplicate_ids` - Ensures all IDs are unique
- Custom rules can be added as needed

## Examples

See `user-dataset.json` and `product-dataset.json` for complete examples.

## Creating Custom Schemas

1. Copy an existing schema as a template
2. Update metadata
3. Define your entity fields
4. Configure generators for each field
5. Add validation rules
6. Test with a small dataset

```bash
python generate.py --schema schemas/your-schema.json --size small --validate
```
