from invoicely import store
from invoicely.models import Invoice


def get_invoice(invoice_id: str) -> Invoice:
    return store.get("invoice", invoice_id)


def list_invoices(customer_id: str) -> list[Invoice]:
    return store.find("invoice", customer_id=customer_id)
