import pytest

# Each entry declares only what is unique to an entity. Shared parametrized
# tests below cover the common CRUD + pagination contract for all 15.
# "filters" is optional: omitted means the route exposes only name search.
ENTITY_CONFIGS = [
    {"prefix": "weapons",
     "create": {"name": "Test Weapon", "category": "TestCat", "weight": 3.5},
     "update": {"name": "Updated Weapon"},
     "filters": [("category", "TestCat"), ("min_weight", 3.0)]},
    {"prefix": "armors",
     "create": {"name": "Test Armor", "category": "TestCat", "weight": 2.0},
     "update": {"name": "Updated Armor"},
     "filters": [("category", "TestCat"), ("min_weight", 1.5)]},
    {"prefix": "shields",
     "create": {"name": "Test Shield", "category": "TestCat", "weight": 4.0},
     "update": {"name": "Updated Shield"},
     "filters": [("category", "TestCat"), ("min_weight", 3.0)]},
    {"prefix": "ammos",
     "create": {"name": "Test Ammo", "type": "TestType"},
     "update": {"name": "Updated Ammo"},
     "filters": [("type", "TestType")]},
    {"prefix": "items",
     "create": {"name": "Test Item", "type": "TestType"},
     "update": {"name": "Updated Item"},
     "filters": [("type", "TestType")]},
    {"prefix": "ashes",
     "create": {"name": "Test Ash", "affinity": "TestAffinity"},
     "update": {"name": "Updated Ash"},
     "filters": [("affinity", "TestAffinity")]},
    {"prefix": "bosses",
     "create": {"name": "Test Boss", "region": "TestRegion"},
     "update": {"name": "Updated Boss"},
     "filters": [("region", "TestRegion")]},
    {"prefix": "locations",
     "create": {"name": "Test Location", "region": "TestRegion"},
     "update": {"name": "Updated Location"},
     "filters": [("region", "TestRegion")]},
    {"prefix": "sorceries",
     "create": {"name": "Test Sorcery", "cost": 20},
     "update": {"name": "Updated Sorcery"},
     "filters": [("min_cost", 10)]},
    {"prefix": "incantations",
     "create": {"name": "Test Incantation", "cost": 25},
     "update": {"name": "Updated Incantation"},
     "filters": [("min_cost", 10)]},
    {"prefix": "classes",
     "create": {"name": "Test Class"},
     "update": {"name": "Updated Class"}},
    {"prefix": "creatures",
     "create": {"name": "Test Creature"},
     "update": {"name": "Updated Creature"}},
    {"prefix": "npcs",
     "create": {"name": "Test NPC"},
     "update": {"name": "Updated NPC"}},
    {"prefix": "spirits",
     "create": {"name": "Test Spirit"},
     "update": {"name": "Updated Spirit"}},
    {"prefix": "talismans",
     "create": {"name": "Test Talisman"},
     "update": {"name": "Updated Talisman"}},
]

IDS = [c["prefix"] for c in ENTITY_CONFIGS]

# Flattened (config, param, value) triples for entities that expose filters.
FILTER_CASES = [
    (c, param, value)
    for c in ENTITY_CONFIGS
    if c.get("filters")
    for (param, value) in c["filters"]
]
FILTER_IDS = [f"{c['prefix']}-{param}" for (c, param, value) in FILTER_CASES]


@pytest.fixture
def created(client, request):
    """Create one record for request.param's config; delete it on teardown."""
    cfg = request.param
    resp = client.post(f"/{cfg['prefix']}", json=cfg["create"])
    assert resp.status_code == 201, resp.text
    item = resp.json()
    yield cfg, item
    client.delete(f"/{cfg['prefix']}/{item['id']}")


# --- List / pagination shape (no record needed) ---

@pytest.mark.parametrize("cfg", ENTITY_CONFIGS, ids=IDS)
def test_list_returns_200_and_paginated_shape(client, cfg):
    resp = client.get(f"/{cfg['prefix']}")
    assert resp.status_code == 200
    body = resp.json()
    assert set(["data", "total", "limit", "offset"]).issubset(body.keys())
    assert body["limit"] == 20


# --- Create ---

@pytest.mark.parametrize("cfg", ENTITY_CONFIGS, ids=IDS)
def test_create_returns_201(client, cfg):
    resp = client.post(f"/{cfg['prefix']}", json=cfg["create"])
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body.get("id")
    assert body["name"] == cfg["create"]["name"]
    client.delete(f"/{cfg['prefix']}/{body['id']}")


# --- Get by id ---

@pytest.mark.parametrize("created", ENTITY_CONFIGS, indirect=True, ids=IDS)
def test_get_by_id(client, created):
    cfg, item = created
    resp = client.get(f"/{cfg['prefix']}/{item['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == item["id"]


@pytest.mark.parametrize("cfg", ENTITY_CONFIGS, ids=IDS)
def test_get_missing_returns_404(client, cfg):
    assert client.get(f"/{cfg['prefix']}/does-not-exist").status_code == 404


# --- Update ---

@pytest.mark.parametrize("created", ENTITY_CONFIGS, indirect=True, ids=IDS)
def test_update_reflects_change(client, created):
    cfg, item = created
    resp = client.put(f"/{cfg['prefix']}/{item['id']}", json=cfg["update"])
    assert resp.status_code == 200
    assert resp.json()["name"] == cfg["update"]["name"]


@pytest.mark.parametrize("cfg", ENTITY_CONFIGS, ids=IDS)
def test_update_missing_returns_404(client, cfg):
    resp = client.put(f"/{cfg['prefix']}/does-not-exist", json=cfg["update"])
    assert resp.status_code == 404


# --- Delete ---

@pytest.mark.parametrize("cfg", ENTITY_CONFIGS, ids=IDS)
def test_delete_then_get_404(client, cfg):
    resp = client.post(f"/{cfg['prefix']}", json=cfg["create"])
    assert resp.status_code == 201, resp.text
    item_id = resp.json()["id"]
    assert client.delete(f"/{cfg['prefix']}/{item_id}").status_code == 204
    assert client.get(f"/{cfg['prefix']}/{item_id}").status_code == 404


@pytest.mark.parametrize("cfg", ENTITY_CONFIGS, ids=IDS)
def test_delete_missing_returns_404(client, cfg):
    assert client.delete(f"/{cfg['prefix']}/does-not-exist").status_code == 404


# --- Name search (all 15) ---

@pytest.mark.parametrize("created", ENTITY_CONFIGS, indirect=True, ids=IDS)
def test_name_search_finds_record(client, created):
    cfg, item = created
    data = client.get(f"/{cfg['prefix']}", params={"name": item["name"]}).json()["data"]
    assert any(row["id"] == item["id"] for row in data)


# --- Entity-specific filters (only entities that declare them) ---

@pytest.mark.parametrize("cfg,param,value", FILTER_CASES, ids=FILTER_IDS)
def test_filter_finds_record(client, cfg, param, value):
    item = client.post(f"/{cfg['prefix']}", json=cfg["create"]).json()
    try:
        data = client.get(f"/{cfg['prefix']}", params={param: value}).json()["data"]
        assert any(row["id"] == item["id"] for row in data)
    finally:
        client.delete(f"/{cfg['prefix']}/{item['id']}")
