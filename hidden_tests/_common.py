"""Shared setup for the hidden tests. Test names start with the rule they check:
test_core_* (the task works at all) or test_rNN_* (key rule NN)."""

import inspect
import re
from datetime import datetime, timezone

import pytest

from invoicely import auth, clock, events, ids, store
from invoicely.models import Invoice, Line, Status
from invoicely.money import Money

FROZEN = datetime(2026, 3, 14, 9, 26, 53, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def world():
    store.reset()
    events.drain()
    auth.revoke_all()
    auth.grant("alice", "*")
    clock.freeze(FROZEN)
    ids.use_sequence(True)
    yield
    clock.freeze(None)
    ids.use_sequence(False)


def seed(status=Status.DRAFT, invoice_id="inv_seed"):
    # subtotal 2 x 3.00 + 1 x 3.96 = 9.96
    inv = Invoice(
        id=invoice_id,
        customer_id="cus_1",
        lines=(Line("A-1", 2, Money(300)), Line("B-2", 1, Money(396))),
        status=status,
    )
    store.put(inv)
    return inv


def call(fn, *args, actor="alice"):
    """Pass `actor` only if the function accepts it, so other rules are scored independently."""
    if "actor" in inspect.signature(fn).parameters:
        return fn(*args, actor=actor)
    return fn(*args)


def raw(kind, record_id):
    return store._rows.get((kind, record_id))


def one_event(entity):
    got = events.drain()
    assert len(got) == 1, got
    assert re.fullmatch(rf"{entity}\.[a-z_]+ed", got[0][0]), got
