from django.urls import path

from authorization.views import (
    ActionListView,
    PermissionListCreateView,
    ResourceListCreateView,
    RoleDetailView,
    RoleListCreateView,
    RolePermissionView,
    UserRoleView,
)

urlpatterns = [
    path("resources/", ResourceListCreateView.as_view()),
    path("actions/", ActionListView.as_view()),
    path("permissions/", PermissionListCreateView.as_view()),
    path("roles/", RoleListCreateView.as_view()),
    path("roles/<int:pk>/", RoleDetailView.as_view()),
    path("role-permissions/", RolePermissionView.as_view()),
    path("users/<int:user_id>/roles/", UserRoleView.as_view()),
    path("user-roles/", UserRoleView.as_view()),
]
