from rest_framework import serializers

from accounts.models import User
from authorization.models import Action, Permission, Resource, Role, RolePermission, UserRole


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ("id", "code", "name", "description")


class ActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Action
        fields = ("id", "code", "name")


class PermissionSerializer(serializers.ModelSerializer):
    resource = ResourceSerializer(read_only=True)
    action = ActionSerializer(read_only=True)
    resource_id = serializers.PrimaryKeyRelatedField(
        queryset=Resource.objects.all(), source="resource", write_only=True
    )
    action_id = serializers.PrimaryKeyRelatedField(
        queryset=Action.objects.all(), source="action", write_only=True
    )

    class Meta:
        model = Permission
        fields = ("id", "code", "resource", "action", "resource_id", "action_id")
        read_only_fields = ("code",)


class RoleSerializer(serializers.ModelSerializer):
    permission_codes = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ("id", "code", "name", "description", "permission_codes")

    def get_permission_codes(self, obj):
        return list(obj.permissions.values_list("code", flat=True))


class RoleWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ("id", "code", "name", "description")


class RolePermissionAssignSerializer(serializers.Serializer):
    role_id = serializers.IntegerField()
    permission_id = serializers.IntegerField()

    def create(self, validated_data):
        return RolePermission.objects.get_or_create(
            role_id=validated_data["role_id"],
            permission_id=validated_data["permission_id"],
        )


class UserRoleAssignSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    role_id = serializers.IntegerField()

    def validate_user_id(self, value):
        if not User.objects.filter(pk=value, is_active=True).exists():
            raise serializers.ValidationError("Пользователь не найден или деактивирован.")
        return value

    def create(self, validated_data):
        return UserRole.objects.get_or_create(
            user_id=validated_data["user_id"],
            role_id=validated_data["role_id"],
        )


class UserRoleSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)

    class Meta:
        model = UserRole
        fields = ("id", "role")
