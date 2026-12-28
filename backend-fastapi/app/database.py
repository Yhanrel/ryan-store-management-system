"""SQLAlchemy engine, session factory and the get_db dependency."""
from collections.abc import Generator

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings


class Base(DeclarativeBase):
    pass


engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 5, "read_timeout": 15, "write_timeout": 15},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    if len(settings.jwt_secret.encode()) < 32:
        raise HTTPException(503, "Set RYAN_JWT_SECRET to a random secret of at least 32 characters.")
    if settings.env.lower() == "production" and (settings.db_user == "root" or not settings.db_password):
        raise HTTPException(503, "Production requires a dedicated MySQL user with a non-empty password.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  # anything not committed is rolled back
