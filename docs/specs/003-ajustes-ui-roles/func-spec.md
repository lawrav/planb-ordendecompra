---
version: 1.0.0
updated: 2026-12-16
---

# ajustes-ui-roles — Especificación funcional

> **Estado: v1.0 — cerrado con el cliente.** Ajustes de visualización,
> organización de la información y modelo de permisos de la aplicación interna
> de Plan b) Arrendadora. No quedan puntos pendientes.

## Descripción general

Este ajuste reorganiza la aplicación en tres frentes: la **identidad visual**
(favicon propio en la publicación de Railway), la **navegación** (menú de
hamburguesa con panel lateral izquierdo) y el **modelo de acceso** (dos roles:
`admin` y `ventas`). Además, la captura de la orden de compra se reordena en
secciones más claras, el **número de orden lo genera la aplicación** de forma
consecutiva y el **número de contrato lo asigna el administrador**.

Los textos visibles al usuario se escriben en español; el código, los nombres de
funciones, los endpoints y los nombres de tabla y columna se escriben en
inglés. La interfaz sigue el sistema de diseño del proyecto
([`../../architecture/DESIGN.md`](../../architecture/DESIGN.md)).

## Funcionalidad

### Identidad de la aplicación

La aplicación publica su **favicon** (la marca `b)` de Plan b) Arrendadora) en
la pestaña del navegador y en los marcadores. El archivo vive en
`apps/frontend/public/`, de modo que Vite lo copia al build y FastAPI lo sirve
como archivo estático (`/favicon.png`, `/favicon.ico`, `/apple-touch-icon.png`
y `/site.webmanifest`). En el despliegue de Railway (imagen única que sirve el
SPA desde FastAPI) el favicon se muestra sin configuración adicional.

### Navegación

La barra superior se simplifica: conserva la **marca**, el **título de la
pantalla** y las **acciones** de la pantalla, y sustituye los menús
desplegables por un **botón de hamburguesa**. Al pulsarlo se abre un **panel
desplegable del lado izquierdo** con:

1. las opciones de navegación accesibles para el usuario (Inicio, Nueva orden
   de compra, Órdenes de compra, Usuarios), y
2. al **pie del panel**, la opción **«Cerrar sesión»**.

El panel se cierra al pulsar fuera de él, al pulsar `Escape` o al navegar a
otra sección. El panel es accesible con teclado y expone su estado con
`aria-expanded`.

### Roles y permisos

La aplicación tiene **exactamente dos roles**:

| Rol | Permisos | Qué puede hacer |
|---|---|---|
| `admin` | `*` (todos) | Todo: administra usuarios, captura y consulta órdenes, edita órdenes (cambio de estatus y número de contrato) y elimina órdenes y usuarios |
| `ventas` | `catalogs:list`, `purchase_orders:create`, `purchase_orders:list`, `purchase_orders:find` | Capturar nuevas órdenes de compra y consultar el historial de órdenes (abrirlas y descargar su PDF) |

El rol `ventas` **no** puede:

- eliminar órdenes de compra,
- ver la sección de usuarios,
- crear, editar ni eliminar usuarios,
- editar órdenes de compra ni cambiar su estatus.

La aplicación sigue working **por permisos**, no por nombre de rol: el backend
es la autoridad y el frontend solo oculta lo que el usuario no puede alcanzar.
Las secciones de **Usuarios** quedan restringidas al rol `admin`; el historial
de órdenes lo consultan `admin` y `ventas`.

### Usuarios

En la sección de **Usuarios** (solo `admin`):

- el **alta** exige usuario, correo, contraseña y **un rol** (`admin` o
  `ventas`); el rol es de elección única porque las capacidades se acumulan en
  el rol `admin`;
- el **borrado** es real: el registro del usuario se elimina de la base de datos
  (botón con icono de papelera y confirmación). Las órdenes que el usuario
  haya capturado **no se borran**: conservan el nombre de quien las capturó.

### Órdenes de compra

- El **número de orden lo genera la aplicación**: es consecutivo y empieza en
  `0001` (`0001`, `0002`, `0003`…). El usuario ya no lo captura; el campo se
  muestra en solo lectura y se completa al guardar la orden.
- El **número de contrato** es un dato de la orden y **lo asigna el
  administrador**. En la captura, el rol `ventas` lo ve en solo lectura
  (vacío); el rol `admin` lo captura.
- El **rol `admin` puede editar cualquier orden de compra**: corregir sus
  datos, cambiar su **número de contrato** y mover su **estatus** de `borrador`
  a `enviada` o `autorizada` (y de vuelta, o a `cancelada`).
- El **rol `admin` puede eliminar una orden de compra** (botón con icono de
  papelera y confirmación). El rol `ventas` no ve esa acción.

El **estatus** deja de capturarse en el formulario: toda orden nace en
`borrador` y el estatus lo mueve el administrador.

### Captura de la orden de compra

El formulario se divide en secciones con una responsabilidad cada una:

1. **Datos generales de la orden** — número de orden (solo lectura, lo asigna
   la aplicación), **contrato** (solo el `admin` lo captura), fecha de orden y
   fecha programada de pago. Sin estatus.
2. **Proveedor** — búsqueda del proveedor por razón social o RFC. Del
   proveedor se muestran **solo su RFC y su dirección**: el contrato y el
   teléfono del proveedor **no se muestran**. Se elige el **asesor** del
   proveedor y el **ejecutivo** de la empresa.
3. **Usuario final** — se capturan el **nombre**, el **RFC** y el **tipo de
   persona** mediante un campo de marca: **PM** (persona moral) o **PFAE**
   (persona física con actividades empresariales). El cliente final se
   registra o actualiza por su RFC.
4. **Datos fiscales** — recuadro independiente. Al seleccionar **la empresa a
   la que se factura** se muestra, en este orden, su **RFC**, el **régimen
   fiscal** y el **domicilio fiscal con el correo**. Los campos de **método de
   pago**, **forma de pago** y **uso de CFDI** se conservan exactamente igual.
5. **Ficha del equipo** — se conserva igual, con un solo cambio: la palabra
   **«Unidad»** pasa a **«Modelo»**. El **tipo de activo** ofrece además las
   opciones **«maquinaria»** y **«equipo»** (junto con «Auto»).
6. **Importes y cálculo** (panel lateral) — se conserva exactamente igual.

## Reglas de negocio

- El número de orden es único y correlativo; la aplicación lo genera al
  guardar la orden.
- El total sigue siendo el **subtotal menos el descuento**; el IVA no se
  calcula (los vehículos ya lo traen).
- El año modelo admite como máximo **diez años hacia atrás**.
- Cada orden guarda **un solo equipo** y los siete campos de su ficha son
  obligatorios.
- El PDF oficial se arma con los datos de la orden: el bloque «Contrato:»
  usa el **número de contrato de la orden** y la banda del cliente final
  muestra `(PM)` o `(PFAE)` con su nombre y su RFC.
- El **historial de órdenes** lo consultan `admin` y `ventas`; el rol `admin`
  tiene además las acciones de editar y eliminar.

## Fuera de alcance

- No hay flujo de aprobación: el estatus es un dato que mueve el
  administrador.
- Los catálogos se siguen administrando directamente en la base de datos.
- El proveedor conserva su teléfono y su contrato en el catálogo; lo que
  cambia es que **el formulario ya no los muestra**.
- La distribución del PDF sigue siendo externa: la aplicación solo lo
  descarga.
