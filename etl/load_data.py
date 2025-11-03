import logging
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.dialects.postgresql import JSONB

logger = logging.getLogger(__name__)

def load_data(df: pd.DataFrame, engine: Engine, table_name: str) -> None:
    if df.empty:
        logger.warning("No data to load. Skipping database operation.")
        return

    temp_table = f"{table_name}_staging"

    dtype_map = {}
    if "languages" in df.columns:
        dtype_map["languages"] = JSONB
    if "currencies" in df.columns:
        dtype_map["currencies"] = JSONB

    logger.info(f"Writing {len(df)} records to staging table '{temp_table}'...")

    df.to_sql(temp_table, engine, if_exists="replace", index=False, dtype=dtype_map, method="multi")

    cols = list(df.columns)
    if "cca3" not in cols:
        raise ValueError("Transformed DataFrame must include 'cca3' as the natural key.")
    non_pk_cols = [c for c in cols if c != "cca3"]

    set_clause = ", ".join([f"{c}=EXCLUDED.{c}" for c in non_pk_cols])
    col_list = ", ".join(cols)

    upsert_sql = f"""
        INSERT INTO {table_name} ({col_list})
        SELECT {col_list} FROM {temp_table}
        ON CONFLICT (cca3) DO UPDATE
        SET {set_clause};
        DROP TABLE IF EXISTS {temp_table};
    """

    try:
        with engine.begin() as conn:
            logger.info(f"Upserting into '{table_name}' (conflict target: cca3)...")
            conn.execute(text(upsert_sql))
            logger.info("Upsert completed successfully.")
    except SQLAlchemyError:
        logger.exception("Database error during data load.")
        raise
    except Exception:
        logger.exception("Unexpected error during data load.")
        raise
