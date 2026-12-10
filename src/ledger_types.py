from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class EntryRecord:
    id: int | None
    description: str
    amount: Decimal
    benefit: Decimal
    occurred_on: date
    reversed: bool = False
