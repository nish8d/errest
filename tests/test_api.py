import pytest


@pytest.fixture
def sample_weapon(client):
    response = client.post("/weapons", json={
        "name": "Test Sword",
        "category": "TestSword",
        "weight": 3.5,
        "attack": [{"name": "Phy", "amount": 100}],
    })
    assert response.status_code == 201
    data = response.json()
    yield data
    client.delete(f"/weapons/{data['id']}")


# --- GET /weapons ---

def test_list_weapons_returns_200(client):
    response = client.get("/weapons")
    assert response.status_code == 200


def test_list_weapons_has_paginated_shape(client):
    body = client.get("/weapons").json()
    assert "data" in body
    assert "total" in body
    assert "limit" in body
    assert "offset" in body


def test_list_weapons_default_limit_is_20(client):
    assert client.get("/weapons").json()["limit"] == 20


def test_list_weapons_filter_by_name(client, sample_weapon):
    data = client.get("/weapons?name=Test Sword").json()["data"]
    assert any(w["id"] == sample_weapon["id"] for w in data)


def test_list_weapons_filter_by_category(client, sample_weapon):
    data = client.get(f"/weapons?category={sample_weapon['category']}").json()["data"]
    assert any(w["id"] == sample_weapon["id"] for w in data)
    assert all(w["category"] == sample_weapon["category"] for w in data)


def test_list_weapons_filter_by_min_weight(client, sample_weapon):
    data = client.get("/weapons?min_weight=3.0").json()["data"]
    assert all(w["weight"] >= 3.0 for w in data if w["weight"] is not None)


# --- GET /weapons/{id} ---

def test_get_weapon_by_id_returns_correct_weapon(client, sample_weapon):
    response = client.get(f"/weapons/{sample_weapon['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Test Sword"


def test_get_weapon_nonexistent_id_returns_404(client):
    assert client.get("/weapons/does-not-exist").status_code == 404


# --- POST /weapons ---

def test_create_weapon_returns_201(client):
    response = client.post("/weapons", json={"name": "New Axe", "category": "Axe", "weight": 4.0})
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "New Axe"
    assert "id" in body
    client.delete(f"/weapons/{body['id']}")


# --- PUT /weapons/{id} ---

def test_update_weapon(client, sample_weapon):
    response = client.put(f"/weapons/{sample_weapon['id']}", json={"name": "Updated Sword", "category": "TestSword", "weight": 3.5})
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Sword"


def test_update_nonexistent_weapon_returns_404(client):
    assert client.put("/weapons/does-not-exist", json={"name": "Ghost"}).status_code == 404


# --- DELETE /weapons/{id} ---

def test_delete_weapon_returns_204(client):
    weapon_id = client.post("/weapons", json={"name": "Temp Sword"}).json()["id"]
    assert client.delete(f"/weapons/{weapon_id}").status_code == 204


def test_delete_nonexistent_weapon_returns_404(client):
    assert client.delete("/weapons/does-not-exist").status_code == 404
