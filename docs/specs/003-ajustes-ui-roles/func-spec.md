---
version: 1.2.0
updated: 2026-12-16
---

# ajustes-ui-roles — Especificación funcional

> **Estado: v1.2 — cerrado con el cliente.** Ajustes de visualización,
> organización de la información y modelo de permisos de la aplicación interna
> de Plan b) Arrendadora. La v1.1 suma el **nombre completo** de las cuentas,
> el **reinicio del registro** de órdenes de compra, los **datos definitivos de
> las dos empresas que facturan** y el traslado del **ejecutivo** al bloque de
> datos fiscales. La v1.2 convierte la navegación en un **panel lateral fijo**
> (sin botón de hamburguesa), fija el **inicio como primera pantalla** de
> toda sesión y define la **iconografía de los módulos**. No quedan puntos
> pendientes.

## Descripción general

Este ajuste reorganiza la aplicación en tres frentes: la **identidad visual**
(favicon propio en la publicación de Railway), la **navegación** (panel lateral
izquierdo fijo) y el **modelo de acceso** (dos roles: `admin` y `ventas`).
Además, la captura de la orden de compra se reordena en secciones más claras,
el **número de orden lo genera la aplicación** de forma consecutiva y el
**número de contrato lo asigna el administrador**.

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

La navegación vive en un **panel lateral izquierdo fijo**, visible en todas las
pantallas: no hay botón de hamburguesa ni panel desplegable. La barra superior
conserva el **título de la pantalla**, su **subtítulo** y las **acciones** de la
pantalla.

El panel lateral muestra:

1. la **marca** de Plan b) Arrendadora, que enlaza al inicio;
2. las opciones de navegación accesibles para el usuario (Inicio, Nueva orden
   de compra, Órdenes de compra, Usuarios), y
3. al **pie del panel**, la sesión del usuario y la opción **«Cerrar sesión»**.

El panel es accesible con teclado, marca la opción activa y, en pantallas
estrechas, se convierte en una fila de opciones desplazable.

### Iconografía de los módulos

Cada módulo lleva su propio icono, siempre en **rojo**:

| Módulo | Icono |
|---|---|
| Nueva orden de compra | `icon-neworder.png` (documentos apilados con sello) |
| Órdenes de compra | `icon-history.png` (pergamino con auto) |
| Usuarios | el icono de personas de la aplicación, en rojo |

La opción **Inicio** conserva su icono de casa en gris.

### Primera pantalla de la sesión

Al iniciar sesión, cualquier usuario aterriza siempre en **Inicio**; la
aplicación no devuelve al usuario a la pantalla que intentaba visitar antes de
autenticarse.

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
- cada cuenta guarda además su **nombre completo**, aparte del *usuario* con el
  que inicia sesión. El nombre se captura y se edita en el mismo formulario y
  se muestra bajo el usuario en la tabla;
- el **borrado** es real: el registro del usuario se elimina de la base de datos
  (botón con icono de papelera y confirmación). Las órdenes que el usuario
  haya capturado **no se borran**: conservan el nombre de quien las capturó.

### Órdenes de compra

- El **número de orden lo genera la aplicación**: es consecutivo y empieza en
  `0001` (`0001`, `0002`, `0003`…). El usuario ya no lo captura; el campo se
  muestra en solo lectura y se completa al guardar la orden.
- El **registro de órdenes de compra empieza de nuevo**: las órdenes del
  registro anterior se eliminan y el folio consecutivo se reinicia en `0001`.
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
   proveedor.
3. **Usuario final** — se capturan el **nombre**, el **RFC** y el **tipo de
   persona** mediante un campo de marca: **PM** (persona moral) o **PF**
   (persona física). El cliente final se
   registra o actualiza por su RFC.
4. **Datos fiscales** — recuadro independiente. Al seleccionar **la empresa a
   la que se factura** se muestra, en este orden, su **RFC**, el **régimen
   fiscal** y el **domicilio fiscal con el correo**. Los campos de **método de
   pago**, **forma de pago** y **uso de CFDI** se conservan exactamente igual.
   El **ejecutivo de la empresa** se elige aquí, **debajo de «forma de pago»**,
   porque es el dato que firma por la empresa que factura.
5. **Ficha del equipo** — se conserva igual, con un solo cambio: la palabra
   **«Unidad»** pasa a **«Modelo»**. El **tipo de activo** ofrece además las
   opciones **«maquinaria»** y **«equipo»** (junto con «Auto»).
6. **Importes y cálculo** (panel lateral) — se conserva exactamente igual.

### Empresas que facturan

El catálogo de empresas que factura tiene los datos definitivos de las dos
sociedades:

| Razón social | RFC | Domicilio fiscal | Correo |
|---|---|---|---|
| Plan B Administracion de Activos SA de CV | PBA050830IKA | AV. MOCTEZUMA # 3515, INTERIOR LOCAL E 1,2,7 Y 8, COLONIA CIUDAD DEL SOL, ZAPOPAN, JALISCO | facturas@planbarrendadora.com |
| Plan Multiasistencia SA de CV | PMV170428N74 | AV MOCTEZUMA #3515, INTERIOR LOCAL G9, COLONIA CIUDAD DEL SOL, ZAPOPAN, JALISCO | facturas@planmultiasistencia.com |

## Reglas de negocio

- El número de orden es único y correlativo; la aplicación lo genera al
  guardar la orden.
- El registro de órdenes de compra empieza de nuevo: el folio consecutivo se
  reinicia en `0001`.
- El total sigue siendo el **subtotal menos el descuento**; el IVA no se
  calcula (los vehículos ya lo traen).
- El año modelo admite como máximo **diez años hacia atrás**.
- Cada orden guarda **un solo equipo** y los siete campos de su ficha son
  obligatorios.
- El PDF oficial se arma con los datos de la orden: el bloque «Contrato:»
  usa el **número de contrato de la orden** y la banda del cliente final
  muestra `(PM)` o `(PF)` con su nombre y su RFC.
- El **historial de órdenes** lo consultan `admin` y `ventas`; el rol `admin`
  tiene además las acciones de editar y eliminar.
- La cuenta de usuario guarda su **nombre completo** además del *usuario* con
  el que inicia sesión.

## Fuera de alcance

- No hay flujo de aprobación: el estatus es un dato que mueve el
  administrador.
- Los catálogos se siguen administrando directamente en la base de datos.
- El proveedor conserva su teléfono y su contrato en el catálogo; lo que
  cambia es que **el formulario ya no los muestra**.
- La distribución del PDF sigue siendo externa: la aplicación solo lo
  descarga.
