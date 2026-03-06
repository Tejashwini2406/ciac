"""Database migration utility using Alembic.

Provides functions to run Alembic migrations at startup without requiring
CLI invocation. Useful for containerized deployments.
"""
import logging
import os
from pathlib import Path

from alembic import command
from alembic.config import Config

logger = logging.getLogger(__name__)

# Path to alembic directory (assumes it's in the repo root)
ALEMBIC_DIR = Path(__file__).parent.parent / "alembic"
ALEMBIC_INI = Path(__file__).parent.parent / "alembic.ini"


def get_alembic_config() -> Config:
    """Create and return an Alembic config instance."""
    if not ALEMBIC_INI.exists():
        raise FileNotFoundError(f"alembic.ini not found at {ALEMBIC_INI}")
    
    cfg = Config(str(ALEMBIC_INI))
    cfg.set_main_option("sqlalchemy.url", os.environ.get(
        "POSTGRES_URL",
        "postgresql://postgres:postgres@localhost:5432/ciac"
    ))
    return cfg


def run_migrations(upgrade_target: str = "head"):
    """Run Alembic migrations up to target revision.
    
    Args:
        upgrade_target: Target revision (default: 'head')
    
    Returns:
        True if successful, False otherwise
    """
    try:
        cfg = get_alembic_config()
        command.upgrade(cfg, upgrade_target)
        logger.info(f"Alembic migrations completed: {upgrade_target}")
        return True
    except Exception as e:
        logger.error(f"Alembic migration failed: {e}")
        return False


def init_migrations_if_needed():
    """Check if alembic folder exists; if not, skip migrations gracefully.
    
    For quick demos, we use Base.metadata.create_all in database.py.
    For production, ensure Alembic is initialized before running migrations.
    """
    if not ALEMBIC_DIR.exists():
        logger.info("Alembic directory not found; skipping migrations")
        return False
    
    # Try to run migrations; if it fails, we fall back to metadata.create_all
    return run_migrations()
