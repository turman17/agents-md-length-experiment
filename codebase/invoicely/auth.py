from invoicely.errors import AppError


class Forbidden(AppError):
    def __init__(self, actor: str, permission: str):
        super().__init__(f"{actor} may not {permission}")
        self.actor = actor
        self.permission = permission


_grants: dict[str, set[str]] = {}


def grant(actor: str, *permissions: str) -> None:
    _grants.setdefault(actor, set()).update(permissions)


def revoke_all() -> None:
    _grants.clear()


def require(actor: str, permission: str) -> None:
    perms = _grants.get(actor, set())
    if permission not in perms and "*" not in perms:
        raise Forbidden(actor, permission)
