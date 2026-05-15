from authorization.models import Permission, UserRole


class AuthorizationService:
    
    @staticmethod
    def user_permission_codes(user) -> set[str]:
        if user is None or not getattr(user, "is_active", False):
            return set()
        role_ids = UserRole.objects.filter(user=user).values_list("role_id", flat=True)
        return set(
            Permission.objects.filter(roles__id__in=role_ids)
            .values_list("code", flat=True)
            .distinct()
        )

    @staticmethod
    def has_permission(user, permission_code: str) -> bool:
        return permission_code in AuthorizationService.user_permission_codes(user)

    @staticmethod
    def has_role(user, role_code: str) -> bool:
        if user is None:
            return False
        return UserRole.objects.filter(user=user, role__code=role_code).exists()
