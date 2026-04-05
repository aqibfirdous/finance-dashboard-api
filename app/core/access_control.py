from fastapi import HTTPException, status
from app.models.user import User, UserRole


class RoleChecker:
    """
    Callable that enforces role-based access control.

    Usage in a route:
        def my_route(current_user: User = Depends(get_current_user)):
            require_admin(current_user)

    Design note:
        We keep this as a plain function call (not a FastAPI Depends) so that
        the permission check is *explicit* in the route body — making it easy
        to audit at a glance which routes are protected and how.
    """

    def __init__(self, allowed: list[UserRole]):
        self.allowed = allowed

    def __call__(self, user: User) -> User:
        if user.role not in self.allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Permission denied. "
                    f"Role '{user.role}' cannot perform this action. "
                    f"Required: {', '.join(r.value for r in self.allowed)}."
                ),
            )
        return user


# ── Permission presets ────────────────────────────────────────────────────────
# viewer   → read-only: transactions list, dashboard summary
# analyst  → viewer + detailed analytics and breakdowns
# admin    → full CRUD on records and users

require_any     = RoleChecker([UserRole.viewer, UserRole.analyst, UserRole.admin])
require_analyst = RoleChecker([UserRole.analyst, UserRole.admin])
require_admin   = RoleChecker([UserRole.admin])
