---
client: planb
project: planb-ordendecompra
summary: Creador de solicitudes y órdenes de compra en PDF para la compra de activos (equipos, maquinaria, vehículos de transporte y autos de lujo) de la arrendadora PlanB.
type: project-brief
created-at: 2026-12-14
version: 1.0.0
updated: 2026-12-14
working-mode: relaxed
configured: true
---

# planb-ordendecompra

Aplicación web interna para que la arrendadora **PlanB** capture, registre y
emita **solicitudes de compra de activos** en formato PDF. Cubre equipos,
maquinaria, vehículos de transporte y autos de lujo. El resultado es un
documento listo para revisión, firma y autorización por las áreas
correspondientes.

## Initial idea

PlanB es una empresa arrendadora que necesita comprar activos —equipos,
maquinaria, vehículos de transporte y autos de lujo— y hoy ese trámite depende
de archivos dispersos (correos, hojas de cálculo, documentos en papel). La
necesidad es una herramienta donde el solicitante levante una **orden de
compra** con los datos del bien (marca, unidad, versión, año modelo, color,
número de serie, imagen del producto y precio), los datos del proveedor y de la
empresa a la que se factura, y los datos del **cliente final** que usará el
activo (identificado por su RFC, con su número de contrato), y obtenga de
inmediato el **PDF con el formato oficial de la arrendadora** —el de
referencia es el que se ve en
`docs/specs/002-orden-compra/reference/26009-orden-de-compra.pdf`—, de modo
que la orden pueda firmarse y entregarse al proveedor sin retrabajo. Cada
orden queda guardada en el historial del cliente al que pertenece y puede
descargarse de nuevo en PDF cuando se necesite.

El proyecto arranca sobre la plantilla `micro-template`, que ya aporta el
andamiaje de monorepo (FastAPI + React), autenticación con JWT, roles y
permisos, base de datos con migraciones y despliegue en un solo contenedor. La
funcionalidad propia de PlanB es el módulo de órdenes de compra.

## Main features

- **Autenticación y usuarios** (heredado de la plantilla): login con JWT,
  administración de usuarios, roles y permisos; bootstrap de usuario admin.
  *Ya implementado.*
- **Catálogos base**: proveedores, clientes finales (identificados
  por su RFC y con su número de contrato), datos fiscales de las empresas que
  facturan, asesores, ejecutivos y catálogos fiscales oficiales (forma de
  pago, uso de CFDI, régimen fiscal). El rol `admin` da de alta y edita desde
  la aplicación los proveedores y las empresas que facturan; los demás
  catálogos se administran directamente en la base de datos.
- **Captura de la orden de compra** (implementado): el **número de orden lo
  genera la aplicación** (consecutivo, desde `0001`), el **número de contrato
  lo asigna el administrador**, el cliente final se captura con su nombre, su
  RFC y su tipo de persona (PM o PF), un solo equipo por orden con su link
  web de imagen, precios, descuento y total (el subtotal menos el descuento;
  los vehículos ya traen el IVA).
- **Emisión del PDF** (implementado): formato oficial con plantilla configurable
  (logo y datos de la empresa), espacio en blanco para firma y pie de página;
  el PDF se descarga y se reparte por fuera del sistema.
- **Historial de órdenes de compra** (implementado): lista visible para el
  rol `admin` y para el rol `ventas`, con re-descarga del PDF. El `admin`
  además edita cada orden (cambia su estatus y su número de contrato) y puede
  eliminarla.
- **Identidad de la aplicación** (implementado): favicon propio (la marca `b)`)
  que se muestra en el navegador, también en la publicación de Railway.

## Requirements

- [Python](https://www.python.org/) 3.13 o superior
- [uv](https://docs.astral.sh/uv/) (gestor de entornos/dependencias de Python)
- [Node.js](https://nodejs.org/) (LTS recomendado) y npm (se instala junto con Node.js)
- Docker (para PostgreSQL 17 en desarrollo local)

## Structure

```
apps/
  backend/    FastAPI, modular monolith (users, purchase_orders)
  frontend/   React + Vite + TypeScript, React Router, CSS Modules
docs/
  architecture/  Sistema de diseño (DESIGN.md) y components/ con las hojas de referencia
  specs/      Specs por feature (001-user-management, 002-orden-compra)
Dockerfile    Multi-stage build: compila el frontend y lo sirve desde FastAPI
compose.yaml  Postgres + imagen combinada, para levantar todo con un comando
.agents/      Skills e instrucciones del agente
```

Cada carpeta (`apps/backend`, `apps/frontend`) tiene su propio README con los
comandos, convenciones y pruebas.

## Getting Started

Requisitos: Python 3.13+, Node LTS, `uv` y Docker.

```bash
npm install                       # una vez, instala el tooling raíz (concurrently)
npm run install:all               # una vez, instala las dependencias del frontend
uv sync --directory apps/backend  # una vez, crea el venv del backend

docker compose up -d postgres     # levanta la base de datos
npm run dev                       # frontend (5173) + backend (8000) en paralelo
```

En una base de datos recién creada entra con cualquiera de las cuentas del
equipo (ver abajo).

### Cuentas del equipo

Las cuentas de las personas que usan la aplicación las siembra la migración
`c3d4e5f6a7b8`: Javier (admin) y Moni, Paloma, Rebeca y Janet (ventas), cada una
con su nombre completo y su correo. La **contraseña inicial** de las cinco es
`PlanB2026` y cada persona la cambia desde «Mi perfil». El bootstrap del
usuario `admin` (hash bcrypt en `apps/backend/.env.local`; solo para
desarrollo) queda como red de seguridad: solo crea su cuenta cuando nadie
tiene el rol `admin`.

### Roles de la aplicación

La aplicación tiene **dos roles**, que crea y mantiene ella misma al arrancar
(tabla `roles`); el módulo usa permisos, no nombres de rol:

| Rol | Permisos | Qué puede hacer |
|---|---|---|
| `admin` | `*` | Todo: administra usuarios y catálogos (proveedores y empresas que facturan), captura y consulta órdenes, edita órdenes (estatus y número de contrato) y elimina órdenes y usuarios |
| `ventas` | `catalogs:list`, `purchase_orders:create`, `purchase_orders:find`, `purchase_orders:list` | Capturar nuevas órdenes de compra y consultar el historial (abrir las órdenes y descargar su PDF) |

El historial de órdenes lo consultan `admin` y `ventas`; el rol `ventas` no
ve ni toca nada relacionado a los usuarios.

El módulo de **Catálogos** (alta y edición de proveedores y de empresas que
facturan) es exclusivo del rol `admin`, con el permiso `catalogs:manage`. Los
registros que se capturan ahí se escriben en las mismas tablas que usa la
captura de la orden de compra, así que quedan disponibles de inmediato en el
buscador de proveedores y en el bloque «Facturar a» del PDF.

### Datos de la empresa para el PDF

El PDF oficial se arma con datos configurables, para que la misma aplicación
sirva para más de una marca:

```bash
APP_TEMPLATE__COMPANY_NAME="Plan b) Arrendadora"
APP_TEMPLATE__LOGO_URL="https://ejemplo.com/logo.png"
APP_TEMPLATE__ADDRESS="Av. Moctezuma 3515 …"
APP_TEMPLATE__EMAIL="hola@planbarrendadora.com"
```

El **logo viaja con la aplicación** (`apps/backend/src/backend/modules/purchase_orders/pdf/planb-logo.png`),
así que el documento siempre lleva la marca en la esquina superior derecha.
`APP_TEMPLATE__LOGO_URL` lo sustituye cuando se configura; si el link no se
alcanza, el PDF se arma igual con el logo que viene en el paquete.

El logo y la imagen del equipo se descargan de sus links web cada vez que se
genera el PDF.

## Deployment strategy

**Por defecto, FastAPI sirve el build estático de React** (ver
`apps/backend/src/backend/core/spa.py`): todas las rutas de la API viven bajo
`/api/*`; cualquier otra ruta sirve el archivo equivalente del build cuando
existe (favicon, iconos, assets con hash) y cae en `index.html` si no, para que
React Router resuelva el enrutamiento del lado del cliente. Esto permite
desplegar **un solo servicio** (por ejemplo en Railway) en lugar de dos.

Motivos de este default en proyectos mini:

- Un solo dominio, sin configurar CORS.
- Un solo pipeline de build/deploy y un solo juego de variables de entorno.
- Menos piezas móviles que mantener.

El `Dockerfile` raíz tiene 3 etapas: compila `apps/frontend` (Node),
compila/instala `apps/backend` (uv) y copia el resultado del build del frontend
en la imagen final de Python como archivos estáticos.

El contenedor arranca FastAPI en el puerto indicado por la variable de entorno
`PORT` (8000 si no está definida), que es la variable que Railway y plataformas
similares inyectan y contra la que hacen el healthcheck. Usa `/api/health`
como ruta de healthcheck: devuelve `200` cuando la API alcanza la base de datos
y `503` cuando no. Las respuestas van comprimidas con gzip; los assets con hash
bajo `/assets` se sirven como inmutables y `index.html` se revalida siempre.

La base de datos se configura con variables `APP_DB__*` (ver
`apps/backend/src/backend/core/config.py`). Cuando está definida `DATABASE_URL`,
como hace Railway al adjuntar un servicio Postgres, tiene precedencia sobre
esas variables, y un esquema `postgresql://` simple se adapta al driver async.

### Escape hatch: separar frontend y backend

Si el proyecto crece y necesita caché en CDN o previews por PR, se puede
separar sin reestructurar el repo:

- **Backend en Railway**: dejar *Root Directory* vacío, así el servicio
  construye el `Dockerfile` raíz (el único del repo). La imagen también lleva
  el SPA; simplemente no se usa, y `/api/*` sigue sirviendo la API. Si alguna
  vez hace falta una imagen solo-API, se agrega un `Dockerfile` dedicado en ese
  momento.
- **Frontend en Vercel**: configurar *Root Directory* = `apps/frontend` y
  definir `VITE_API_BASE_URL` con la URL del backend incluyendo el prefijo
  `/api` (por ejemplo `https://mi-backend.up.railway.app/api`). Se lee en tiempo
  de build en `src/lib/api/client.ts`; cuando no está definido, el cliente
  llama rutas relativas (`/api/...`). Habrá que configurar CORS en FastAPI para
  el dominio de Vercel.

## Local development

El [package.json](package.json) raíz conecta ambas apps por comodidad:

```bash
npm install                       # una vez, instala el tooling raíz (concurrently)
npm run install:all               # una vez, instala las dependencias del frontend
uv sync --directory apps/backend  # una vez, crea el venv del backend

npm run dev                 # ejecuta frontend (Vite) + backend (uvicorn, reload) en paralelo
npm run build               # compila el frontend y copia dist/ a la carpeta static del backend
npm start                   # build + un solo proceso FastAPI sirviendo API y SPA
```

1. Solo backend (detalle en [apps/backend/README.md](apps/backend/README.md)):

   ```bash
   cd apps/backend
   uv sync
   docker compose up -d postgres   # desde la raíz del repo
   uv run backend
   ```

2. Solo frontend (detalle en [apps/frontend/README.md](apps/frontend/README.md)):

   ```bash
   cd apps/frontend
   npm install
   npm run dev
   ```

   Vite corre en `http://localhost:5173` y hace proxy de `/api/*` hacia la URL
   de `VITE_BACKEND_URL` (por defecto `http://localhost:8000`, ver
   `apps/frontend/.env.local` y `vite.config.ts`), de modo que el cliente HTTP
   del frontend siempre llama rutas relativas (`/api/...`).

3. Para probar el build combinado con Docker (una sola imagen, como en
   producción):

   ```bash
   docker compose up --build
   ```

   La app completa (API + SPA) queda disponible en `http://localhost:8000`.
