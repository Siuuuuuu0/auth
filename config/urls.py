from django.urls import include, path

urlpatterns = [
    path("api/auth/", include("accounts.urls")),
    path("api/users/", include("accounts.urls_users")),
    path("api/admin/", include("authorization.urls")),
    path("api/", include("business.urls")),
]
