# Frontend

React + Vite + TypeScript SPA, consumed by the FastAPI backend (see the
[root README](../../README.md) for the deployment strategy).

## Stack

- **Build tool:** [Vite](https://vite.dev/)
- **Routing:** `react-router-dom` (`src/app/router.tsx`)
- **Data fetching:** native `fetch` wrapped in `src/lib/api/client.ts`, with
  a minimal hook (`useApiQuery`) for GETs with loading/error state.
- **Styling:** CSS Modules (`*.module.css` next to each component)
- **Design system:** tokens in `src/styles/tokens.css`, following
  [`docs/architecture/DESIGN.md`](../../docs/architecture/DESIGN.md); the
  canonical components live in `docs/architecture/components/` and their React
  counterparts in `src/components/`.

## Structure

```
src/
  app/        Layout, top bar, router, guards and shared app-level links
  components/ Reusable design-system components (Button, Badge, Card, TextField,
             TextArea, Select, Section, SummaryList)
  features/   One folder per business domain (auth, home, users, purchase_orders)
  lib/api/    HTTP client and fetching hooks
  lib/format/ Currency and date formatters (es-MX)
  styles/     Design tokens
  types/      TS types mirroring the backend response schemas
```

## Screens

Every screen renders its own `AppBar` (`src/app/AppBar.tsx`): title of the
module and the actions of the screen (save, emit PDF…). The navigation lives
in the **fixed side panel** (`src/app/Sidebar.tsx`): a column on the left with
the brand, the accessible modules and, at its foot, the "Cerrar sesión" option.
On narrow screens the panel becomes a horizontally scrollable row of options.
The capture screen follows the reference layout of the purchase order form: a
two-column workspace (8/12 for the form blocks, 4/12 for the amounts, which
stay visible while scrolling) and the official PDF preview in a native
`<dialog>`.

## Design system

The interface follows the **Plan b) Arrendadora — Sistema Editorial Minimalista**
system described in [`docs/architecture/DESIGN.md`](../../docs/architecture/DESIGN.md):
architectural greys, institutional red as the third level of emphasis, flat
depth, contained radii and a 100&nbsp;ms / 200&nbsp;ms motion scale. The
component sticker sheets in
[`docs/architecture/components/`](../../docs/architecture/components/) are the
canonical reference; read the relevant file before adding a new component.

Fonts (Schibsted Grotesk, Commissioner, Source Code Pro) are loaded from the
Google Fonts CDN in `index.html`.

## Local development

```powershell
npm install
npm run dev
```

Vite runs on `http://localhost:5173` and proxies `/api/*` to the backend. The
proxy target comes from `VITE_BACKEND_URL` (see `.env.local`); edit it if
your backend runs on a different host/port:

```
VITE_BACKEND_URL=http://localhost:8000
```

The HTTP client calls relative paths (`/api/...`) by default, so it works the
same in dev and in production (where FastAPI serves both the build and the API
from the same origin). When the frontend is deployed separately from the
backend, set `VITE_API_BASE_URL` at build time (for example
`https://my-backend.up.railway.app/api`); see the "Escape hatch" section in the
[root README](../../README.md).

## Build

```powershell
npm run build
```

Generates `dist/`, which in production gets copied into the backend image
(see the root `Dockerfile`) and served as static files by FastAPI.

## Lint

```powershell
npm run lint
```


See the [Oxlint rules documentation](https://oxc.rs/docs/guide/usage/linter/rules) for the full list of rules and categories.
