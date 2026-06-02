from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from config.settings import get_settings
from database.models import Base


# Global engine and session factory (lazy initialization)
_engine = None
_SessionLocal = None


def get_engine():
    """Get or create the database engine (lazy initialization)."""
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(
            f"sqlite:///{settings.database_path}",
            echo=False,
            connect_args={"check_same_thread": False}  # Required for SQLite
        )
    return _engine


def get_session_factory():
    """Get or create the session factory (lazy initialization)."""
    global _SessionLocal
    if _SessionLocal is None:
        engine = get_engine()
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return _SessionLocal


# For backward compatibility - module-level accessors
class _ModuleLevelAccessor:
    """Provides module-level access to lazy-initialized objects."""
    
    @property
    def engine(self):
        return get_engine()
    
    @property
    def SessionLocal(self):
        return get_session_factory()


_module_accessor = _ModuleLevelAccessor()
engine = _module_accessor.engine
SessionLocal = _module_accessor.SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency.
    
    Yields a database session and ensures it's closed after use.
    Used with dependency injection pattern in services.
    
    Yields:
        Session: SQLAlchemy database session
        
    Example:
        with get_db() as db:
            employees = db.query(Employee).all()
    """
    SessionLocalClass = get_session_factory()
    db = SessionLocalClass()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Initialize database schema.
    
    Creates all tables defined in models.py if they don't exist.
    Should be called on application startup.
    """
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
