# Finance Dashboard API

A production-ready role-based finance dashboard backend built with **FastAPI**, **SQLModel**, and **SQLite** (PostgreSQL-ready).

---

## Tech Stack

| Layer            | Choice                     | Why                                                    |
|------------------|----------------------------|--------------------------------------------------------|
| Framework        | FastAPI 0.115              | Async-capable, auto OpenAPI, excellent DX              |
| ORM / Models     | SQLModel 0.0.21            | Pydantic + SQLAlchemy unified — one model, no duplication |
| Database         | SQLite (default)           | Zero-config local dev; swap to PostgreSQL in one line  |
| Migrations       | Alembic 1.13               | Version-controlled schema changes with rollback support |
| Auth             | JWT via python-jose        | Stateless, standard, works with any client             |
| Passwords        | bcrypt via passlib         | Industry-standard hashing                              |
| Config           | Pydantic Settings + .env   | Type-safe, environment-aware configuration             |
| API Docs         | Scalar (replaces Swagger)  | Modern, dark-mode, searchable API reference            |
| Tests            | pytest + TestClient        | Isolated in-memory DB per test, 53 tests               |
| Container        | Docker + Docker Compose    | One-command deployment                                 |
| Server           | Uvicorn                    | ASGI, production-grade                                 |

---

## Project Structure

```
finance_v2/
├── app/
│   ├── main.py                  # App entry point, Scalar docs, lifespan seeder
│   ├── config.py                # Pydantic BaseSettings — reads from .env
│   ├── database.py              # SQLModel engine, session, init_db()
│   │
│   ├── models/                  # Database table definitions (SQLModel)
│   │   ├── user.py              # User, UserRole enum
│   │   └── transaction.py       # Transaction, TransactionType enum
│   │
│   ├── schemas/                 # Request / response shapes (Pydantic)
│   │   ├── auth.py              # LoginRequest, Token
│   │   ├── user.py              # UserCreate, UserUpdate, UserResponse
│   │   ├── transaction.py       # CRUD schemas, TransactionFilters, PaginatedTransactions
│   │   └── dashboard.py         # SummaryResponse, CategoryTotal, MonthlyTrend, TopCategory
│   │
│   ├── services/                # Business logic layer — all rules live here
│   │   ├── auth_service.py      # Credential validation, token creation
│   │   ├── user_service.py      # User CRUD + guard checks
│   │   ├── transaction_service.py  # Transaction CRUD + filtering + soft-delete
│   │   └── dashboard_service.py    # Aggregation: summary, trends, categories
│   │
│   ├── routers/                 # Thin HTTP layer — delegates to services
│   │   ├── auth.py              # POST /auth/login, GET /auth/me
│   │   ├── users.py             # CRUD /users
│   │   ├── transactions.py      # CRUD /transactions + filters + pagination
│   │   └── dashboard.py         # 5 analytics endpoints
│   │
│   └── core/
│       ├── security.py          # JWT encode/decode, bcrypt hash/verify
│       ├── dependencies.py      # get_current_user FastAPI dependency
│       └── access_control.py    # RoleChecker — require_any / require_analyst / require_admin
│
├── alembic/                     # Database migrations
│   ├── env.py                   # Reads DATABASE_URL from settings
│   ├── script.py.mako
│   └── versions/
│       └── *_initial_schema.py  # Initial tables migration
│
├── tests/
│   ├── conftest.py              # Shared fixtures (in-memory DB, seeded users, tokens)
│   ├── test_auth.py             # 7 tests — login, token, inactive account
│   ├── test_transactions.py     # 18 tests — CRUD, filters, pagination, soft-delete
│   ├── test_dashboard.py        # 13 tests — summary, trends, categories, RBAC
│   └── test_users.py            # 15 tests — CRUD, validation, self-protection
│
├── .env.example                 # All config variables documented
├── .gitignore
├── alembic.ini
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
└── requirements.txt
```

---

## Quick Start

### 1. Clone and set up environment

```bash
git clone <your-repo>
cd finance_v2

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env if needed — defaults work for local development
```

### 3. Run database migrations

```bash
alembic upgrade head
```

### 4. Start the server

```bash
uvicorn app.main:app --reload
```

### 5. Open API docs

```
http://localhost:8000/docs
```

> Scalar API docs — modern dark-mode interface with search and code samples.
> Click **Authorize** → enter `Bearer <token>` to authenticate.

---

## Docker (one command)

```bash
docker compose up --build
```

API available at `http://localhost:8000`

---

## Default Credentials

Auto-created on first startup (configurable via `.env`):

| Username | Password  | Role  |
|----------|-----------|-------|
| `admin`  | `admin123`| admin |

**Change the password in `.env` before any real deployment.**

---

## Authentication

All protected endpoints require a JWT:

```
Authorization: Bearer <token>
```

### Get a token

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

Response:
```json
{ "access_token": "eyJ...", "token_type": "bearer" }
```

---

## Role Permissions

| Action                         | viewer | analyst | admin |
|-------------------------------|:------:|:-------:|:-----:|
| View transactions              | ✅     | ✅      | ✅    |
| Create / update / delete tx    | ❌     | ❌      | ✅    |
| Dashboard summary              | ✅     | ✅      | ✅    |
| Recent activity                | ✅     | ✅      | ✅    |
| Category breakdown             | ❌     | ✅      | ✅    |
| Monthly trends                 | ❌     | ✅      | ✅    |
| Top categories                 | ❌     | ✅      | ✅    |
| Manage users (full CRUD)       | ❌     | ❌      | ✅    |

---

## API Reference

### Authentication

| Method | Path         | Description              |
|--------|--------------|--------------------------|
| POST   | `/auth/login`| Log in, receive JWT      |
| GET    | `/auth/me`   | Current user profile     |

### Users — Admin only

| Method | Path            | Description                    |
|--------|-----------------|--------------------------------|
| GET    | `/users/`       | List all users                 |
| POST   | `/users/`       | Create a user                  |
| GET    | `/users/{id}`   | Get user by ID                 |
| PATCH  | `/users/{id}`   | Update role / email / status   |
| DELETE | `/users/{id}`   | Hard-delete a user             |

### Transactions — read: all roles · write: admin only

| Method | Path                     | Description                           |
|--------|--------------------------|---------------------------------------|
| GET    | `/transactions/`         | List with filters + pagination        |
| POST   | `/transactions/`         | Create a record                       |
| GET    | `/transactions/{id}`     | Get by ID                             |
| PATCH  | `/transactions/{id}`     | Update a record                       |
| DELETE | `/transactions/{id}`     | Soft-delete (row preserved, hidden)   |

#### Filters for `GET /transactions/`

| Param       | Type              | Description                        |
|-------------|-------------------|------------------------------------|
| `type`      | `income`/`expense`| Filter by transaction type         |
| `category`  | string            | Partial, case-insensitive match    |
| `date_from` | `YYYY-MM-DD`      | Start date (inclusive)             |
| `date_to`   | `YYYY-MM-DD`      | End date (inclusive)               |
| `page`      | int ≥ 1           | Page number (default: 1)           |
| `page_size` | int 1–100         | Records per page (default: 20)     |

### Dashboard

| Method | Path                            | Min Role | Description                        |
|--------|---------------------------------|----------|------------------------------------|
| GET    | `/dashboard/summary`            | viewer   | Income, expenses, net balance      |
| GET    | `/dashboard/recent-activity`    | viewer   | N most recent transactions         |
| GET    | `/dashboard/category-breakdown` | analyst  | Totals grouped by category + type  |
| GET    | `/dashboard/monthly-trends`     | analyst  | Month-by-month income vs expenses  |
| GET    | `/dashboard/top-categories`     | analyst  | Top N categories by total amount   |

All dashboard endpoints accept optional `date_from` and `date_to` query params.

---

## Data Models

### User

| Field             | Type       | Notes                               |
|-------------------|------------|-------------------------------------|
| `id`              | int        | Primary key                         |
| `username`        | string     | Unique, min 3 chars, alphanumeric   |
| `email`           | string     | Unique, validated                   |
| `hashed_password` | string     | bcrypt hash — never returned in API |
| `role`            | enum       | `viewer` · `analyst` · `admin`      |
| `is_active`       | bool       | Inactive users cannot log in        |
| `created_at`      | datetime   | Set on insert                       |
| `updated_at`      | datetime   | Set on update                       |

### Transaction

| Field        | Type       | Notes                                  |
|--------------|------------|----------------------------------------|
| `id`         | int        | Primary key                            |
| `amount`     | float      | Must be > 0, rounded to 2 decimal places |
| `type`       | enum       | `income` · `expense`                   |
| `category`   | string     | Indexed for fast filtering             |
| `date`       | date       | `YYYY-MM-DD`                           |
| `notes`      | string     | Optional free text                     |
| `created_by` | int        | FK → users.id                          |
| `is_deleted` | bool       | Soft-delete flag                       |
| `created_at` | datetime   | Set on insert                          |
| `updated_at` | datetime   | Set on update                          |

---

## Running Tests

```bash
pytest
```

Output:
```
53 passed in ~35s
```

Tests use an **isolated in-memory SQLite database** per session — no shared state, no leftover data, no external dependencies needed.

Test coverage:
- `test_auth.py` — login success/failure, inactive account, token validation
- `test_transactions.py` — CRUD, all filters, pagination, soft-delete, role guards, validation
- `test_dashboard.py` — all 5 endpoints, computed values, date filters, role guards
- `test_users.py` — CRUD, duplicate detection, input validation, self-protection guards

---

## Architecture Decisions

### Service layer
All business logic lives in `app/services/` — routers are thin and only handle HTTP concerns (parsing params, returning responses). This makes services independently testable and keeps the codebase easy to navigate.

### Schemas vs Models
SQLModel table models (`table=True`) define the database shape. Pydantic schemas (`app/schemas/`) define what the API accepts and returns. They are deliberately separate — the API contract should not be coupled to the DB schema.

### Soft delete
Transactions are flagged `is_deleted = True` rather than physically removed. This preserves audit history and allows recovery. All queries automatically exclude deleted records via the `_active()` base query in `TransactionService`.

### Scalar docs (not Swagger UI)
Swagger UI is served by default in FastAPI but has not been updated significantly since 2017. Scalar is the modern standard — better dark mode, sidebar navigation, built-in search, and cleaner code sample generation. It is loaded from CDN with zero extra dependencies.

### RoleChecker design
Permissions are enforced as explicit function calls inside route handlers (`require_admin(current_user)`) rather than hidden in FastAPI `Depends` chains. This makes the access control logic visible at a glance when reading any route file — no need to trace dependency graphs to understand who can access what.

### Alembic for migrations
`init_db()` / `create_all()` works for development but does not support schema evolution. Alembic is configured and a baseline migration is included so the project is ready for production-style deployments from day one.

### Admin self-protection
An admin cannot deactivate or delete their own account. This prevents accidental lockout. The check lives in `UserService.update()` and `UserService.delete()` so it is enforced regardless of which code path triggers the operation.

---

## Switching to PostgreSQL

1. Install the driver:
   ```bash
   pip install psycopg2-binary
   ```

2. Update `.env`:
   ```
   DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/finance_db
   ```

3. Run migrations:
   ```bash
   alembic upgrade head
   ```

No other code changes needed.

---

## Production Checklist

- [ ] Generate a strong `SECRET_KEY`: `python -c "import secrets; print(secrets.token_hex(32))"`
- [ ] Set `APP_ENV=production` in `.env`
- [ ] Switch `DATABASE_URL` to PostgreSQL
- [ ] Set `ALLOWED_ORIGINS` to your actual frontend domain
- [ ] Change or disable the default admin seed credentials
- [ ] Run behind a reverse proxy (nginx) with TLS termination
- [ ] Use `uvicorn app.main:app --workers 4` for multi-process production serving
