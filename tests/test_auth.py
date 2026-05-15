import pytest

from accounts.models import User
from accounts.passwords import verify_password
from tests.conftest import auth_header


@pytest.mark.django_db
class TestRegistration:
    def test_register_success(self, api_client):
        response = api_client.post(
            "/api/auth/register/",
            {
                "email": "newuser@example.com",
                "password": "SecurePass1",
                "password_confirm": "SecurePass1",
                "last_name": "Черепанова",
                "first_name": "Ксения",
                "patronymic": "Михайловна",
            },
            format="json",
        )
        assert response.status_code == 201
        assert "access_token" in response.data
        assert "refresh_token" in response.data
        assert response.data["user"]["email"] == "newuser@example.com"

    def test_register_password_mismatch(self, api_client):
        response = api_client.post(
            "/api/auth/register/",
            {
                "email": "bad@example.com",
                "password": "SecurePass1",
                "password_confirm": "OtherPass1",
                "last_name": "A",
                "first_name": "B",
            },
            format="json",
        )
        assert response.status_code == 400


@pytest.mark.django_db
class TestLoginLogout:
    def test_login_invalid_credentials(self, api_client):
        response = api_client.post(
            "/api/auth/login/",
            {"email": "admin@example.com", "password": "wrong"},
            format="json",
        )
        assert response.status_code == 400

    def test_logout_revokes_refresh(self, api_client, manager_tokens):
        refresh = manager_tokens["refresh_token"]
        response = api_client.post(
            "/api/auth/logout/",
            {"refresh_token": refresh},
            format="json",
            **auth_header(manager_tokens["access_token"]),
        )
        assert response.status_code == 200

        refresh_response = api_client.post(
            "/api/auth/refresh/",
            {"refresh_token": refresh},
            format="json",
        )
        assert refresh_response.status_code == 401


@pytest.mark.django_db
class TestRefreshToken:
    def test_refresh_returns_new_pair(self, api_client, viewer_tokens):
        old_refresh = viewer_tokens["refresh_token"]
        response = api_client.post(
            "/api/auth/refresh/",
            {"refresh_token": old_refresh},
            format="json",
        )
        assert response.status_code == 200
        assert "access_token" in response.data
        assert "refresh_token" in response.data
        assert response.data["refresh_token"] != old_refresh

        again = api_client.post(
            "/api/auth/refresh/",
            {"refresh_token": old_refresh},
            format="json",
        )
        assert again.status_code == 401

    def test_refresh_invalid_token(self, api_client):
        response = api_client.post(
            "/api/auth/refresh/",
            {"refresh_token": "invalid.token.here"},
            format="json",
        )
        assert response.status_code == 401


@pytest.mark.django_db
class TestChangePassword:
    def test_change_password_success(self, api_client, auth_tokens):
        tokens = auth_tokens("viewer@example.com", "Viewer123!")
        response = api_client.post(
            "/api/users/me/password/",
            {
                "current_password": "Viewer123!",
                "new_password": "NewViewer99",
                "new_password_confirm": "NewViewer99",
            },
            format="json",
            **auth_header(tokens["access_token"]),
        )
        assert response.status_code == 200

        user = User.objects.get(email="viewer@example.com")
        assert verify_password("NewViewer99", user.password_hash)

        login = api_client.post(
            "/api/auth/login/",
            {"email": "viewer@example.com", "password": "NewViewer99"},
            format="json",
        )
        assert login.status_code == 200

    def test_change_password_wrong_current(self, api_client, viewer_tokens):
        response = api_client.post(
            "/api/users/me/password/",
            {
                "current_password": "wrong",
                "new_password": "NewViewer99",
                "new_password_confirm": "NewViewer99",
            },
            format="json",
            **auth_header(viewer_tokens["access_token"]),
        )
        assert response.status_code == 400

    def test_change_password_requires_auth(self, api_client):
        response = api_client.post(
            "/api/users/me/password/",
            {
                "current_password": "Viewer123!",
                "new_password": "NewViewer99",
                "new_password_confirm": "NewViewer99",
            },
            format="json",
        )
        assert response.status_code == 401


@pytest.mark.django_db
class TestSoftDelete:
    def test_deactivate_account(self, api_client, auth_tokens):
        tokens = auth_tokens("manager@example.com", "Manager123!")
        response = api_client.delete(
            "/api/users/me/",
            {"refresh_token": tokens["refresh_token"]},
            format="json",
            **auth_header(tokens["access_token"]),
        )
        assert response.status_code == 204

        user = User.objects.get(email="manager@example.com")
        assert user.is_active is False

        login = api_client.post(
            "/api/auth/login/",
            {"email": "manager@example.com", "password": "Manager123!"},
            format="json",
        )
        assert login.status_code == 400
