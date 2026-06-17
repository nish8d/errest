import pandas as pd
import pytest
from etl.transform import (
    parse_nested,
    transform_weapons,
    transform_armors,
    transform_ammos,
    transform_locations,
    transform_classes,
    transform_spirits,
    transform_all,
)


# --- parse_nested ---

def test_parse_nested_list_string():
    raw = "[{'name': 'Phy', 'amount': 113}, {'name': 'Fire', 'amount': 0}]"
    result = parse_nested(raw)
    assert result == [{"name": "Phy", "amount": 113}, {"name": "Fire", "amount": 0}]


def test_parse_nested_dict_string():
    raw = "{'level': '7', 'vigor': '14'}"
    result = parse_nested(raw)
    assert result == {"level": "7", "vigor": "14"}


def test_parse_nested_dash_returns_none():
    assert parse_nested("-") is None


def test_parse_nested_nan_returns_none():
    assert parse_nested(float("nan")) is None


def test_parse_nested_none_returns_none():
    assert parse_nested(None) is None


def test_parse_nested_empty_string_returns_none():
    assert parse_nested("") is None


def test_parse_nested_invalid_string_returns_none():
    assert parse_nested("not valid python") is None


# --- transform_weapons ---

def test_transform_weapons_renames_columns():
    df = pd.DataFrame([{
        "id": "w1", "name": "Sword", "image": None, "description": None,
        "attack": "[{'name': 'Phy', 'amount': 100}]",
        "defence": "[{'name': 'Phy', 'amount': 42}]",
        "scalesWith": "[{'name': 'Str', 'scaling': 'D'}]",
        "requiredAttributes": "[{'name': 'Str', 'amount': 10}]",
        "category": "Sword", "weight": "3.5"
    }])
    result = transform_weapons(df)
    assert "scales_with" in result.columns
    assert "required_attributes" in result.columns
    assert "scalesWith" not in result.columns
    assert "requiredAttributes" not in result.columns


def test_transform_weapons_parses_nested_columns():
    df = pd.DataFrame([{
        "id": "w1", "name": "Sword", "image": None, "description": None,
        "attack": "[{'name': 'Phy', 'amount': 100}]",
        "defence": "[{'name': 'Phy', 'amount': 42}]",
        "scalesWith": "[{'name': 'Str', 'scaling': 'D'}]",
        "requiredAttributes": "[{'name': 'Str', 'amount': 10}]",
        "category": "Sword", "weight": "3.5"
    }])
    result = transform_weapons(df)
    assert result.iloc[0]["attack"] == [{"name": "Phy", "amount": 100}]
    assert result.iloc[0]["scales_with"] == [{"name": "Str", "scaling": "D"}]


def test_transform_weapons_casts_weight():
    df = pd.DataFrame([{
        "id": "w1", "name": "Sword", "image": None, "description": None,
        "attack": None, "defence": None,
        "scalesWith": None, "requiredAttributes": None,
        "category": "Sword", "weight": "3.5"
    }])
    result = transform_weapons(df)
    assert result.iloc[0]["weight"] == 3.5


# --- transform_armors ---

def test_transform_armors_renames_dmg_negation():
    df = pd.DataFrame([{
        "id": "a1", "name": "Helm", "image": None, "description": None,
        "category": "Helm",
        "dmgNegation": "[{'name': 'Phy', 'amount': 5}]",
        "resistance": "[{'name': 'Immunity', 'amount': 10}]",
        "weight": "2.0"
    }])
    result = transform_armors(df)
    assert "dmg_negation" in result.columns
    assert "dmgNegation" not in result.columns
    assert result.iloc[0]["dmg_negation"] == [{"name": "Phy", "amount": 5}]


# --- transform_ammos ---

def test_transform_ammos_converts_dash_passive_to_none():
    df = pd.DataFrame([{
        "id": "am1", "name": "Arrow", "image": None, "description": None,
        "type": "Pierce",
        "attackPower": "[{'name': 'physical', 'amount': 10}]",
        "passive": "-"
    }])
    result = transform_ammos(df)
    assert result.iloc[0]["passive"] is None


def test_transform_ammos_keeps_non_dash_passive():
    df = pd.DataFrame([{
        "id": "am1", "name": "Arrow", "image": None, "description": None,
        "type": "Pierce",
        "attackPower": "[{'name': 'physical', 'amount': 10}]",
        "passive": "Causes blood loss build up (55)"
    }])
    result = transform_ammos(df)
    assert result.iloc[0]["passive"] == "Causes blood loss build up (55)"


# --- transform_locations ---

def test_transform_locations_drops_malformed_column():
    df = pd.DataFrame([{
        "id": "l1", "name": "Bridge", "image": None, "region": "Limgrave",
        "description": "A bridge",
        "Liurnia of the Lakes": None
    }])
    result = transform_locations(df)
    assert "Liurnia of the Lakes" not in result.columns
    assert "id" in result.columns
    assert "name" in result.columns


# --- transform_classes ---

def test_transform_classes_parses_stats_dict():
    df = pd.DataFrame([{
        "id": "c1", "name": "Hero", "image": None,
        "description": "A hero",
        "stats": "{'level': '7', 'vigor': '14', 'mind': '9'}"
    }])
    result = transform_classes(df)
    assert result.iloc[0]["stats"] == {"level": "7", "vigor": "14", "mind": "9"}


# --- transform_spirits ---

def test_transform_spirits_renames_cost_columns():
    df = pd.DataFrame([{
        "id": "s1", "name": "Spirit", "image": None, "description": None,
        "fpCost": "53", "hpCost": "0", "effect": "Summons spirit"
    }])
    result = transform_spirits(df)
    assert "fp_cost" in result.columns
    assert "hp_cost" in result.columns
    assert result.iloc[0]["fp_cost"] == 53
    assert result.iloc[0]["hp_cost"] == 0


# --- transform_all ---

def test_transform_all_returns_all_entities():
    stubs = {
        "weapons": pd.DataFrame([{"id": "w1", "name": "Sword", "image": None, "description": None,
            "attack": None, "defence": None, "scalesWith": None, "requiredAttributes": None,
            "category": None, "weight": None}]),
        "armors": pd.DataFrame([{"id": "a1", "name": "Helm", "image": None, "description": None,
            "category": None, "dmgNegation": None, "resistance": None, "weight": None}]),
        "ashes": pd.DataFrame([{"id": "ash1", "name": "Ash", "image": None, "description": None,
            "affinity": None, "skill": None}]),
        "bosses": pd.DataFrame([{"id": "b1", "name": "Boss", "image": None, "region": None,
            "description": None, "location": None, "drops": None, "healthPoints": None}]),
        "classes": pd.DataFrame([{"id": "cl1", "name": "Hero", "image": None, "description": None,
            "stats": None}]),
        "creatures": pd.DataFrame([{"id": "cr1", "name": "Bat", "image": None, "description": None,
            "location": None, "drops": None}]),
        "incantations": pd.DataFrame([{"id": "i1", "name": "Inc", "image": None, "description": None,
            "type": None, "cost": None, "slots": None, "effects": None, "requires": None}]),
        "items": pd.DataFrame([{"id": "it1", "name": "Item", "image": None, "description": None,
            "type": None, "effect": None, "obtainedFrom": None}]),
        "locations": pd.DataFrame([{"id": "lo1", "name": "Loc", "image": None, "region": None,
            "description": None}]),
        "npcs": pd.DataFrame([{"id": "n1", "name": "NPC", "image": None, "quote": None,
            "location": None, "role": None}]),
        "shields": pd.DataFrame([{"id": "sh1", "name": "Shield", "image": None, "description": None,
            "attack": None, "defence": None, "scalesWith": None, "requiredAttributes": None,
            "category": None, "weight": None}]),
        "sorceries": pd.DataFrame([{"id": "so1", "name": "Sorc", "image": None, "description": None,
            "type": None, "cost": None, "slots": None, "effects": None, "requires": None}]),
        "spirits": pd.DataFrame([{"id": "sp1", "name": "Spirit", "image": None, "description": None,
            "fpCost": None, "hpCost": None, "effect": None}]),
        "talismans": pd.DataFrame([{"id": "t1", "name": "Tal", "image": None, "description": None,
            "effect": None}]),
        "ammos": pd.DataFrame([{"id": "am1", "name": "Arrow", "image": None, "description": None,
            "type": None, "attackPower": None, "passive": None}]),
    }
    result = transform_all(stubs)
    assert set(result.keys()) == set(stubs.keys())
