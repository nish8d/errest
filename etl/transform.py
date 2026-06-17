import ast
import math
import pandas as pd
from typing import Any


def parse_nested(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    if not isinstance(value, str):
        return value
    value = value.strip()
    if not value or value == "-":
        return None
    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return None


def clean_df(df: pd.DataFrame) -> pd.DataFrame:
    return df.where(pd.notna(df), None)


def transform_weapons(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df = df.rename(columns={"scalesWith": "scales_with", "requiredAttributes": "required_attributes"})
    for col in ["attack", "defence", "scales_with", "required_attributes"]:
        df[col] = df[col].apply(parse_nested)
    df["weight"] = pd.to_numeric(df["weight"], errors="coerce")
    return df


def transform_armors(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df = df.rename(columns={"dmgNegation": "dmg_negation"})
    for col in ["dmg_negation", "resistance"]:
        df[col] = df[col].apply(parse_nested)
    df["weight"] = pd.to_numeric(df["weight"], errors="coerce")
    return df


def transform_shields(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df = df.rename(columns={"scalesWith": "scales_with", "requiredAttributes": "required_attributes"})
    for col in ["attack", "defence", "scales_with", "required_attributes"]:
        df[col] = df[col].apply(parse_nested)
    df["weight"] = pd.to_numeric(df["weight"], errors="coerce")
    return df


def transform_ammos(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df = df.rename(columns={"attackPower": "attack_power"})
    df["attack_power"] = df["attack_power"].apply(parse_nested)
    df["passive"] = df["passive"].apply(lambda v: None if v == "-" else v)
    return df


def transform_bosses(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df = df.rename(columns={"healthPoints": "health_points"})
    df["drops"] = df["drops"].apply(parse_nested)
    return df


def transform_locations(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    if "Liurnia of the Lakes" in df.columns:
        df = df.drop(columns=["Liurnia of the Lakes"])
    return df


def transform_sorceries(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df["requires"] = df["requires"].apply(parse_nested)
    df["cost"] = pd.to_numeric(df["cost"], errors="coerce").astype("Int64")
    df["slots"] = pd.to_numeric(df["slots"], errors="coerce").astype("Int64")
    return df


def transform_incantations(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df["requires"] = df["requires"].apply(parse_nested)
    df["cost"] = pd.to_numeric(df["cost"], errors="coerce").astype("Int64")
    df["slots"] = pd.to_numeric(df["slots"], errors="coerce").astype("Int64")
    return df


def transform_items(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df = df.rename(columns={"obtainedFrom": "obtained_from"})
    return df


def transform_classes(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df["stats"] = df["stats"].apply(parse_nested)
    return df


def transform_spirits(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df = df.rename(columns={"fpCost": "fp_cost", "hpCost": "hp_cost"})
    df["fp_cost"] = pd.to_numeric(df["fp_cost"], errors="coerce").astype("Int64")
    df["hp_cost"] = pd.to_numeric(df["hp_cost"], errors="coerce").astype("Int64")
    return df


def transform_talismans(df: pd.DataFrame) -> pd.DataFrame:
    return clean_df(df)


def transform_ashes(df: pd.DataFrame) -> pd.DataFrame:
    return clean_df(df)


def transform_npcs(df: pd.DataFrame) -> pd.DataFrame:
    return clean_df(df)


def transform_creatures(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_df(df)
    df["drops"] = df["drops"].apply(parse_nested)
    return df


TRANSFORMERS = {
    "ammos": transform_ammos,
    "armors": transform_armors,
    "ashes": transform_ashes,
    "bosses": transform_bosses,
    "classes": transform_classes,
    "creatures": transform_creatures,
    "incantations": transform_incantations,
    "items": transform_items,
    "locations": transform_locations,
    "npcs": transform_npcs,
    "shields": transform_shields,
    "sorceries": transform_sorceries,
    "spirits": transform_spirits,
    "talismans": transform_talismans,
    "weapons": transform_weapons,
}


def transform_all(dataframes: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    return {name: TRANSFORMERS[name](df) for name, df in dataframes.items()}
