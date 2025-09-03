import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker


DEFAULT_DB_URL = "sqlite:///./tracker.db"


def get_db_url() -> str:
    return os.getenv("TRACKER_DB_URL", DEFAULT_DB_URL)


def _set_sqlite_pragmas(dbapi_connection, _):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL;")
    cursor.execute("PRAGMA synchronous=NORMAL;")
    cursor.execute("PRAGMA foreign_keys=ON;")
    cursor.close()


def make_engine(echo: bool = False):
    url = get_db_url()
    engine = create_engine(
        # Database URL (e.g., "sqlite:///./tracker.db").
        # Can be overridden via the TRACKER_DB_URL environment variable.
        url,
        # If True, logs SQL emitted by SQLAlchemy; useful for debugging.
        echo=echo,
        # Enable SQLAlchemy 2.0 style engine/connection behavior.
        future=True,
        # For SQLite only: allow the same connection to be used across threads
        # (required when sessions may be accessed by different threads).
        connect_args={"check_same_thread": False} if url.startswith("sqlite") else {},
    )
    if url.startswith("sqlite"):
        event.listen(engine, "connect", _set_sqlite_pragmas)
    return engine


def make_session_factory(echo: bool = False):
    engine = make_engine(echo=echo)
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, future=True)
