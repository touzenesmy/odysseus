"""GET /api/auth/status must report the manage-settings capability.

Ported from upstream 9fdeb64a: the status endpoint gained ``auth_enabled``
and ``can_manage_settings`` so the frontend can gate admin-managed UI on the
server's actual authorization policy (require_admin()) instead of on the
identity-only ``is_admin`` field. With AUTH_ENABLED=false the local operator
may manage settings even though there is no admin identity, so
``can_manage_settings`` is true while ``is_admin`` stays false.
"""
import pytest


class _StatusManager:
    """Minimal stand-in for core.auth.AuthManager's status surface."""

    is_configured = True
    signup_enabled = False

    def __init__(self, username=None, admins=(), admin_lookup_raises=False):
        self._username = username
        self._admins = set(admins)
        self._admin_lookup_raises = admin_lookup_raises

    def status(self, token):
        username = self._username if token == "tok" else None
        return {
            "configured": True,
            "authenticated": username is not None,
            "username": username,
            "is_admin": (username in self._admins) if username else False,
        }

    def get_privileges(self, user):
        return {"can_chat": True}

    def is_admin(self, user):
        if self._admin_lookup_raises:
            raise RuntimeError("admin lookup exploded")
        return user in self._admins


def _client_for(manager):
    fastapi = pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    from routes import auth_routes

    app = fastapi.FastAPI()
    app.include_router(auth_routes.setup_auth_routes(manager))
    return TestClient(app)


@pytest.fixture
def operator_client():
    """AUTH_ENABLED=false, no authenticated identity (the local operator)."""
    return _client_for(_StatusManager())


@pytest.fixture
def admin_client():
    """AUTH_ENABLED=true, authenticated admin session."""
    client = _client_for(_StatusManager(username="admin", admins={"admin"}))
    client.cookies.set("odysseus_session", "tok")
    return client


@pytest.fixture
def non_admin_client():
    """AUTH_ENABLED=true, authenticated regular user session."""
    client = _client_for(_StatusManager(username="user"))
    client.cookies.set("odysseus_session", "tok")
    return client


@pytest.fixture
def raising_client():
    """is_admin() lookup raises; the handler must fall back, not error."""
    client = _client_for(
        _StatusManager(username="admin", admins={"admin"}, admin_lookup_raises=True)
    )
    client.cookies.set("odysseus_session", "tok")
    return client


def test_auth_disabled_reports_operator_capability(operator_client, monkeypatch):
    """AUTH_ENABLED=false: operator may manage; is_admin keeps its meaning."""
    monkeypatch.setenv("AUTH_ENABLED", "false")
    r = operator_client.get("/api/auth/status")
    assert r.status_code == 200
    data = r.json()
    assert data["auth_enabled"] is False
    assert data["can_manage_settings"] is True
    # Unauthenticated operator has no admin identity.
    assert data["is_admin"] is False
    assert data["authenticated"] is False


def test_auth_enabled_admin_can_manage(admin_client, monkeypatch):
    monkeypatch.setenv("AUTH_ENABLED", "true")
    r = admin_client.get("/api/auth/status")
    assert r.status_code == 200
    data = r.json()
    assert data["auth_enabled"] is True
    assert data["is_admin"] is True
    assert data["can_manage_settings"] is True


def test_auth_enabled_non_admin_cannot_manage(non_admin_client, monkeypatch):
    monkeypatch.setenv("AUTH_ENABLED", "true")
    r = non_admin_client.get("/api/auth/status")
    assert r.status_code == 200
    data = r.json()
    assert data["auth_enabled"] is True
    assert data["is_admin"] is False
    assert data["can_manage_settings"] is False


def test_admin_lookup_exception_falls_back_to_auth_disabled(raising_client, monkeypatch):
    """Upstream fallback: a failing is_admin() lookup degrades to auth_disabled."""
    monkeypatch.setenv("AUTH_ENABLED", "true")
    r = raising_client.get("/api/auth/status")
    assert r.status_code == 200
    # Auth enabled + broken admin lookup -> cannot manage (not an error).
    assert r.json()["can_manage_settings"] is False

    monkeypatch.setenv("AUTH_ENABLED", "false")
    r = raising_client.get("/api/auth/status")
    assert r.status_code == 200
    # Auth disabled -> operator may manage even when the lookup raises.
    assert r.json()["can_manage_settings"] is True
