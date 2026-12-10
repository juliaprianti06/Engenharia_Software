"""Modelo e regras do motor de gastos."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .ledger_types import EntryRecord
from .repository import InMemoryRepository, Repository
from .strategy import DiscountStrategy, NoDiscountStrategy


DEFAULT_MONTHLY_LIMIT = Decimal("1000.00")


@dataclass(frozen=True)
class Entry:
    id: int
    description: str
    amount: Decimal
    benefit: Decimal
    occurred_on: date
    reversed: bool = False

    @property
    def net_amount(self) -> Decimal:
        return self.amount - self.benefit


class AccountLedger:
    def __init__(self, repository: Repository | None = None, monthly_limit: Decimal = DEFAULT_MONTHLY_LIMIT, strategy: DiscountStrategy | None = None) -> None:
        if monthly_limit <= 0:
            raise ValueError("O limite mensal deve ser positivo")
        self.repository = repository or InMemoryRepository()
        self.monthly_limit = Decimal(monthly_limit).quantize(Decimal("0.01"))
        self.strategy = strategy or NoDiscountStrategy()

    def set_strategy(self, strategy: DiscountStrategy) -> None:
        self.strategy = strategy

    def register_expense(self, amount: Decimal, description: str, occurred_on: date | None = None) -> Entry:
        amount = self._positive_money(amount)
        occurred_on = occurred_on or date.today()
        spent = sum((entry.amount for entry in self.repository.list_for_month(occurred_on) if not entry.reversed), Decimal("0.00"))
        if spent + amount > self.monthly_limit:
            raise ValueError("A despesa ultrapassa o limite mensal; operação rejeitada")
        benefit = self.strategy.calculate_benefit(amount)
        record = self.repository.save(EntryRecord(None, description, amount, benefit, occurred_on))
        return Entry(**record.__dict__)

    def reverse(self, entry_id: int) -> Entry:
        entry = self.repository.get(entry_id)
        if entry.reversed:
            raise ValueError("A entrada já foi estornada")
        updated = self.repository.update(EntryRecord(entry.id, entry.description, entry.amount, entry.benefit, entry.occurred_on, True))
        return Entry(**updated.__dict__)

    @staticmethod
    def _positive_money(value: Decimal) -> Decimal:
        amount = Decimal(value).quantize(Decimal("0.01"))
        if amount <= 0:
            raise ValueError("O valor deve ser positivo")
        return amount
