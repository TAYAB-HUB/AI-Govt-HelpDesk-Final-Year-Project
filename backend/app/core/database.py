from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

def _build_engine(url: str):
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    elif url.startswith(("postgresql", "postgres")):
        connect_args["connect_timeout"] = 10

    return create_engine(
        url,
        connect_args=connect_args,
        pool_pre_ping=True,
        echo=settings.DEBUG,
    )

engine = _build_engine(settings.DATABASE_URL)

# Fall back to local SQLite if the configured external database is unreachable.
if not settings.DATABASE_URL.startswith("sqlite"):
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:
        print(f"Database connection warning ({exc}); falling back to local SQLite.")
        engine.dispose()
        engine = _build_engine("sqlite:///./helpdesk.db")

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Session:
    """Dependency that provides a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()