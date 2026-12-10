"""Estratégias intercambiáveis de benefício financeiro."""

from decimal import Decimal, ROUND_HALF_UP
from typing import Protocol


CENT = Decimal("0.01")


class DiscountStrategy(Protocol):
    def calculate_benefit(self, amount: Decimal) -> Decimal:
        """Retorna o cashback/desconto para uma despesa positiva."""


class NoDiscountStrategy:
    def calculate_benefit(self, amount: Decimal) -> Decimal:
        return Decimal("0.00")


class TieredCashbackStrategy:
    """Cashback por faixas: <100 = 0%, 100-499,99 = 2%, >=500 = 5%.

    Os limites são inclusivos na faixa superior. Assim, o valor exatamente
    igual ao limite de transição recebe o percentual da nova faixa.
    """

    def calculate_benefit(self, amount: Decimal) -> Decimal:
        if amount < Decimal("100"):
            rate = Decimal("0")
        elif amount < Decimal("500"):
            rate = Decimal("0.02")
        else:
            rate = Decimal("0.05")
        return (amount * rate).quantize(CENT, rounding=ROUND_HALF_UP)
