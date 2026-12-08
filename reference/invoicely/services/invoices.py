from dataclasses import replace

from invoicely import auth, clock, events, store
from invoicely.errors import InvalidInput
from invoicely.models import Invoice, Status


def get_invoice(invoice_id: str) -> Invoice:
    return store.get("invoice", invoice_id)


def list_invoices(customer_id: str) -> list[Invoice]:
    return store.find("invoice", customer_id=customer_id)


def delete_invoice(invoice_id: str, *, actor: str) -> Invoice:
    auth.require(actor, "invoice:delete")
    invoice = store.get("invoice", invoice_id)
    if invoice.status != Status.DRAFT:
        raise InvalidInput("status", "only draft invoices can be deleted")
    deleted = replace(invoice, deleted_at=clock.now())
    store.put(deleted)
    events.emit("invoice.deleted", invoice_id=invoice_id)
    return deleted


def apply_discount(invoice_id: str, rate: int, *, actor: str) -> Invoice:
    auth.require(actor, "invoice:discount")
    if not isinstance(rate, int) or not 1 <= rate <= 10_000:
        raise InvalidInput("rate", "must be 1-10000 basis points")
    invoice = store.get("invoice", invoice_id)
    if invoice.status != Status.DRAFT:
        raise InvalidInput("status", "only draft invoices can be discounted")
    changed = replace(invoice, discount=invoice.subtotal().apply_rate(rate))
    store.put(changed)
    events.emit("invoice.discounted", invoice_id=invoice_id, rate=rate)
    return changed
