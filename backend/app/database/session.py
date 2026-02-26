from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config.settings import get_settings


settings = get_settings()

# Python 3.14 + psycopg2 on Windows may fail with UnicodeDecodeError.
# Normalize to psycopg3 driver while preserving existing env format.
database_url = settings.database_url.replace("postgresql+psycopg2://", "postgresql+psycopg://")

engine = create_engine(database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
