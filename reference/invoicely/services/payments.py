from dataclasses import replace

from invoicely import auth, clock, events, ids, store
from invoicely.models import Payment, Status
from invoicely.money import Money


def record_payment(invoice_id: str, amount: str, *, actor: str) -> Payment:
    auth.require(actor, "payment:create")
    invoice = store.get("invoice", invoice_id)
    payment = Payment(
        id=ids.new_id("pay"),
        invoice_id=invoice_id,
        amount=Money.parse(amount, "amount"),
        received_at=clock.now(),
    )
    store.put(payment)
    paid = Money.zero()
    for p in store.find("payment", invoice_id=invoice_id):
        paid = paid + p.amount
    if invoice.total() <= paid:
        store.put(replace(invoice, status=Status.PAID))
    events.emit("payment.recorded", payment_id=payment.id, invoice_id=invoice_id)
    return payment
