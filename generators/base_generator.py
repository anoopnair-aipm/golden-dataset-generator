import random
import string
from datetime import datetime, timedelta
from typing import Any, List, Dict, Optional
from abc import ABC, abstractmethod
import uuid
import re


class FieldGenerator(ABC):
    """Base class for field value generators."""

    def __init__(self, seed: Optional[int] = None):
        self.seed = seed
        if seed is not None:
            random.seed(seed)

    @abstractmethod
    def generate(self) -> Any:
        """Generate a field value."""
        pass


class UUIDGenerator(FieldGenerator):
    """Generate UUID values (deterministic with seed)."""

    def generate(self) -> str:
        # Generate deterministic UUID-like strings using random
        random_bytes = "".join(random.choices("0123456789abcdef", k=36))
        return f"{random_bytes[:8]}-{random_bytes[8:12]}-{random_bytes[12:16]}-{random_bytes[16:20]}-{random_bytes[20:32]}"


class UsernameGenerator(FieldGenerator):
    """Generate realistic usernames."""

    ADJECTIVES = [
        "bright",
        "quick",
        "swift",
        "clever",
        "happy",
        "sunny",
        "cool",
        "smart",
        "strong",
        "brave",
    ]
    NOUNS = [
        "tiger",
        "eagle",
        "phoenix",
        "dragon",
        "lion",
        "wolf",
        "bear",
        "falcon",
        "shark",
        "panda",
    ]

    def __init__(self, prefix: str = "", seed: Optional[int] = None):
        super().__init__(seed)
        self.prefix = prefix
        self.counter = 0

    def generate(self) -> str:
        adj = random.choice(self.ADJECTIVES)
        noun = random.choice(self.NOUNS)
        num = random.randint(0, 999)
        username = f"{self.prefix}{adj}_{noun}_{num}".lower()
        # Enforce max_length of 20 to match schema validation constraint
        username = username[:20]
        self.counter += 1
        return username


class EmailGenerator(FieldGenerator):
    """Generate email addresses."""

    DOMAINS = [
        "gmail.com",
        "yahoo.com",
        "outlook.com",
        "example.com",
        "test.com",
        "domain.io",
        "company.org",
    ]

    def __init__(self, seed: Optional[int] = None):
        super().__init__(seed)
        self.counter = 0

    def generate(self) -> str:
        username = "user_" + "".join(
            random.choices(string.ascii_lowercase + string.digits, k=8)
        )
        domain = random.choice(self.DOMAINS)
        self.counter += 1
        return f"{username}{self.counter}@{domain}"


class FirstNameGenerator(FieldGenerator):
    """Generate first names."""

    FIRST_NAMES = [
        "James",
        "Mary",
        "Robert",
        "Patricia",
        "Michael",
        "Jennifer",
        "William",
        "Linda",
        "David",
        "Barbara",
        "Richard",
        "Elizabeth",
        "Joseph",
        "Susan",
        "Thomas",
        "Jessica",
        "Charles",
        "Sarah",
        "Christopher",
        "Karen",
        "Daniel",
        "Nancy",
        "Matthew",
        "Lisa",
        "Anthony",
        "Betty",
    ]

    def generate(self) -> str:
        return random.choice(self.FIRST_NAMES)


class LastNameGenerator(FieldGenerator):
    """Generate last names."""

    LAST_NAMES = [
        "Smith",
        "Johnson",
        "Williams",
        "Brown",
        "Jones",
        "Garcia",
        "Miller",
        "Davis",
        "Rodriguez",
        "Martinez",
        "Hernandez",
        "Lopez",
        "Gonzalez",
        "Wilson",
        "Anderson",
        "Thomas",
        "Taylor",
        "Moore",
        "Jackson",
        "Martin",
        "Lee",
        "Perez",
        "Thompson",
        "White",
        "Harris",
        "Sanchez",
    ]

    def generate(self) -> str:
        return random.choice(self.LAST_NAMES)


class IntegerRangeGenerator(FieldGenerator):
    """Generate integers within a range."""

    def __init__(self, min_val: int = 0, max_val: int = 100, seed: Optional[int] = None):
        super().__init__(seed)
        self.min_val = min_val
        self.max_val = max_val

    def generate(self) -> int:
        return random.randint(self.min_val, self.max_val)


class ChoiceGenerator(FieldGenerator):
    """Generate values from a list of choices."""

    def __init__(
        self,
        values: List[Any],
        weights: Optional[List[float]] = None,
        seed: Optional[int] = None,
    ):
        super().__init__(seed)
        self.values = values
        self.weights = weights

    def generate(self) -> Any:
        if self.weights:
            return random.choices(self.values, weights=self.weights, k=1)[0]
        return random.choice(self.values)


class DateTimeGenerator(FieldGenerator):
    """Generate datetime values."""

    def __init__(
        self,
        start_date: str = "2020-01-01",
        end_date: str = "2025-12-31",
        format: str = "iso",
        seed: Optional[int] = None,
    ):
        super().__init__(seed)
        self.start = datetime.strptime(start_date, "%Y-%m-%d")
        self.end = datetime.strptime(end_date, "%Y-%m-%d")
        self.format = format

    def generate(self) -> str:
        time_between = (self.end - self.start).total_seconds()
        random_seconds = random.uniform(0, time_between)
        random_date = self.start + timedelta(seconds=random_seconds)

        if self.format == "iso":
            return random_date.isoformat() + "Z"
        return random_date.strftime("%Y-%m-%d %H:%M:%S")


class DerivedDateTimeGenerator(FieldGenerator):
    """Generate datetime based on another datetime field."""

    def __init__(
        self,
        base_value: str,
        offset_days_min: int = 0,
        offset_days_max: int = 365,
        format: str = "iso",
        seed: Optional[int] = None,
    ):
        super().__init__(seed)
        self.base_value = base_value
        self.offset_days_min = offset_days_min
        self.offset_days_max = offset_days_max
        self.format = format

    def generate(self) -> str:
        base_dt = datetime.fromisoformat(self.base_value.replace("Z", "+00:00"))
        offset_days = random.randint(self.offset_days_min, self.offset_days_max)
        new_dt = base_dt + timedelta(days=offset_days)

        if self.format == "iso":
            # Strip timezone info before isoformat() to avoid double suffix (+00:00Z)
            return new_dt.replace(tzinfo=None).isoformat() + "Z"
        return new_dt.strftime("%Y-%m-%d %H:%M:%S")


class BooleanGenerator(FieldGenerator):
    """Generate boolean values."""

    def __init__(self, true_probability: float = 0.5, seed: Optional[int] = None):
        super().__init__(seed)
        self.true_probability = true_probability

    def generate(self) -> bool:
        return random.random() < self.true_probability


class ArrayGenerator(FieldGenerator):
    """Generate array values from a list."""

    def __init__(
        self,
        items: List[Any],
        min_items: int = 0,
        max_items: int = 5,
        seed: Optional[int] = None,
    ):
        super().__init__(seed)
        self.items = items
        self.min_items = min_items
        self.max_items = max_items

    def generate(self) -> List[Any]:
        count = random.randint(self.min_items, self.max_items)
        return random.sample(self.items, k=min(count, len(self.items)))
