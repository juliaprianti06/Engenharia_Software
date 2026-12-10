from datetime import date
from decimal import Decimal

import pytest

from src.ledger import AccountLedger, DEFAULT_MONTHLY_LIMIT
from src.repository import InMemoryRepository
from src.strategy import NoDiscountStrategy, TieredCashbackStrategy


JAN = date(2026, 1, 10)


def ledger(limit=DEFAULT_MONTHLY_LIMIT, strategy=None):
    return AccountLedger(InMemoryRepository(), limit, strategy)


def test_default_limit_and_exact_limit_are_allowed():
    account = ledger()
    entry = account.register_expense(Decimal("1000.00"), "limite", JAN)
    assert entry.amount == DEFAULT_MONTHLY_LIMIT


def test_over_limit_is_rejected_without_persisting():
    account = ledger(Decimal("100.00"))
    account.register_expense(Decimal("99.99"), "primeira", JAN)
    with pytest.raises(ValueError, match="ultrapassa"):
        account.register_expense(Decimal("0.02"), "excesso", JAN)
    assert len(account.repository.list_for_month(JAN)) == 1


def test_reverse_releases_limit_and_second_reverse_fails():
    account = ledger(Decimal("100.00"))
    entry = account.register_expense(Decimal("100.00"), "compra", JAN)
    account.reverse(entry.id)
    assert account.register_expense(Decimal("100.00"), "nova compra", JAN).amount == Decimal("100.00")
    with pytest.raises(ValueError, match="já foi estornada"):
        account.reverse(entry.id)


def test_strategy_can_be_changed_between_transactions():
    account = ledger(Decimal("1000.00"), NoDiscountStrategy())
    first = account.register_expense(Decimal("500.00"), "sem cashback", JAN)
    account.set_strategy(TieredCashbackStrategy())
    second = account.register_expense(Decimal("500.00"), "com cashback", JAN)
    assert first.benefit == Decimal("0.00")
    assert second.benefit == Decimal("25.00")


def test_transition_value_uses_upper_tier():
    account = ledger(Decimal("1000.00"), TieredCashbackStrategy())
    assert account.register_expense(Decimal("100.00"), "transição", JAN).benefit == Decimal("2.00")
    assert account.register_expense(Decimal("500.00"), "transição", JAN).benefit == Decimal("25.00")


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-0.01")])
def test_zero_and_negative_amounts_are_rejected(amount):
    with pytest.raises(ValueError):
        ledger().register_expense(amount, "inválida", JAN)


def test_months_have_independent_limits():
    account = ledger(Decimal("100.00"))
    account.register_expense(Decimal("100.00"), "janeiro", JAN)
    february = date(2026, 2, 1)
    assert account.register_expense(Decimal("100.00"), "fevereiro", february).amount == Decimal("100.00")
