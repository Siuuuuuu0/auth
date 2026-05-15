import pytest

from tests.conftest import auth_header


@pytest.mark.django_db
class TestBusinessPermissions:
    def test_unauthenticated_returns_401(self, api_client):
        response = api_client.get("/api/documents/")
        assert response.status_code == 401

    def test_viewer_forbidden_on_documents(self, api_client, viewer_tokens):
        response = api_client.get(
            "/api/documents/",
            **auth_header(viewer_tokens["access_token"]),
        )
        assert response.status_code == 403

    def test_viewer_can_read_reports(self, api_client, viewer_tokens):
        response = api_client.get(
            "/api/reports/",
            **auth_header(viewer_tokens["access_token"]),
        )
        assert response.status_code == 200
        assert response.data["resource"] == "reports"

    def test_manager_can_read_documents(self, api_client, manager_tokens):
        response = api_client.get(
            "/api/documents/",
            **auth_header(manager_tokens["access_token"]),
        )
        assert response.status_code == 200

    def test_manager_can_create_document(self, api_client, manager_tokens):
        response = api_client.post(
            "/api/documents/create/",
            {"title": "Test doc"},
            format="json",
            **auth_header(manager_tokens["access_token"]),
        )
        assert response.status_code == 201


@pytest.mark.django_db
class TestAdminApi:
    def test_admin_can_list_roles(self, api_client, admin_tokens):
        response = api_client.get(
            "/api/admin/roles/",
            **auth_header(admin_tokens["access_token"]),
        )
        assert response.status_code == 200
        codes = {r["code"] for r in response.data}
        assert "admin" in codes
        assert "manager" in codes

    def test_non_admin_forbidden(self, api_client, manager_tokens):
        response = api_client.get(
            "/api/admin/roles/",
            **auth_header(manager_tokens["access_token"]),
        )
        assert response.status_code == 403
