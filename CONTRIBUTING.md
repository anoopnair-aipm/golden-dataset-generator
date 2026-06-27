# Contributing - Extending the Golden Dataset Generator

This guide explains how to extend the framework with custom generators, validators, and schemas.

## Architecture Overview

```
┌─────────────────────────────────────────┐
│        generate.py (CLI Interface)      │
└──────────────┬──────────────────────────┘
               │
        ┌──────▼──────────┐
        │  DatasetGenerator│  Orchestrates generation
        └──────┬──────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───▼──┐  ┌───▼──┐   ┌───▼──────────┐
│Field │  │Field │   │  Schema      │
│Gen A │  │Gen B │   │  Definition  │
└──────┘  └──────┘   └──────────────┘
    │          │          │
    └──────────┼──────────┘
               │
    ┌──────────▼──────────┐
    │ DatasetValidator    │  Validates quality
    └─────────────────────┘
```

## Creating Custom Field Generators

### 1. Extend FieldGenerator Base Class

```python
from generators.base_generator import FieldGenerator

class CustomPhoneGenerator(FieldGenerator):
    """Generate realistic phone numbers."""
    
    def generate(self) -> str:
        area_code = random.randint(200, 999)
        exchange = random.randint(200, 999)
        line = random.randint(1000, 9999)
        return f"+1-{area_code}-{exchange}-{line}"
```

### 2. Register in DatasetGenerator

Edit `generators/data_generator.py`, in the `_create_field_generator` method:

```python
def _create_field_generator(self, field: Dict[str, Any]) -> FieldGenerator:
    """Create appropriate generator for a field."""
    generator_config = field.get("generator")
    
    if isinstance(generator_config, str):
        if generator_config == "phone":
            return CustomPhoneGenerator(self.seed)
    
    elif isinstance(generator_config, dict):
        gen_type = generator_config.get("type")
        
        if gen_type == "custom_phone":
            return CustomPhoneGenerator(self.seed)
```

### 3. Use in Schema

```json
{
  "name": "phone",
  "type": "string",
  "generator": "phone",
  "validation": {
    "pattern": "^\\+1-\\d{3}-\\d{3}-\\d{4}$"
  }
}
```

## Creating Custom Validators

### 1. Extend Validation Rules

Edit `generators/validators.py`, in the `_validate_cross_field_rules` method:

```python
def _validate_cross_field_rules(self, records: List[Dict[str, Any]]) -> List[str]:
    """Validate rules that span multiple fields."""
    errors = []
    quality_rules = self.schema.get("quality_rules", {}).get("rules", [])
    
    for rule in quality_rules:
        rule_name = rule.get("name")
        
        # Add custom rule
        if rule_name == "phone_format_consistency":
            for idx, record in enumerate(records):
                phone = record.get("phone")
                if phone and not re.match(r'^\+1-\d{3}-\d{3}-\d{4}$', phone):
                    errors.append(
                        f"Record {idx}: Invalid phone format '{phone}'"
                    )
```

### 2. Define in Schema

```json
{
  "quality_rules": {
    "rules": [
      {
        "name": "phone_format_consistency",
        "description": "Phone numbers must follow +1-XXX-XXX-XXXX format",
        "severity": "error"
      }
    ]
  }
}
```

## Creating Custom Schemas

### 1. Template

```json
{
  "metadata": {
    "name": "Your Dataset Name",
    "version": "1.0.0",
    "description": "Brief description",
    "created_by": "Your Name",
    "use_cases": [
      "Use case 1",
      "Use case 2"
    ]
  },
  "schema": {
    "entity_name": "entity_name",
    "primary_key": "id",
    "fields": [
      {
        "name": "field_name",
        "type": "string|integer|boolean|array",
        "description": "Field description",
        "required": true,
        "generator": "generator_type",
        "unique": false,
        "validation": {}
      }
    ]
  },
  "quality_rules": {
    "rules": []
  }
}
```

### 2. Best Practices for Schemas

- **Realistic Data**: Match production data patterns
- **Complete Documentation**: Every field needs a description
- **Proper Validation**: Define constraints for each field
- **Quality Rules**: Include cross-field validations
- **Versioning**: Increment version when schema changes

### 3. Test Your Schema

```bash
# Generate sample data
python3 generate.py generate --schema schemas/your-schema.json --size small

# Validate it
python3 generate.py validate --dataset datasets/small/data.json --schema schemas/your-schema.json

# Run programmatically
from generators import DatasetGenerator, DatasetValidator
import json

with open('schemas/your-schema.json') as f:
    schema = json.load(f)

gen = DatasetGenerator(schema, seed=42)
dataset = gen.generate_dataset(100)

validator = DatasetValidator(schema)
report = validator.generate_report(dataset)
print(f"Status: {report['status']}")
```

## Advanced: Adding Generator Types

### 1. Create New Generator Class

```python
class IPAddressGenerator(FieldGenerator):
    """Generate IPv4 addresses."""
    
    def generate(self) -> str:
        octets = [random.randint(0, 255) for _ in range(4)]
        return ".".join(map(str, octets))

class MacAddressGenerator(FieldGenerator):
    """Generate MAC addresses."""
    
    def generate(self) -> str:
        hex_digits = "0123456789abcdef"
        return ":".join(
            "".join(random.choices(hex_digits, k=2)) for _ in range(6)
        )

class URLGenerator(FieldGenerator):
    """Generate URLs."""
    
    DOMAINS = ["example.com", "test.io", "demo.org"]
    PATHS = ["api", "users", "products", "orders"]
    
    def generate(self) -> str:
        domain = random.choice(self.DOMAINS)
        path = random.choice(self.PATHS)
        return f"https://{domain}/{path}"
```

### 2. Register Generators

```python
# In _create_field_generator method
elif gen_type == "ip_address":
    return IPAddressGenerator(seed=self.seed)
elif gen_type == "mac_address":
    return MacAddressGenerator(seed=self.seed)
elif gen_type == "url":
    return URLGenerator(seed=self.seed)
```

### 3. Use in Schema

```json
{
  "name": "ip_address",
  "type": "string",
  "generator": {
    "type": "ip_address"
  },
  "validation": {
    "pattern": "^\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}$"
  }
}
```

## Advanced: Weighted Distributions

### Create Distribution-Based Generators

```python
class WeightedDistributionGenerator(FieldGenerator):
    """Generate values based on custom distribution."""
    
    def __init__(self, distribution: Dict[str, float], seed: Optional[int] = None):
        super().__init__(seed)
        self.values = list(distribution.keys())
        self.weights = list(distribution.values())
    
    def generate(self) -> str:
        return random.choices(self.values, weights=self.weights, k=1)[0]
```

### Use Case: Realistic Data Distribution

```json
{
  "name": "user_tier",
  "type": "string",
  "generator": {
    "type": "choice",
    "values": ["free", "premium", "enterprise"],
    "weights": [0.7, 0.25, 0.05]
  }
}
```

This produces:
- Free tier: 70% (most users)
- Premium: 25%
- Enterprise: 5%

## Testing Custom Implementations

### 1. Unit Tests

```python
# tests/test_custom_generators.py
import pytest
from generators.base_generator import CustomPhoneGenerator

class TestCustomGenerators:
    def test_phone_generator(self):
        """Test phone number generation."""
        gen = CustomPhoneGenerator(seed=42)
        phone = gen.generate()
        assert phone.startswith("+1-")
        assert len(phone) == 12  # +1-XXX-XXX-XXXX
        
    def test_phone_generator_reproducibility(self):
        """Test reproducibility with seed."""
        gen1 = CustomPhoneGenerator(seed=42)
        gen2 = CustomPhoneGenerator(seed=42)
        assert gen1.generate() == gen2.generate()
```

### 2. Integration Tests

```python
# Test with full schema
from generators import DatasetGenerator

def test_custom_schema():
    """Test custom schema generation."""
    schema = load_schema('schemas/custom-schema.json')
    gen = DatasetGenerator(schema, seed=42)
    dataset = gen.generate_dataset(100)
    
    assert len(dataset['data']) == 100
    # Verify data quality
    for record in dataset['data']:
        assert 'phone' in record
        assert record['phone'].startswith("+1-")
```

### 3. Run Tests

```bash
python3 -m pytest tests/ -v
```

## Documentation for Custom Generators

### Add Generator Documentation

```json
{
  "name": "phone",
  "type": "string",
  "description": "User phone number in E.164 format",
  "required": false,
  "generator": {
    "type": "phone",
    "format": "e164",
    "country_code": "+1"
  },
  "validation": {
    "pattern": "^\\+1-[0-9]{3}-[0-9]{3}-[0-9]{4}$",
    "description": "Must match E.164 format for US numbers"
  }
}
```

## Contributing Guidelines

1. **Test Your Code**
   - Write unit tests for new generators
   - Test with multiple seeds
   - Verify schema compatibility

2. **Document Everything**
   - Add docstrings to classes
   - Document generator parameters
   - Provide usage examples

3. **Maintain Backward Compatibility**
   - Don't break existing generator APIs
   - Add new generators instead of modifying old ones
   - Update version in schema if needed

4. **Follow Conventions**
   - Use existing naming patterns
   - Match code style (PEP 8)
   - Keep file organization consistent

## Example: End-to-End Custom Implementation

### 1. Create Generator
```python
# In generators/base_generator.py
class CreditCardGenerator(FieldGenerator):
    """Generate valid-looking credit card numbers (test cards only)."""
    
    def generate(self) -> str:
        # Test card pattern
        base = f"4532{random.randint(100000000, 999999999):09d}"
        return base[:16]
```

### 2. Register Generator
```python
# In generators/data_generator.py
if gen_type == "credit_card":
    return CreditCardGenerator(seed=self.seed)
```

### 3. Create Schema
```json
{
  "name": "payment-cards",
  "fields": [
    {
      "name": "card_number",
      "type": "string",
      "generator": {"type": "credit_card"},
      "validation": {"pattern": "^[0-9]{16}$"}
    }
  ]
}
```

### 4. Test
```bash
python3 generate.py generate --schema schemas/payment-cards.json --size small --validate
```

---

**Need help?** Check existing implementations in `generators/` for examples.
