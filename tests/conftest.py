import pytest
from django.core.management import call_command
from rest_framework.test import APIClient


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    with django_db_blocker.unblock():
        call_command("seed_data")


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_tokens(api_client):
    def _login(email, password):
        response = api_client.post(
            "/api/auth/login/",
            {"email": email, "password": password},
            format="json",
        )
        assert response.status_code == 200, response.data
        return response.data

    return _login


@pytest.fixture
def admin_tokens(auth_tokens):
    return auth_tokens("admin@example.com", "Admin123!")


@pytest.fixture
def manager_tokens(auth_tokens):
    return auth_tokens("manager@example.com", "Manager123!")


@pytest.fixture
def viewer_tokens(auth_tokens):
    return auth_tokens("viewer@example.com", "Viewer123!")


def auth_header(access_token: str) -> dict:
    return {"HTTP_AUTHORIZATION": f"Bearer {access_token}"}
