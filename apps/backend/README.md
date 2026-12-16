# Backend

A reference/demo backend showcasing FastAPI application development practices and
principles: a modular-monolith architecture, clean separation between layers
(router → service → repository), typed domain models (dataclasses), Pydantic only
at the edges, structured logging, RFC 7807 Problem Details error handling, and
database schema versioning with Alembic.

## Repository objective

This project demonstrates how to structure a production-style FastAPI service:

- **Users** — OAuth2 password grant authentication (JWT access tokens carrying
  role/permission claims) plus admin-managed user creation, updates and
  deletion. A default admin user is bootstrapped on startup from the
  `APP_ADMIN__USERNAME`/`APP_ADMIN__PASSWORD_HASH` env vars (the latter already
  bcrypt-hashed). Token signing uses `APP_JWT__SECRET_KEY` (see `.env.local`).
  The application maintains its two roles (`admin` and `ventas`) on startup:
  any other role is replaced and its accounts move to `ventas`.

- **Purchase orders** — capture of purchase orders for assets (equipment,
  machinery, transport vehicles, luxury cars) and generation of the official
  PlanB PDF. The functional spec lives in `docs/specs/002-orden-compra/`; the
  module lives under `src/backend/modules/purchase_orders/` and follows the same
  layout as `users`, plus a `pdf/` subpackage that renders the document with
  ReportLab. The company data stamped on the PDF (name, logo, address, email)
  comes from the `APP_TEMPLATE__*` settings.

The codebase follows a **modular monolith**: each business domain lives under
`src/backend/modules/<module_name>/` with its own router, schemas,
domain layer (dataclasses/commands/exceptions), service, repository and ORM
model. Shared infrastructure (config, logging, base exceptions, DB session,
Problem Detail helpers) lives under `src/backend/core/` and
`src/backend/db/`.

All API routes are registered under the `/api` prefix (see `main.py`), leaving
the rest of the path space free for the React SPA served from `apps/frontend`
(see the root [README.md](../../README.md) for the full deployment story).

## Tech stack

- **Language/runtime:** Python 3.13
- **Web framework:** [FastAPI](https://fastapi.tiangolo.com/) (`fastapi[standard]`, includes Uvicorn)
- **ORM / DB access:** SQLAlchemy 2.x (async) + `asyncpg` driver
- **PDF generation:** ReportLab (official purchase-order PDF)
- **Database:** PostgreSQL 17 (via Docker Compose)
- **Schema migrations:** Alembic (async template), auto-applied on app startup
- **Settings:** Pydantic Settings, grouped by domain (`DatabaseConfig`, `LoggingConfig`, `JWTConfig`, `TemplateConfig`, `AppConfig`)
- **Logging:** `structlog` (structured, JSON-rendered logs)
- **Error handling:** RFC 7807 Problem Details (`application/problem+json`)
- **Package manager:** [`uv`](https://docs.astral.sh/uv/)
- **Testing:** `pytest` + `pytest-asyncio`
- **Linting/formatting:** `ruff`
- **Type checking:** `mypy`

## Requirements

- Python 3.13+
- NodeJS 22+
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/) installed
- Docker (or a local PostgreSQL 17 instance) to run the database
- [Bruno](https://www.usebruno.com/) (app and/or [`@usebruno/cli`](https://www.npmjs.com/package/@usebruno/cli))
  to run the e2e HTTP collection under `tests/e2e`

## Getting started

1. Install dependencies (creates/updates the local virtual environment):

   ```powershell
   uv sync
   ```

2. Start PostgreSQL (defined in the repo root `compose.yaml`):

   ```powershell
   docker compose up -d postgres
   ```

   Default credentials/database (see `compose.yaml`): user `backend`, password
   `pa55word`, database `backend`, port `5432`. These match the defaults in
   `DatabaseConfig` (`src/backend/core/config.py`) and are already set in the
   tracked `.env.local` file; override them there or via environment variables
   (e.g. `APP_DB__HOST`, `APP_DB__PORT`, `APP_DB__PASSWORD`) if needed.

   On platforms that inject a full connection string (Railway sets
   `DATABASE_URL` once a Postgres service is attached), set `DATABASE_URL`
   instead: it takes precedence over the individual `APP_DB__*` variables, and
   a plain `postgresql://` scheme is adapted to the async driver.

   > Alembic migrations run automatically on application startup
   > (`settings.run_migrations_on_startup`, default `True`), so there is no
   > separate manual migration step required to get going.

### Company data for the PDF

The official purchase-order PDF is stamped with configurable company data, so
the same application serves more than one brand. Override them with the
`APP_TEMPLATE__*` variables:

| Variable | Default | Description |
|---|---|---|
| `APP_TEMPLATE__COMPANY_NAME` | `Plan b) Arrendadora` | Name printed under the logo |
| `APP_TEMPLATE__LOGO_URL` | *(empty)* | Web link of the logo; downloaded when the PDF is built |
| `APP_TEMPLATE__ADDRESS` | Moctezuma 3515… | Address printed on the footer |
| `APP_TEMPLATE__EMAIL` | `hola@planbarrendadora.com` | Contact email printed on the footer |

The logo and the equipment image are downloaded from their web links each time
the PDF is generated, so both must be reachable from the server.

## Useful commands to run the app

Run the API with the project's console script (starts Uvicorn on `0.0.0.0:8000`
with reload enabled):

```powershell
uv run backend
```

Or run it directly with the FastAPI CLI (useful for choosing a different port
or running in production mode):

```powershell
uv run fastapi dev src/backend/main.py
# or
uv run fastapi run src/backend/main.py --port 8000
```

Once running, interactive API docs are available at `http://localhost:8000/docs`
and API routes live under `http://localhost:8000/api/*`.

A readiness probe is available at `GET /api/health`: it returns `200` when the
database is reachable and `503` (Problem Details) when it is not. Use it as the
healthcheck path on Railway.

### Database / Alembic commands

The application loads an execute Alembic migrations automatically on startup. You can still run Alembic commands manually if needed:

```powershell
uv run alembic revision --autogenerate -m "describe the change"
uv run alembic upgrade head
uv run alembic downgrade base
uv run alembic current
uv run alembic check   # verifies there is no drift between models and DB
```

## Code quality checks

```powershell
uv run ruff check .
uv run ruff format src tests
uv run mypy src/backend --ignore-missing-imports
```

## Running tests

Run the full unit test suite (services tested against fake repositories, no
real database required):

```powershell
uv run pytest -q
```

## Running the e2e tests with Bruno

The `tests/e2e` folder contains a [Bruno](https://www.usebruno.com/) HTTP
collection (`users` requests) with a `local` environment
pointing at `http://localhost:8000/api`.

1. Install Bruno CLI (requires Node.js):

   ```powershell
   npm install -g @usebruno/cli
   ```

2. Make sure the app is running locally (see "Useful commands to run the app"
   above) and PostgreSQL is up.

3. Run the collection against the `local` environment:

   ```powershell
   cd tests/e2e
   bru run --env local
   ```

   To run a single request instead of the whole collection:

   ```powershell
   bru run users/"Login.bru" --env local
   ```

You can also open the `tests/e2e` folder as a collection in the Bruno desktop
app, select the **local** environment, and run requests interactively.
