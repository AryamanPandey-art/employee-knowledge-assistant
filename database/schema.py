from database.connection import get_engine, Base


def init_database() -> None:
    """
    Initialize database schema.
    
    Creates all tables defined in models.py if they don't exist.
    This function is idempotent - safe to call multiple times.
    Should be called on application startup.
    
    Example:
        from database.schema import init_database
        init_database()
    """
    engine = get_engine()
    Base.metadata.create_all(bind=engine)


def reset_database() -> None:
    """
    Reset database by dropping and recreating all tables.
    
    WARNING: This function deletes all data in the database.
    Use only for development/testing purposes.
    Never use in production.
    
    Example:
        from database.schema import reset_database
        reset_database()  # Deletes all data and recreates schema
    """
    engine = get_engine()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
