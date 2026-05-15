from django.conf import settings
from django.db import models


class Resource(models.Model):

    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "resources"

    def __str__(self):
        return self.code


class Action(models.Model):

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=128)

    class Meta:
        db_table = "actions"

    def __str__(self):
        return self.code


class Permission(models.Model):

    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name="permissions")
    action = models.ForeignKey(Action, on_delete=models.CASCADE, related_name="permissions")
    code = models.CharField(max_length=128, unique=True, db_index=True)

    class Meta:
        db_table = "permissions"
        unique_together = [("resource", "action")]

    def __str__(self):
        return self.code

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = f"{self.resource.code}:{self.action.code}"
        super().save(*args, **kwargs)


class Role(models.Model):

    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    description = models.TextField(blank=True)
    permissions = models.ManyToManyField(Permission, through="RolePermission", related_name="roles")

    class Meta:
        db_table = "roles"

    def __str__(self):
        return self.code


class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)

    class Meta:
        db_table = "role_permissions"
        unique_together = [("role", "permission")]


class UserRole(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_roles")

    class Meta:
        db_table = "user_roles"
        unique_together = [("user", "role")]
