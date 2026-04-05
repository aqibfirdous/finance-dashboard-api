from sqlmodel import create_engine, Session, SQLModel
from app.config import settings

connect_args = {"check_same_thread": False} if settings.is_sqlite else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    # Echo SQL in development only
    echo=settings.APP_ENV == "development",
)


def init_db() -> None:
    """Create all tables. In production use Alembic migrations instead."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """FastAPI dependency — yields a SQLModel session per request."""
    with Session(engine) as session:
        yield session
