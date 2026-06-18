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
     "create": {"name": "Test Sorcery", "type": "TestType", "cost": 20},
     "update": {"name": "Updated Sorcery"},
     "filters": [("min_cost", 10), ("type", "TestType")]},
    {"prefix": "incantations",
     "create": {"name": "Test Incantation", "type": "TestType", "cost": 25},
     "update": {"name": "Updated Incantation"},
     "filters": [("min_cost", 10), ("type", "TestType")]},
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


# --- Region filter is exact, not substring (verifies A3) ---

def test_region_filter_is_exact(client):
    a = client.post("/bosses", json={"name": "RX Boss", "region": "RegionExact"}).json()
    b = client.post("/bosses", json={"name": "RY Boss", "region": "RegionExactExtra"}).json()
    try:
        data = client.get("/bosses", params={"region": "RegionExact"}).json()["data"]
        ids = [row["id"] for row in data]
        assert a["id"] in ids
        assert b["id"] not in ids
    finally:
        client.delete(f"/bosses/{a['id']}")
        client.delete(f"/bosses/{b['id']}")


# --- Pagination is stable and offset/limit slice the ordered set (verifies A2) ---

def test_pagination_stable_offset_limit(client):
    ids = [client.post("/weapons", json={"name": f"Pag {i}"}).json()["id"] for i in range(3)]
    try:
        full = client.get("/weapons", params={"limit": 100, "offset": 0}).json()
        order = [w["id"] for w in full["data"]]
        page = client.get("/weapons", params={"limit": 2, "offset": 1}).json()["data"]
        assert [w["id"] for w in page] == order[1:3]
        # total is independent of the page window
        t_small = client.get("/weapons", params={"limit": 1}).json()["total"]
        t_big = client.get("/weapons", params={"limit": 100}).json()["total"]
        assert t_small == t_big
        # limit caps the page size
        assert len(client.get("/weapons", params={"limit": 1}).json()["data"]) == 1
    finally:
        for i in ids:
            client.delete(f"/weapons/{i}")


# --- PUT replaces the whole record; omitted optional fields become null (verifies A1) ---

def test_put_replaces_omitted_fields_with_null(client):
    created = client.post(
        "/weapons", json={"name": "Replace Me", "category": "Cat", "weight": 5.0}
    ).json()
    try:
        resp = client.put(f"/weapons/{created['id']}", json={"name": "Replace Me"})
        assert resp.status_code == 200
        body = resp.json()
        assert body["name"] == "Replace Me"
        assert body["category"] is None
        assert body["weight"] is None
    finally:
        client.delete(f"/weapons/{created['id']}")


# --- Filters exclude non-matching records (falsifiability) ---

def test_category_filter_excludes_nonmatching(client):
    match = client.post("/weapons", json={"name": "Cat Match", "category": "MatchCat"}).json()
    other = client.post("/weapons", json={"name": "Cat Other", "category": "OtherCat"}).json()
    try:
        data = client.get("/weapons", params={"category": "MatchCat"}).json()["data"]
        ids = [w["id"] for w in data]
        assert match["id"] in ids
        assert other["id"] not in ids
    finally:
        client.delete(f"/weapons/{match['id']}")
        client.delete(f"/weapons/{other['id']}")


# --- max_weight / max_cost upper-bound filters ---

def test_max_weight_filter(client):
    light = client.post("/weapons", json={"name": "Light", "weight": 1.0}).json()
    heavy = client.post("/weapons", json={"name": "Heavy", "weight": 50.0}).json()
    try:
        ids = [w["id"] for w in client.get("/weapons", params={"max_weight": 2.0}).json()["data"]]
        assert light["id"] in ids
        assert heavy["id"] not in ids
    finally:
        client.delete(f"/weapons/{light['id']}")
        client.delete(f"/weapons/{heavy['id']}")


def test_max_cost_filter(client):
    cheap = client.post("/sorceries", json={"name": "Cheap", "cost": 1}).json()
    pricey = client.post("/sorceries", json={"name": "Pricey", "cost": 99}).json()
    try:
        ids = [s["id"] for s in client.get("/sorceries", params={"max_cost": 10}).json()["data"]]
        assert cheap["id"] in ids
        assert pricey["id"] not in ids
    finally:
        client.delete(f"/sorceries/{cheap['id']}")
        client.delete(f"/sorceries/{pricey['id']}")


# --- JSONB round-trips through the API unchanged ---

def test_jsonb_round_trip(client):
    payload = {"name": "JSON Weapon", "attack": [{"name": "Phy", "amount": 113}]}
    created = client.post("/weapons", json=payload).json()
    try:
        got = client.get(f"/weapons/{created['id']}").json()
        assert got["attack"] == [{"name": "Phy", "amount": 113}]
    finally:
        client.delete(f"/weapons/{created['id']}")


# --- 422 validation ---

def test_create_missing_name_returns_422(client):
    assert client.post("/weapons", json={}).status_code == 422


def test_create_wrong_type_returns_422(client):
    assert client.post("/weapons", json={"name": "X", "weight": "heavy"}).status_code == 422


def test_list_limit_zero_returns_422(client):
    assert client.get("/weapons", params={"limit": 0}).status_code == 422


# --- Health check & CORS ---

def test_health_returns_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_health_degraded_returns_503():
    from fastapi.testclient import TestClient
    from api.main import app
    from db.connection import get_db

    class _BadSession:
        def execute(self, *args, **kwargs):
            raise RuntimeError("database unreachable")

    def _bad_db():
        yield _BadSession()

    app.dependency_overrides[get_db] = _bad_db
    try:
        with TestClient(app) as c:
            resp = c.get("/health")
        assert resp.status_code == 503
        assert resp.json()["status"] == "degraded"
    finally:
        app.dependency_overrides.clear()


def test_cors_header_present(client):
    resp = client.get("/weapons", headers={"Origin": "http://example.com"})
    assert resp.headers.get("access-control-allow-origin") in ("*", "http://example.com")
