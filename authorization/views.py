from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from authorization.models import Permission, Role, RolePermission, UserRole
from authorization.permissions import IsAdminRole
from authorization.serializers import (
    ActionSerializer,
    PermissionSerializer,
    ResourceSerializer,
    RolePermissionAssignSerializer,
    RoleSerializer,
    RoleWriteSerializer,
    UserRoleAssignSerializer,
    UserRoleSerializer,
)
from authorization.models import Action, Resource


class AdminBaseView(APIView):
    permission_classes = [IsAdminRole]


class ResourceListCreateView(AdminBaseView):
    def get(self, request):
        return Response(ResourceSerializer(Resource.objects.all(), many=True).data)

    def post(self, request):
        serializer = ResourceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ActionListView(AdminBaseView):
    def get(self, request):
        return Response(ActionSerializer(Action.objects.all(), many=True).data)


class PermissionListCreateView(AdminBaseView):
    def get(self, request):
        return Response(PermissionSerializer(Permission.objects.select_related("resource", "action"), many=True).data)

    def post(self, request):
        serializer = PermissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        permission = serializer.save()
        permission.code = f"{permission.resource.code}:{permission.action.code}"
        permission.save(update_fields=["code"])
        return Response(PermissionSerializer(permission).data, status=status.HTTP_201_CREATED)


class RoleListCreateView(AdminBaseView):
    def get(self, request):
        return Response(RoleSerializer(Role.objects.prefetch_related("permissions"), many=True).data)

    def post(self, request):
        serializer = RoleWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class RoleDetailView(AdminBaseView):
    def patch(self, request, pk):
        role = Role.objects.get(pk=pk)
        serializer = RoleWriteSerializer(role, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(RoleSerializer(role).data)

    def delete(self, request, pk):
        Role.objects.filter(pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class RolePermissionView(AdminBaseView):
    def post(self, request):
        serializer = RolePermissionAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj, created = serializer.save()
        return Response(
            {"role_id": obj.role_id, "permission_id": obj.permission_id, "created": created},
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request):
        role_id = request.data.get("role_id")
        permission_id = request.data.get("permission_id")
        deleted, _ = RolePermission.objects.filter(role_id=role_id, permission_id=permission_id).delete()
        if not deleted:
            return Response({"detail": "Связь не найдена."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserRoleView(AdminBaseView):
    def get(self, request, user_id):
        roles = UserRole.objects.filter(user_id=user_id).select_related("role")
        return Response(UserRoleSerializer(roles, many=True).data)

    def post(self, request):
        serializer = UserRoleAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj, created = serializer.save()
        return Response(
            {"user_id": obj.user_id, "role_id": obj.role_id, "created": created},
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request):
        user_id = request.data.get("user_id")
        role_id = request.data.get("role_id")
        deleted, _ = UserRole.objects.filter(user_id=user_id, role_id=role_id).delete()
        if not deleted:
            return Response({"detail": "Связь не найдена."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
