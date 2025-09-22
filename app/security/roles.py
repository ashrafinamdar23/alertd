# app/security/roles.py
from fastapi import Depends
from app.security.auth import get_current_user_dep
from app.exceptions import RoleAuthorizationException

def role_required(allowed_roles: list[str]):
    def dependency(current_user = Depends(get_current_user_dep)):
        # Works for both dict and object
        role = current_user.get("role") if isinstance(current_user, dict) else getattr(current_user, "role", None)
        if role not in allowed_roles:
            raise RoleAuthorizationException()
        return current_user
    return dependency