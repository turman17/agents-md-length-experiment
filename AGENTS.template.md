# AGENTS.md

<One line: what this repo is and who uses it.>

## Rules that break things (read these first)
<!-- Only rules the code doesn't show. Test: would an agent with no AGENTS.md get this right? -->
- Units: <money in integer cents via `Money`; rates in basis points, 1250 = 12.5%>.
- Errors: <raise `InvalidInput(field, reason)` / `NotFound`; never `ValueError` or new classes>.
- Every write must: <check `auth.require(actor, "<entity>:<action>")` first,
  emit exactly one event `<entity>.<past-tense verb>`, save via `store.put`>.
- Never: <`store.delete()` (we soft delete: set `deleted_at`)>, <`datetime.now()` (use `clock.now()`)>.
- Public API: <new public functions are exported in `pkg/__init__.py` `__all__`>.

## Check your work
- Run `<make test>`; it must pass. Lint with `<ruff check>`.

## Where things live
- `<pkg/services/>` business logic, one module per aggregate.
- `<pkg/store.py>` storage; `<pkg/models.py>` records.

## More (read only when relevant)
- Git, PRs and releases: `docs/contributing.md`
- Deploys and on-call: `docs/deploy.md`
