import base64

import pytest

import app as shop


def auth(username="admin", password="admin123"):
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(shop, "DB_FILE", tmp_path / "test.db")
    shop.init_db()
    shop.app.config["TESTING"] = True
    with shop.app.test_client() as c:
        yield c


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_auth_required(client):
    response = client.get("/items")
    assert response.status_code == 401
    assert "WWW-Authenticate" in response.headers


def test_wrong_password(client):
    assert client.get("/items", headers=auth("admin", "bad")).status_code == 401


def test_get_items(client):
    response = client.get("/items", headers=auth())
    assert response.status_code == 200
    assert len(response.get_json()) == len(shop.DEFAULT_ITEMS)


def test_get_item(client):
    response = client.get("/items/1", headers=auth("student", "qwerty"))
    assert response.status_code == 200
    assert response.get_json()["name"] == "T-shirt"


def test_get_missing_item(client):
    assert client.get("/items/999", headers=auth()).status_code == 404


def test_create_item(client):
    item = {"name": "Hoodie", "price": 1500, "color": "grey", "weight": 0.6, "quantity": 12}
    response = client.post("/items", json=item, headers=auth())
    assert response.status_code == 201
    assert response.get_json() == {"id": 5, **item}


@pytest.mark.parametrize("body", [
    {"name": "Bag", "price": "cheap", "color": "red", "weight": 1},
    {"name": "Bag", "color": "red", "weight": 1},
    {"name": "Bag", "price": -1, "color": "red", "weight": 1},
    {"name": "Bag", "price": 1, "color": "red", "weight": 1, "size": "M"},
])
def test_create_invalid(client, body):
    assert client.post("/items", json=body, headers=auth()).status_code == 400


def test_update_item(client):
    response = client.put("/items/1", json={"price": 399.99}, headers=auth())
    assert response.status_code == 200
    assert response.get_json()["price"] == 399.99


def test_update_many(client):
    body = [{"id": 2, "price": 1100}, {"id": 3, "color": "white"}]
    response = client.put("/items", json=body, headers=auth())
    assert response.status_code == 200
    assert [i["id"] for i in response.get_json()] == [2, 3]


def test_update_many_unknown_id(client):
    response = client.put("/items", json=[{"id": 99, "price": 1}], headers=auth())
    assert response.status_code == 404


def test_delete_item(client):
    assert client.delete("/items/4", headers=auth()).status_code == 200
    assert client.get("/items/4", headers=auth()).status_code == 404


def test_delete_all(client):
    response = client.delete("/items", headers=auth())
    assert response.get_json() == {"deleted": 4}
    assert client.get("/items", headers=auth()).get_json() == []


def test_post_on_item_not_allowed(client):
    assert client.post("/items/1", json={}, headers=auth()).status_code == 405
