---
client: client-name-here
project: project-name-here
summary: project summary goes here
type: project-brief
created-at: YYYY-MM-DD
working-mode: yolo|relaxed|strict
configured: false
---


# project-name-here

Template to quickly bootstrap full-stack web mini-projects: **React (Vite +
TypeScript)** on the frontend and **FastAPI (Python 3.13)** on the backend, in
a single repository (monorepo), with a deployment pattern designed to
simplify operating small projects as much as possible.


## Main features

- **feature**: description 


## Requirements 
- [Python](https://www.python.org/) 3.13 o superior
- [uv](https://docs.astral.sh/uv/) (gestor de entornos/dependencias de Python)
- [Node.js](https://nodejs.org/) (LTS recomendado) y npm (se instala junto con Node.js)


## Structure

```
apps/
  backend/    FastAPI, modular monolith (users domain)
  frontend/   React + Vite + TypeScript, React Router, CSS Modules
Dockerfile    Multi-stage build: compiles the frontend and serves it from FastAPI
compose.yaml  Postgres + combined image, to spin everything up with one command
docs/         Specs / architecture decisions
```

Each folder (`apps/backend`, `apps/frontend`) has its own README with
command details, conventions, and tests.

## Getting Started

How to get the project up and running locally.

## Deployment strategy

**By default, FastAPI serves the static React build** (see
`apps/backend/src/backend/core/spa.py`): all API routes live under
`/api/*`; any other route serves the matching file from the build when it
exists (favicon, icons, hashed assets) and falls back to `index.html`
otherwise, so React Router can resolve client-side routing. This allows
deploying **a single service** (e.g. on Railway) instead of two.

Reasons for this default on mini-projects:

- A single domain, no CORS configuration needed.
- A single build/deploy pipeline and a single set of environment variables.
- Fewer moving parts to maintain when reusing this template for the next
  small project.

The root `Dockerfile` builds in 3 stages: compiles `apps/frontend` (Node),
compiles/installs `apps/backend` (uv), and copies the frontend build output
into the final Python image as static files.

The container starts FastAPI on the port given by the `PORT` environment
variable (8000 when it is not set), which is the variable Railway and similar
platforms inject and health-check against. Use `/api/health` as the healthcheck
path: it returns `200` when the API can reach the database and `503` when it
cannot. Responses are gzip-compressed; hashed assets under `/assets` are sent
as immutable, while `index.html` is always revalidated.

The database is configured with `APP_DB__*` variables (see
`apps/backend/src/backend/core/config.py`). When `DATABASE_URL` is set, as
Railway does once a Postgres service is attached, it takes precedence over
those variables, and a plain `postgresql://` scheme is adapted to the async
driver.

### Escape hatch: splitting frontend and backend

If a specific project grows and needs CDN/edge caching or PR preview
deployments, it can be split without restructuring the repo:

- **Backend on Railway**: leave *Root Directory* empty, so the service builds
  the root `Dockerfile` (the only Dockerfile in the repo). The image also
  carries the SPA; it is simply not used, and `/api/*` keeps serving the API.
  If a project ever needs an API-only image, add a dedicated Dockerfile for it
  at that point.
- **Frontend on Vercel**: configure the project with *Root Directory* =
  `apps/frontend`, and set `VITE_API_BASE_URL` to the backend's URL including
  the `/api` prefix (e.g. `https://my-backend.up.railway.app/api`). It is read
  at build time by `src/lib/api/client.ts`; when it is not set, the client
  calls relative paths (`/api/...`). You'll need to configure CORS in FastAPI
  for the Vercel domain.

## Local development

A root [package.json](package.json) wires both apps together for convenience:

```powershell
npm install                       # once, installs root tooling (concurrently)
npm run install:all               # once, installs the frontend dependencies
uv sync --directory apps/backend  # once, creates the backend venv

npm run dev                 # runs frontend (Vite) + backend (uvicorn, reload) in parallel
npm run build                # builds the frontend and copies dist/ into the backend's static folder
npm start                    # build + start a single FastAPI process serving API and SPA
```

1. Backend only (see [apps/backend/README.md](apps/backend/README.md) for details):

   ```powershell
   cd apps/backend
   uv sync
   docker compose up -d postgres   # from the repo root
   uv run backend
   ```

2. Frontend only (see [apps/frontend/README.md](apps/frontend/README.md)):

   ```powershell
   cd apps/frontend
   npm install
   npm run dev
   ```

   Vite runs on `http://localhost:5173` and proxies `/api/*` to the URL set in
   `VITE_BACKEND_URL` (defaults to `http://localhost:8000`, see
   `apps/frontend/.env.local` and `vite.config.ts`), so the frontend's HTTP
   client always calls relative paths (`/api/...`).

3. To test the combined build via Docker (single image, as in production):

   ```powershell
   docker compose up --build
   ```

   The full app (API + SPA) is available at `http://localhost:8000`.


