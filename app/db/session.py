"""SQLAlchemy engine and transaction-scoped session utilities."""
from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings


def get_database_url(settings: Settings | None = None) -> str:
    """Resolve the configured database URL, defaulting to local SQLite."""
    current = settings or get_settings()
    if current.database_url is not None:
        return current.database_url.get_secret_value()
    return f"sqlite:///{current.db_path.as_posix()}"


def create_database_engine(database_url: str) -> Engine:
    """Create an engine with safe defaults for the selected dialect."""
    engine_options: dict = {"pool_pre_ping": True}
    if database_url.startswith("sqlite:"):
        engine_options["connect_args"] = {"check_same_thread": False}
    return create_engine(database_url, **engine_options)


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return the process-wide SQLAlchemy engine."""
    return create_database_engine(get_database_url())


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a session factory bound to an engine."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Return the process-wide SQLAlchemy session factory."""
    return create_session_factory(get_engine())


def dispose_engine() -> None:
    """Dispose the process-wide engine and clear cached factories."""
    if get_engine.cache_info().currsize:
        get_engine().dispose()
    get_session_factory.cache_clear()
    get_engine.cache_clear()


@contextmanager
def session_scope(factory: sessionmaker[Session] | None = None) -> Iterator[Session]:
    """Yield one session and commit or roll back its transaction atomically."""
    session_factory = factory or get_session_factory()
    with session_factory.begin() as session:
        yield session


def get_session() -> Iterator[Session]:
    """FastAPI dependency providing a transaction-scoped database session."""
    with session_scope() as session:
        yield session
