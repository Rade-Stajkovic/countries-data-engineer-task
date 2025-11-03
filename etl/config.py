import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

DB_USER = os.getenv("POSTGRES_USER", "admin")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "admin")
DB_HOST = os.getenv("DB_HOST", "postgres")      
DB_PORT = os.getenv("HOST_PORT", "5432")           
DB_NAME = os.getenv("POSTGRES_DB", "stgedw")
DB_SCHEMA = os.getenv("POSTGRES_SCHEMA", "public")
DB_TABLE = os.getenv("POSTGRES_TABLE", "countries")

API_URL = os.getenv("API_URL", "https://restcountries.com/v3.1/all")
API_FIELDS = os.getenv(
    "API_FIELDS",
    "name,cca3,capital,region,subregion,area,population,flags,languages,currencies"
)

def get_engine():
    database_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    return create_engine(database_url, pool_pre_ping=True, pool_size=5, max_overflow=5)
