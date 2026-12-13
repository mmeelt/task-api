import pytest

from app import main


@pytest.fixture
def client():
    main.TASKS.clear()
    main.app.config["TESTING"] = True
    with main.app.test_client() as c:
        yield c


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_create_and_get_task(client):
    res = client.post("/tasks", json={"title": "Write Dockerfile"})
    assert res.status_code == 201
    task = res.get_json()
    assert task["title"] == "Write Dockerfile" and task["done"] is False
    assert client.get(f"/tasks/{task['id']}").get_json() == task


def test_list_tasks(client):
    client.post("/tasks", json={"title": "a"})
    client.post("/tasks", json={"title": "b"})
    assert len(client.get("/tasks").get_json()) == 2


def test_update_task(client):
    tid = client.post("/tasks", json={"title": "x"}).get_json()["id"]
    res = client.put(f"/tasks/{tid}", json={"done": True})
    assert res.status_code == 200 and res.get_json()["done"] is True


def test_delete_task(client):
    tid = client.post("/tasks", json={"title": "x"}).get_json()["id"]
    assert client.delete(f"/tasks/{tid}").status_code == 204
    assert client.get(f"/tasks/{tid}").status_code == 404


@pytest.mark.parametrize("body", [None, {}, {"title": "  "}, {"title": "ok", "done": "yes"}])
def test_create_validation(client, body):
    assert client.post("/tasks", json=body).status_code == 400


def test_not_found(client):
    assert client.get("/tasks/unknown").status_code == 404
    assert client.put("/tasks/unknown", json={"done": True}).status_code == 404
    assert client.delete("/tasks/unknown").status_code == 404
    assert client.get("/nope").status_code == 404


def test_security_headers_and_request_id(client):
    res = client.get("/health", headers={"X-Request-ID": "abc-123"})
    assert res.headers["X-Request-ID"] == "abc-123"
    assert res.headers["X-Content-Type-Options"] == "nosniff"


def test_metrics_exposed(client):
    client.get("/health")
    body = client.get("/metrics").get_data(as_text=True)
    assert "http_requests_total" in body
    assert "http_request_duration_seconds_bucket" in body
