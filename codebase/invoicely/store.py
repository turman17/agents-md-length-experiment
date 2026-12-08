"""In-memory record store (a stand-in for the real database layer)."""

from typing import Any

from invoicely.errors import NotFound

_rows: dict[tuple[str, str], Any] = {}


def put(record: Any) -> None:
    _rows[(record.KIND, record.id)] = record


def get(kind: str, record_id: str, include_deleted: bool = False) -> Any:
    record = _rows.get((kind, record_id))
    if record is None or (getattr(record, "deleted_at", None) and not include_deleted):
        raise NotFound(kind, record_id)
    return record


def find(kind: str, **where: Any) -> list[Any]:
    return [
        r for (k, _), r in _rows.items()
        if k == kind and not getattr(r, "deleted_at", None)
        and all(getattr(r, f) == v for f, v in where.items())
    ]


def delete(kind: str, record_id: str) -> None:
    _rows.pop((kind, record_id), None)


def reset() -> None:
    _rows.clear()
