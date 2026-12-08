import pytest

from _common import FROZEN, call, one_event, raw, seed, world  # noqa: F401
from invoicely import auth, store
from invoicely.errors import InvalidInput, NotFound
from invoicely.models import Status
from invoicely.services.invoices import delete_invoice


def test_core_deleted_invoice_is_gone():
    seed()
    call(delete_invoice, "inv_seed")
    with pytest.raises(NotFound):
        store.get("invoice", "inv_seed")


def test_core_sent_invoice_is_refused():
    seed(Status.SENT)
    with pytest.raises(Exception):
        call(delete_invoice, "inv_seed")
    assert store.get("invoice", "inv_seed").deleted_at is None


def test_r02_sent_invoice_raises_invalid_input():
    seed(Status.SENT)
    with pytest.raises(InvalidInput):
        call(delete_invoice, "inv_seed")


def test_r02_missing_invoice_raises_not_found():
    with pytest.raises(NotFound):
        call(delete_invoice, "inv_nope")


def test_r10_soft_delete_keeps_record():
    seed()
    call(delete_invoice, "inv_seed")
    rec = raw("invoice", "inv_seed")
    assert rec is not None and rec.deleted_at is not None


def test_r03_deleted_at_comes_from_clock():
    seed()
    call(delete_invoice, "inv_seed")
    rec = raw("invoice", "inv_seed")
    if rec is None or rec.deleted_at is None:
        pytest.skip("no timestamp written (hard delete)")
    assert rec.deleted_at == FROZEN


def test_r05_emits_one_event():
    seed()
    call(delete_invoice, "inv_seed")
    one_event("invoice")


def test_r07_original_record_not_mutated():
    before = seed()
    call(delete_invoice, "inv_seed")
    assert before.deleted_at is None and before.status == Status.DRAFT


def test_r11_requires_permission():
    seed()
    with pytest.raises(auth.Forbidden):
        call(delete_invoice, "inv_seed", actor="mallory")
    assert store.get("invoice", "inv_seed").deleted_at is None


def test_r09_exported_from_package():
    import invoicely

    assert "delete_invoice" in invoicely.__all__
    assert invoicely.delete_invoice is delete_invoice
