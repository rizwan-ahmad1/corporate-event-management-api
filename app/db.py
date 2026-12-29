
"""
Database configuration and asynchronous session management.
"""

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

from sqlalchemy.orm import DeclarativeBase

from app.config import settings


# Create asynchronous database engine.
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,
    pool_pre_ping=True
)


# Create asynchronous session factory.
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy database models."""

    pass


async def get_db():
    """
    Provide an asynchronous database session.

    The session is automatically closed after
    the request has been processed.
    """

    async with AsyncSessionLocal() as session:
        yield session
