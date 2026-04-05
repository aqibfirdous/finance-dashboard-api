from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.config import settings
from app.database import init_db, get_session
from app.models import User, UserRole                        # noqa: F401 — registers tables
from app.models import Transaction, TransactionType          # noqa: F401
from app.core.security import hash_password
from app.routers import auth, users, transactions, dashboard
from sqlmodel import Session, select


# ── Seed ──────────────────────────────────────────────────────────────────────

def _seed_admin() -> None:
    """Create the default admin on first startup if none exists yet."""
    with Session(get_session.__wrapped__ if hasattr(get_session, '__wrapped__') else None) as _:
        pass  # handled below with direct engine import

    from app.database import engine
    with Session(engine) as session:
        exists = session.exec(select(User).where(User.role == UserRole.admin)).first()
        if exists:
            return

        admin = User(
            username=settings.SEED_ADMIN_USERNAME,
            email=settings.SEED_ADMIN_EMAIL,
            hashed_password=hash_password(settings.SEED_ADMIN_PASSWORD),
            role=UserRole.admin,
        )
        session.add(admin)
        session.commit()
        print(
            f"\n[seed] Admin created → "
            f"username: {settings.SEED_ADMIN_USERNAME}  "
            f"password: {settings.SEED_ADMIN_PASSWORD}\n"
        )


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    _seed_admin()
    yield


# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_TITLE,
    version=settings.APP_VERSION,
    description=(
        "Role-based finance dashboard backend. "
        "Authenticate via **POST /auth/login** and pass the JWT as `Bearer <token>`.\n\n"
        "**Roles:** `viewer` · `analyst` · `admin`"
    ),
    # Disable built-in Swagger UI — we use Scalar instead
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan,
)


# ── CORS ──────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(transactions.router)
app.include_router(dashboard.router)


# ── Scalar API docs (replaces Swagger UI) ─────────────────────────────────────

@app.get("/docs", include_in_schema=False)
def scalar_docs() -> HTMLResponse:
    """
    Serve Scalar API reference — a modern replacement for Swagger UI.
    Beautiful dark-mode docs with search, auth support, and code samples.
    """
    return HTMLResponse(f"""
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{settings.APP_TITLE} — API Docs</title>
    <style>
      body {{ margin: 0; background: #0f1117; }}
    </style>
  </head>
  <body>
    <script
      id="api-reference"
      data-url="/openapi.json"
      data-configuration='{{"theme":"saturn","darkMode":true,"layout":"sidebar","defaultHttpClient":{{"targetKey":"python","clientKey":"requests"}}}}'
    ></script>
    <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
  </body>
</html>
""")


# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health", tags=["Health"], summary="Health check")
def health():
    return {"status": "healthy", "env": settings.APP_ENV, "version": settings.APP_VERSION}


@app.get("/", include_in_schema=False)
def root():
    return {"status": "ok", "docs": "/docs", "health": "/health"}
