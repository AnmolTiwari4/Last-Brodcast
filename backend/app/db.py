from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import sqlalchemy_database_url

engine = create_engine(sqlalchemy_database_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
