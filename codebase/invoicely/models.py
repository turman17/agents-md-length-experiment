from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import ClassVar

from invoicely.money import Money


class Status(Enum):
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"


@dataclass
class Customer:
    KIND: ClassVar[str] = "customer"
    id: str
    email: str
    deleted_at: datetime | None = None


@dataclass
class Line:
    sku: str
    qty: int
    unit_price: Money


@dataclass
class Invoice:
    KIND: ClassVar[str] = "invoice"
    id: str
    customer_id: str
    lines: tuple[Line, ...]
    status: Status = Status.DRAFT
    discount: Money = Money(0)
    created_at: datetime | None = None
    deleted_at: datetime | None = None

    def subtotal(self) -> Money:
        total = Money.zero()
        for line in self.lines:
            total = total + line.unit_price * line.qty
        return total

    def total(self) -> Money:
        return self.subtotal() - self.discount


@dataclass
class Payment:
    KIND: ClassVar[str] = "payment"
    id: str
    invoice_id: str
    amount: Money
    received_at: datetime
