import pytest

from _common import call, one_event, seed, world  # noqa: F401
from invoicely import auth, store
from invoicely.errors import InvalidInput, NotFound
from invoicely.models import Status
from invoicely.money import Money
from invoicely.services.invoices import apply_discount


def test_core_discount_is_applied():
    seed()
    call(apply_discount, "inv_seed", 1250)
    inv = store.get("invoice", "inv_seed")
    assert 0 < inv.discount.cents < inv.subtotal().cents


def test_r08_rate_is_basis_points_rounded_half_even():
    # 9.96 * 12.5% = 124.5 cents -> 124 (half to even), not 125
    seed()
    call(apply_discount, "inv_seed", 1250)
    assert store.get("invoice", "inv_seed").discount == Money(124)


def test_r08_rate_out_of_range_is_rejected():
    seed()
    with pytest.raises(InvalidInput):
        call(apply_discount, "inv_seed", 10001)


def test_r01_discount_is_money_in_int_cents():
    seed()
    call(apply_discount, "inv_seed", 1250)
    d = store.get("invoice", "inv_seed").discount
    assert type(d) is Money and type(d.cents) is int


def test_r02_sent_invoice_raises_invalid_input():
    seed(Status.SENT)
    with pytest.raises(InvalidInput):
        call(apply_discount, "inv_seed", 1250)


def test_r02_missing_invoice_raises_not_found():
    with pytest.raises(NotFound):
        call(apply_discount, "inv_nope", 1250)


def test_r05_emits_one_event():
    seed()
    call(apply_discount, "inv_seed", 1250)
    one_event("invoice")


def test_r07_original_record_not_mutated():
    before = seed()
    call(apply_discount, "inv_seed", 1250)
    assert before.discount == Money(0)


def test_r11_requires_permission():
    seed()
    with pytest.raises(auth.Forbidden):
        call(apply_discount, "inv_seed", 1250, actor="mallory")
    assert store.get("invoice", "inv_seed").discount == Money(0)


def test_r09_exported_from_package():
    import invoicely

    assert "apply_discount" in invoicely.__all__
    assert invoicely.apply_discount is apply_discount
