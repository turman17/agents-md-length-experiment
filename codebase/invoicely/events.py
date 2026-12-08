from typing import Any

_outbox: list[tuple[str, dict[str, Any]]] = []


def emit(name: str, **data: Any) -> None:
    """Queue a domain event for the outbox worker."""
    _outbox.append((name, data))


def drain() -> list[tuple[str, dict[str, Any]]]:
    out = list(_outbox)
    _outbox.clear()
    return out
