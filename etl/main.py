import logging
from logging.handlers import RotatingFileHandler
import sys
import pandas as pd
import os
from sqlalchemy.exc import SQLAlchemyError

from .config import get_engine, DB_TABLE
from .extract_data import extract_data
from .validate_and_transform_data import (
    validate_raw_payload,
    transform_data,
    validate_data,
)

LOG_DIR = "/app/logs" 
LOG_FILE = os.path.join(LOG_DIR, "etl.log")

os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        RotatingFileHandler(LOG_FILE, maxBytes=5_000_000, backupCount=3, encoding="utf-8")
    ],
)

logger = logging.getLogger("etl")

def main():
    logger.info("ETL process started")

    try:
        raw = extract_data()

        raw_valid = validate_raw_payload(raw)

        df: pd.DataFrame = transform_data(raw_valid)

        required_cols = ["cca3", "name_common", "region", "population"]
        if not validate_data(df, unique_key="cca3", required_columns=required_cols):
            logger.error("Validation failed (empty dataset). Exiting.")
            sys.exit(2)

        engine = get_engine()
        from .load_data import load_data  
        load_data(df, engine, DB_TABLE)

        logger.info("ETL pipeline completed successfully!")
        sys.exit(0)

    except (ValueError, SQLAlchemyError) as e:
        logger.exception(f"ETL failed due to data or database error: {e}")
        sys.exit(2)
    except Exception as e:
        logger.exception(f"Unexpected error occurred during ETL: {e}")
        sys.exit(1)
    finally:
        logger.info("ETL process finished")

if __name__ == "__main__":
    main()
