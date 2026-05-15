from rest_framework.permissions import BasePermission

from authorization.services import AuthorizationService


class HasPermission(BasePermission):
    
    permission_code: str = ""

    def __init__(self, permission_code: str | None = None):
        if permission_code:
            self.permission_code = permission_code

    def has_permission(self, request, view):
        return AuthorizationService.has_permission(request.user, self.permission_code)


def require_permission(permission_code: str):
    class _RequiredPermission(HasPermission):
        pass

    _RequiredPermission.permission_code = permission_code
    return _RequiredPermission


class IsAdminRole(BasePermission):

    def has_permission(self, request, view):
        return AuthorizationService.has_role(request.user, "admin")
