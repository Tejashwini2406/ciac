"""Database connection and utilities."""
import logging
from contextlib import asynccontextmanager

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()

# Async engine for async operations
engine = create_async_engine(
    settings.postgres_url.replace("postgresql://", "postgresql+asyncpg://"),
    echo=settings.postgres_echo,
    pool_size=20,
    max_overflow=0,
)

# Sync engine for migrations and sync operations
sync_engine = create_engine(
    settings.postgres_url,
    echo=settings.postgres_echo,
    pool_size=20,
    max_overflow=0,
)

# Session factory
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@asynccontextmanager
async def get_session():
    """Get async database session."""
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db():
    """Initialize database tables."""
    try:
        # Try Alembic migrations first; fall back to metadata.create_all
        from api.db_migrations import init_migrations_if_needed
        from api.db_models import Base as ORMBase

        # Attempt Alembic migrations
        if not init_migrations_if_needed():
            logger.info("Alembic migrations skipped; using metadata.create_all")
            ORMBase.metadata.create_all(bind=sync_engine)
        
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


async def close_db():
    """Close database connections."""
    await engine.dispose()
    logger.info("Database connections closed")
