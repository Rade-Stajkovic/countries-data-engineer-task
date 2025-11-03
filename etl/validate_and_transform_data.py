import logging
from typing import Any, Dict, List
import pandas as pd

logger = logging.getLogger(__name__)

# Validate data before transformation
def validate_raw_payload(raw: list[dict]) -> list[dict]:
    if not isinstance(raw, list):
        raise ValueError("Raw payload must be a list of dicts.")

    required_top_keys = ["cca3", "name", "flags", "region"]
    valid, invalid = [], 0

    for rec in raw:
        if not isinstance(rec, dict):
            invalid += 1
            continue
        if not all(k in rec for k in required_top_keys):
            invalid += 1
            continue
        if not isinstance(rec.get("name"), dict) or "common" not in rec["name"]:
            invalid += 1
            continue
        valid.append(rec)

    if invalid:
        logger.warning(f"Filtered out {invalid} invalid raw records during pre-validation.")
    logger.info(f"Raw payload validation passed: {len(valid)} records.")
    return valid

def transform_data(valid_raw: list[dict]) -> pd.DataFrame:
    rows: list[dict] = []

    for rec in valid_raw:
        try:
            name_obj = rec.get("name") or {}
            flags_obj = rec.get("flags") or {}
            cap = rec.get("capital")

            currencies = rec.get("currencies") or {}
            if isinstance(currencies, dict):
                flat_currencies = []
                for cur in currencies.values():
                    if isinstance(cur, dict):
                        flat_currencies.append({
                            "name": cur.get("name"),
                            "symbol": cur.get("symbol")
                        })
                currencies = flat_currencies

            record = {
                "cca3": rec.get("cca3"),
                "name_common": name_obj.get("common"),
                "name_official": name_obj.get("official"),
                "capital": (cap[0] if isinstance(cap, (list, tuple)) and cap else None),
                "region": rec.get("region"),
                "subregion": rec.get("subregion"),
                "area": rec.get("area"),
                "population": rec.get("population"),
                "flag_png": flags_obj.get("png"),
                "flag_svg": flags_obj.get("svg"),
                "languages": rec.get("languages") or {},
                "currencies": currencies, 
            }
            rows.append(record)
        except Exception as e:
            logger.warning(f"Skiping malformed record (cca3={rec.get('cca3')}): {e}")

    df = pd.DataFrame(rows)
    logger.info(f"Transformed {len(df)} records.")
    return df


# Validate data after transformation
def validate_data(df: pd.DataFrame, unique_key: str, required_columns: list[str]) -> bool:
    logger.info("Starting data validation...")

    if df.empty:
        logger.warning("DataFrame is empty. Nothing to load.")
        return False

    missing_cols = [c for c in required_columns if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    if not pd.Series(df[unique_key]).is_unique:
        raise ValueError(f"Primary key constraint violated in column '{unique_key}'")

    if df[required_columns].isnull().any().any():
        null_cols = df[required_columns].columns[df[required_columns].isnull().any()].tolist()
        raise ValueError(f"Null values found in columns: {null_cols}")

    if "population" in df.columns and (df["population"] < 0).any():
        raise ValueError("Invalid poplation values found (negative numbers).")

    logger.info("Data validation passed successfully.")
    return True
