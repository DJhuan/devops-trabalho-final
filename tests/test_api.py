from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_info_has_expected_keys():
    response = client.get("/api/info")
    assert response.status_code == 200
    assert set(response.json()) == {"app", "version", "platform", "hostname", "uptime_seconds"}


def test_info_respects_platform_env(monkeypatch):
    monkeypatch.setenv("PLATFORM", "Kubernetes")
    assert client.get("/api/info").json()["platform"] == "Kubernetes"


def test_info_uses_pod_name_as_hostname(monkeypatch):
    monkeypatch.setenv("POD_NAME", "devops-api-abc123")
    assert client.get("/api/info").json()["hostname"] == "devops-api-abc123"


def test_dashboard_returns_html_with_app_name(monkeypatch):
    monkeypatch.setenv("APP_NAME", "my-test-app")
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "my-test-app" in response.text


def test_create_task_returns_201():
    response = client.post("/api/tasks", json={"title": "Write tests"})
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Write tests"
    assert body["done"] is False
    assert isinstance(body["id"], int)


def test_list_tasks_includes_created_task():
    created = client.post("/api/tasks", json={"title": "Deploy to Nomad"}).json()
    tasks = client.get("/api/tasks").json()
    assert created in tasks


def test_create_task_without_title_returns_422():
    response = client.post("/api/tasks", json={})
    assert response.status_code == 422
