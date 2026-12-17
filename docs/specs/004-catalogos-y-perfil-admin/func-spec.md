---
version: 1.0.0
updated: 2026-12-16
---

# catalogos-y-perfil-admin — Especificación funcional

> **Estado: v1.0 — captura inicial.** Define el alcance de la **versión 1.5**
> de la aplicación: la administración de los catálogos de **proveedores** y de
> **empresas que facturan** desde la propia aplicación, y la pantalla de
> **perfil del administrador**. El número de versión de la aplicación
> (`pyproject.toml` y `README.md`) **se mantiene en 1.0.0** por decisión del
> cliente.

## Descripción general

Hasta ahora los catálogos de la aplicación —proveedores, empresas que
facturan, asesores, ejecutivos, regímenes fiscales— se administran
**directamente en la base de datos**: el administrador de la base de datos
inserta los registros a mano y la aplicación solo los consulta. Eso obliga a
salir de la aplicación, abrir un cliente de SQL y escribir filas para dar de
alta un proveedor, con el riesgo de equivocarse en un dato tan crítico como el
RFC o el domicilio fiscal.

Esta feature mueve el alta y la edición de los dos catálogos que sí se
requieren en operación —**proveedores** y **empresas que facturan**— a una
sección **«Catálogos»** dentro de la aplicación, restringida al rol
**`admin`**. Los registros que el administrador capture desde ahí se escriben
**en las mismas tablas** que ya usa la aplicación (`suppliers` y
`billing_entities`), de modo que quedan disponibles de inmediato en el
buscador de la captura de la orden de compra y en el bloque «Facturar a» del
PDF oficial, sin ningún paso adicional ni proceso de sincronización.

La feature incluye además la pantalla de **perfil del administrador**, donde
el usuario consulta sus datos y actualiza su **nombre**, su **correo** y su
**contraseña**.

El resto de la aplicación no cambia: los catálogos fiscales oficiales (método
de pago, forma de pago, uso de CFDI y régimen fiscal) y los catálogos de
**asesores** y **ejecutivos** se siguen administrando en la base de datos, y
el rol `ventas` no ve ninguna de las pantallas nuevas.

## Funcionalidad

### Sección «Catálogos»

La aplicación incorpora un módulo nuevo, **«Catálogos»**, que aparece en el
menú de módulos únicamente para los usuarios con permiso de administrar
catálogos (en la práctica, el rol `admin`). El módulo tiene **dos secciones
internas**: **Proveedores** y **Empresas**. La sección activa se marca en el
menú y el título de la barra superior refleja en qué sección está el usuario.

Cada sección presenta un **listado con buscador** —por razón social o RFC— y
un botón de **alta** que abre un formulario en la misma pantalla. El listado
muestra los datos que identifican al registro (razón social, RFC, teléfono,
correo y asesor) y un acceso de **edición** por registro. El módulo no ofrece
borrado: un proveedor o una empresa que ya se usó en una orden emitida no debe
desaparecer del historial.

### Catálogo de proveedores

La sección **Proveedores** permite al administrador **dar de alta** y **editar**
los proveedores. El formulario de alta captura la **razón social**, el
**RFC**, el **domicilio**, el **teléfono**, el **correo** y el **asesor**:

- La **razón social** y el **RFC** son obligatorios; el RFC es la clave única
  del proveedor y no puede repetirse.
- El **domicilio** se captura con los mismos campos descompuestos que ya usa
  el catálogo y que consume el PDF oficial: calle, número, interior, colonia,
  código postal, ciudad, estado y país. Calle, número, colonia, código
  postal, ciudad y estado son obligatorios; interior es opcional y el país
  toma **México** por defecto.
- El **teléfono** y el **correo** son opcionales. El correo es un dato nuevo
  en el catálogo de proveedores.
- El **asesor** es obligatorio y se captura como **texto libre**. Al guardar,
  si el catálogo ya tiene un asesor con ese mismo nombre (sin distinguir
  mayúsculas de minúsculas), se reutiliza ese asesor; si no, se da de alta un
  asesor nuevo en el catálogo de asesores, que queda disponible para los
  siguientes proveedores.

La **edición** permite corregir cualquier dato del proveedor con las mismas
reglas del alta, incluido el asesor, que se puede cambiar por otro existente o
por uno nuevo. Los cambios quedan reflejos de inmediato en la base de datos.

### Catálogo de empresas

La sección **Empresas** administra las **empresas que pueden facturar** en las
órdenes de compra: son los datos fiscales reales y definitivos que aparecen
en el bloque «Facturar a» del PDF oficial. El formulario captura la **razón
social**, el **RFC**, el **régimen fiscal**, el **domicilio fiscal** y el
**correo**:

- La **razón social** y el **RFC** son obligatorios; el RFC es la clave única
  de la empresa y no puede repetirse.
- El **régimen fiscal** es obligatorio y se elige del catálogo oficial del SAT
  (`tax_regimes`), que se sigue administrando en la base de datos y solo se
  consulta.
- El **domicilio fiscal** usa los mismos campos descompuestos que el
  proveedor: calle, número, interior, colonia, código postal, ciudad, estado y
  país, con las mismas reglas de obligatoriedad.
- El **correo** es obligatorio: es el correo que se imprime junto al domicilio
  fiscal en la orden.

Como en los proveedores, el listado se filtra por razón social o RFC y el
formulario sirve tanto para el alta como para la edición.

### Perfil del usuario

La pantalla **«Mi perfil»** se abre desde el menú de la cuenta, en la barra
superior. Muestra los datos del usuario autenticado: su **nombre**, su
**correo**, su **usuario de acceso** (solo lectura, es con el que inicia
sesión) y sus **roles** (solo lectura). Desde ahí el usuario puede:

- actualizar su **nombre**;
- actualizar su **correo**;
- **cambiar su contraseña**, lo que exige confirmar la **contraseña actual**.

El cambio de contraseña no cierra la sesión: el token vigente sigue siendo
válido hasta su expiración natural. El nombre del usuario es un dato editable
por el propio usuario y también capturable por el administrador al dar de alta
una cuenta.

### Integración con la captura de la orden de compra

El proveedor que el administrador captura en la sección **Proveedores** queda
disponible de inmediato en el buscador de la sección «Proveedor» del formulario
de orden de compra, porque se guarda en la misma tabla que ese buscador
consulta. La búsqueda se hace por razón social o por RFC, y al elegirlo la
orden muestra su RFC y su domicilio, como ya estableció la especificación
[`../003-ajustes-ui-roles/func-spec.md`](../003-ajustes-ui-roles/func-spec.md).

Lo mismo ocurre con las **empresas**: la que se registra en la sección
**Empresas** aparece en el selector «Facturar a» de la captura, y la orden
muestra su RFC, su régimen fiscal y su domicilio fiscal con el correo.

Ninguna de las dos capturas de la orden cambia para el rol `ventas`: sigue
recibiendo los catálogos en solo lectura.

## Reglas de negocio

- Solo el rol con el permiso de administrar catálogos (**`catalogs:manage`**)
  entra a la sección «Catálogos». El rol `admin` ya tiene el comodín `*`, así
  que gana el permiso sin cambios en la base de datos; el rol `ventas` no lo
  tiene y no ve la sección.
- El **RFC es único** dentro de cada catálogo (proveedores y empresas). El
  sistema rechaza el alta o la edición con un RFC repetido.
- Al **editar** un registro, el RFC no puede quedar repetido con otro registro
  del mismo catálogo.
- Los catálogos de proveedores y empresas **no se borran** desde la
  aplicación.
- El **asesor** de un proveedor se reutiliza por nombre normalizado (sin
  distinguir mayúsculas de minúsculas ni espacios sobrantes); solo se crea un
  asesor nuevo cuando no existe uno con ese nombre.
- El **nombre** del usuario es obligatorio al dar de alta una cuenta; los
  usuarios existentes que no lo tengan pueden completarlo desde su perfil.
- El cambio de contraseña exige la **contraseña actual** y la nueva debe
  cumplir las reglas de contraseña ya vigentes (mínimo 8 y máximo 72
  caracteres, al menos una letra y un número, sin espacios).
- El **correo** del usuario es único en el sistema.

## Fuera de alcance

- El **borrado** de proveedores y de empresas.
- La administración de los catálogos de **asesores**, **ejecutivos**,
  **método de pago**, **forma de pago**, **uso de CFDI**, **régimen fiscal** y
  **tipo de activo**: se siguen administrando en la base de datos.
- El **número de contrato del proveedor**: el formulario de la orden no lo
  muestra (ver
  [`../003-ajustes-ui-roles/func-spec.md`](../003-ajustes-ui-roles/func-spec.md)),
  así que no se captura en el formulario del catálogo; sigue siendo un dato
  del catálogo administrable en la base de datos.
- El **cliente final**, que se registra o actualiza por su RFC desde la propia
  captura de la orden.
- La **distribución del PDF**, que sigue siendo externa: la aplicación solo lo
  descarga.
- El **flujo de aprobación** de órdenes, que no existe.
- El **número de versión de la aplicación**, que se mantiene en 1.0.0.

## Requisitos

### Sección «Catálogos»
- [ ] El menú de módulos muestra la entrada **«Catálogos»** a los usuarios con
      permiso de administrar catálogos y la oculta a los demás.
- [ ] La sección «Catálogos» tiene dos secciones internas: **Proveedores** y
      **Empresas**.
- [ ] El listado de cada sección se filtra por **razón social o RFC**.
- [ ] Cada sección ofrece un botón de **alta** que abre el formulario del
      registro.
- [ ] El listado ofrece **editar** cada registro y **no ofrece borrarlo**.

### Catálogo de proveedores
- [ ] El administrador puede dar de alta un proveedor con razón social, RFC,
      domicilio descompuesto, teléfono, correo y asesor.
- [ ] El sistema rechaza el alta de un proveedor sin razón social, sin RFC, sin
      asesor o con el RFC repetido.
- [ ] El domicilio se captura con los campos **calle, número, interior,
      colonia, código postal, ciudad, estado y país**, con México por defecto
      como país.
- [ ] El **teléfono** y el **correo** son opcionales.
- [ ] El sistema reutiliza el asesor existente cuando el nombre capturado
      coincide con alguno del catálogo y crea un asesor nuevo cuando no
      existe.
- [ ] El administrador puede editar cualquier dato del proveedor, incluido el
      asesor.
- [ ] El proveedor editado se guarda en la misma tabla del catálogo de
      proveedores.

### Catálogo de empresas
- [ ] El administrador puede dar de alta una empresa que factura con razón
      social, RFC, régimen fiscal, domicilio fiscal y correo.
- [ ] El sistema rechaza el alta de una empresa sin razón social, sin RFC, sin
      régimen fiscal, sin correo o con el RFC repetido.
- [ ] El **régimen fiscal** se elige del catálogo oficial del SAT, que solo se
      consulta.
- [ ] El domicilio fiscal se captura con los mismos campos descompuestos del
      proveedor.
- [ ] El administrador puede editar cualquier dato de la empresa.

### Perfil del usuario
- [ ] La pantalla «Mi perfil» se abre desde el menú de la cuenta de la barra
      superior.
- [ ] El perfil muestra el nombre, el correo, el usuario de acceso y los roles
      del usuario autenticado.
- [ ] El usuario puede actualizar su nombre y su correo.
- [ ] El usuario puede cambiar su contraseña confirmando la contraseña actual.
- [ ] El sistema rechaza el cambio de contraseña cuando la contraseña actual no
      coincide o cuando la nueva no cumple las reglas de contraseña.
- [ ] El cambio de contraseña no invalida la sesión abierta.
- [ ] El nombre del usuario se captura también al dar de alta una cuenta.

### Integración con la captura de la orden de compra
- [ ] El proveedor dado de alta en el catálogo aparece en el buscador de la
      sección «Proveedor» de la captura de orden de compra, con la misma
      búsqueda por razón social o RFC.
- [ ] La empresa que factura dada de alta aparece en el selector «Facturar a»
      de la captura de orden de compra.
- [ ] El rol `ventas` sigue recibiendo los catálogos en solo lectura y no
      accede a la sección «Catálogos».
