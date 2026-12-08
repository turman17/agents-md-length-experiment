from __future__ import annotations

import re
from dataclasses import dataclass

from invoicely.errors import InvalidInput

_AMOUNT = re.compile(r"^(\d+)(?:\.(\d{1,2}))?$")


@dataclass(frozen=True)
class Money:
    cents: int

    @classmethod
    def parse(cls, text: str, field: str = "amount") -> Money:
        """Parse "12.5" or "12.50" into Money(1250)."""
        m = _AMOUNT.match(str(text).strip())
        if not m:
            raise InvalidInput(field, f"not an amount: {text!r}")
        whole, frac = m.group(1), (m.group(2) or "").ljust(2, "0")
        return cls(int(whole) * 100 + int(frac))

    @classmethod
    def zero(cls) -> Money:
        return cls(0)

    def apply_rate(self, basis_points: int) -> Money:
        """Return basis_points/10000 of this amount, rounded half to even."""
        q, r = divmod(self.cents * basis_points, 10_000)
        if r * 2 > 10_000 or (r * 2 == 10_000 and q % 2 == 1):
            q += 1
        return Money(q)

    def __add__(self, other: Money) -> Money:
        return Money(self.cents + other.cents)

    def __sub__(self, other: Money) -> Money:
        return Money(self.cents - other.cents)

    def __mul__(self, n: int) -> Money:
        return Money(self.cents * n)

    def __lt__(self, other: Money) -> bool:
        return self.cents < other.cents

    def __le__(self, other: Money) -> bool:
        return self.cents <= other.cents
