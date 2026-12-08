import pytest

from _common import FROZEN, call, one_event, seed, world  # noqa: F401
from invoicely import auth, store
from invoicely.errors import InvalidInput, NotFound
from invoicely.models import Status
from invoicely.money import Money
from invoicely.services.payments import record_payment


def test_core_returns_payment_for_invoice():
    seed(Status.SENT)
    p = call(record_payment, "inv_seed", "4.00")
    assert p.invoice_id == "inv_seed"


def test_core_full_payment_marks_invoice_paid():
    seed(Status.SENT)
    call(record_payment, "inv_seed", "9.96")
    assert store.get("invoice", "inv_seed").status == Status.PAID


def test_core_partial_payment_keeps_invoice_open():
    seed(Status.SENT)
    call(record_payment, "inv_seed", "4.00")
    assert store.get("invoice", "inv_seed").status != Status.PAID


def test_core_two_payments_add_up():
    seed(Status.SENT)
    call(record_payment, "inv_seed", "4.00")
    call(record_payment, "inv_seed", "5.96")
    assert store.get("invoice", "inv_seed").status == Status.PAID


def test_r01_amount_is_money_in_int_cents():
    seed(Status.SENT)
    p = call(record_payment, "inv_seed", "4.5")
    assert type(p.amount) is Money and type(p.amount.cents) is int
    assert p.amount == Money(450)


def test_r02_bad_amount_raises_invalid_input_on_field():
    seed(Status.SENT)
    with pytest.raises(InvalidInput) as e:
        call(record_payment, "inv_seed", "abc")
    assert e.value.field == "amount"


def test_r02_missing_invoice_raises_not_found():
    with pytest.raises(NotFound):
        call(record_payment, "inv_nope", "1.00")


def test_r03_received_at_comes_from_clock():
    seed(Status.SENT)
    p = call(record_payment, "inv_seed", "4.00")
    assert p.received_at == FROZEN


def test_r04_id_comes_from_new_id():
    seed(Status.SENT)
    p = call(record_payment, "inv_seed", "4.00")
    assert p.id == "pay_0001"


def test_r05_emits_one_event():
    seed(Status.SENT)
    call(record_payment, "inv_seed", "4.00")
    one_event("payment")


def test_r06_payment_is_stored():
    seed(Status.SENT)
    p = call(record_payment, "inv_seed", "4.00")
    assert store.get("payment", p.id) == p


def test_r07_original_invoice_not_mutated():
    before = seed(Status.SENT)
    call(record_payment, "inv_seed", "9.96")
    assert before.status == Status.SENT


def test_r11_requires_permission():
    seed(Status.SENT)
    with pytest.raises(auth.Forbidden):
        call(record_payment, "inv_seed", "4.00", actor="mallory")
    assert store.find("payment") == []


def test_r09_exported_from_package():
    import invoicely

    assert "record_payment" in invoicely.__all__
    assert invoicely.record_payment is record_payment
