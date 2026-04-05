"""
Shared pytest fixtures.

Each test gets a fresh in-memory SQLite database — no state bleeds between tests.
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlmodel.pool import StaticPool

from app.main import app
from app.database import get_session
from app.models.user import User, UserRole
from app.models.transaction import Transaction, TransactionType
from app.core.security import hash_password
from datetime import date


# ── In-memory test engine ─────────────────────────────────────────────────────

@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def _get_session_override():
        return session

    app.dependency_overrides[get_session] = _get_session_override
    client = TestClient(app, raise_server_exceptions=True)
    yield client
    app.dependency_overrides.clear()


# ── Seed helpers ──────────────────────────────────────────────────────────────

@pytest.fixture(name="admin_user")
def admin_user_fixture(session: Session) -> User:
    user = User(
        username="admin",
        email="admin@test.com",
        hashed_password=hash_password("admin123"),
        role=UserRole.admin,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="analyst_user")
def analyst_user_fixture(session: Session) -> User:
    user = User(
        username="analyst",
        email="analyst@test.com",
        hashed_password=hash_password("analyst123"),
        role=UserRole.analyst,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="viewer_user")
def viewer_user_fixture(session: Session) -> User:
    user = User(
        username="viewer",
        email="viewer@test.com",
        hashed_password=hash_password("viewer123"),
        role=UserRole.viewer,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="admin_token")
def admin_token_fixture(client: TestClient, admin_user: User) -> str:
    r = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    return r.json()["access_token"]


@pytest.fixture(name="analyst_token")
def analyst_token_fixture(client: TestClient, analyst_user: User) -> str:
    r = client.post("/auth/login", json={"username": "analyst", "password": "analyst123"})
    return r.json()["access_token"]


@pytest.fixture(name="viewer_token")
def viewer_token_fixture(client: TestClient, viewer_user: User) -> str:
    r = client.post("/auth/login", json={"username": "viewer", "password": "viewer123"})
    return r.json()["access_token"]


@pytest.fixture(name="sample_transactions")
def sample_transactions_fixture(session: Session, admin_user: User):
    records = [
        Transaction(amount=5000, type=TransactionType.income,  category="Salary",     date=date(2025, 3,  1), created_by=admin_user.id),
        Transaction(amount=1200, type=TransactionType.expense, category="Rent",       date=date(2025, 3,  2), created_by=admin_user.id),
        Transaction(amount=250,  type=TransactionType.expense, category="Groceries",  date=date(2025, 3,  5), created_by=admin_user.id),
        Transaction(amount=800,  type=TransactionType.income,  category="Freelance",  date=date(2025, 4, 10), created_by=admin_user.id),
        Transaction(amount=120,  type=TransactionType.expense, category="Utilities",  date=date(2025, 4, 12), created_by=admin_user.id),
        Transaction(amount=5000, type=TransactionType.income,  category="Salary",     date=date(2025, 4,  1), created_by=admin_user.id),
        Transaction(amount=450,  type=TransactionType.expense, category="Groceries",  date=date(2025, 4,  7), created_by=admin_user.id),
    ]
    for r in records:
        session.add(r)
    session.commit()
    return records
