import uuid

_sequence: dict[str, int] | None = None


def new_id(prefix: str) -> str:
    """A new record id like "inv_3f9a1c2b7d4e"."""
    if _sequence is not None:
        _sequence[prefix] = _sequence.get(prefix, 0) + 1
        return f"{prefix}_{_sequence[prefix]:04d}"
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def use_sequence(on: bool = True) -> None:
    """Deterministic ids, for tests."""
    global _sequence
    _sequence = {} if on else None
