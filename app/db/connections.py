
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base
from dotenv import load_dotenv
from urllib.parse import urlparse

load_dotenv()
DATABASEURL = os.getenv("DATABASE_URL")

if not DATABASEURL:
    raise RuntimeError("database url is missing")

parsed = urlparse(DATABASEURL)

print("Database driver:", parsed.scheme)
print("Database host:", parsed.hostname)
print("Database port:", parsed.port)
print("Database name:", parsed.path.lstrip("/"))

engine = create_engine(
    DATABASEURL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

