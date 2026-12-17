---
version: 1.0.0
updated: 2026-12-17
---

# catalogos-y-perfil-admin — API

Contrato HTTP de la administración de catálogos y de la pantalla de perfil. El
alcance funcional está en [`func-spec.md`](func-spec.md) y el modelo de datos en
[`db-schema.md`](db-schema.md).

Todas las rutas se sirven bajo el prefijo `/api` y exigen un JWT válido.

## Autenticación y permisos

| Permiso | Recurso | Quién lo tiene |
|---|---|---|
| `catalogs:list` | Consulta de catálogos | Rol `ventas` y `admin` |
| `catalogs:manage` | Alta y edición de proveedores y de empresas que facturan | Solo `admin` |
| `users:list` | Consulta de cuentas de usuario | Solo `admin` |

El rol `admin` lleva el comodín `*` y satisface cualquier permiso. El rol
`ventas` no tiene `catalogs:manage`: recibe los catálogos en solo lectura y las
rutas de escritura le responden `403`.

## Proveedores

- [x] POST /api/suppliers — da de alta un proveedor
- [x] PUT /api/suppliers/{supplier_id} — edita un proveedor
- [x] GET /api/suppliers — la respuesta ahora trae el correo y el domicilio por partes

```yaml
# POST /api/suppliers
security:
  type: jwt
  role: admin (o permiso catalogs:manage)
request:
  legalName: MABER MOTORS SAPI DE CV  # str, required, máx: 255
  taxId: mmo1808067l7                 # str, required, RFC de 12 o 13 caracteres; se guarda en mayúsculas
  address:                             # object, required, domicilio fiscal por partes
    street: Avenida 5 de Febrero      # str, required, máx: 255
    streetNumber: "9940"              # str, required, máx: 50
    interior: Piso 3                   # str, optional, máx: 100
    neighborhood: Jurica               # str, required, máx: 255
    postalCode: "76100"                # str, required, máx: 20
    city: Querétaro                    # str, required, máx: 120
    state: Querétaro                   # str, required, máx: 120
    country: México                    # str, optional, por defecto "México", máx: 120
  phone: 442 522 8797                  # str, optional, máx: 50
  email: ventas@maberqro.com           # str, optional, formato email
  advisorName: Jossymar López Cakoulides  # str, required, máx: 150
response:
  id: 1                       # int, required
  legalName: MABER MOTORS SAPI DE CV  # str, required
  taxId: MMO1808067L7         # str, required
  address:                    # object, required
    street: Avenida 5 de Febrero
    streetNumber: "9940"
    interior: null
    neighborhood: Jurica
    postalCode: "76100"
    city: Querétaro
    state: Querétaro
    country: México
  phone: 442 522 8797         # str, optional
  email: ventas@maberqro.com  # str, optional
  contractNumber: 26009       # str, optional
  advisor:                    # object, optional
    id: 1
    name: Jossymar López Cakoulides
    email: J.lopez2@jlr.maberqro.com
  executive:                  # object, optional
    id: 1
    name: Alejandra Cerda
    email: null
```

El **asesor** se captura como texto libre: si el catálogo ya tiene un asesor con
ese nombre (sin distinguir mayúsculas de minúsculas ni espacios sobrantes) se
reutiliza; si no, se da de alta un asesor nuevo. El **ejecutivo** y el
**número de contrato** del proveedor no se capturan: los conserva el catálogo.

Cuando el RFC ya está registrado en el catálogo, la API responde `412`:

```yaml
# POST /api/suppliers (rfc repetido)
response:
  type: urn:problem-type:business-error
  title: Business Rule Violation
  status: 412
  detail: El RFC MMO1808067L7 ya está registrado en el catálogo de proveedores.
  instance: /api/suppliers
  code: catalog_entry_already_exists
```

```yaml
# PUT /api/suppliers/{supplier_id}
security:
  type: jwt
  role: admin (o permiso catalogs:manage)
request:
  supplier_id: 1              # int, required, en la ruta
  legalName: MABER MOTORS SAPI DE CV  # str, required, máx: 255
  taxId: MMO1808067L7         # str, required, RFC de 12 o 13 caracteres
  address:                    # object, required, mismo cuerpo que en el alta
    street: Avenida 5 de Febrero
    streetNumber: "9940"
    interior: null
    neighborhood: Jurica
    postalCode: "76100"
    city: Querétaro
    state: Querétaro
    country: México
  phone: 442 522 8797         # str, optional
  email: ventas@maberqro.com  # str, optional
  advisorName: Jossymar López Cakoulides  # str, required
response:
  id: 1                       # int, required
  legalName: MABER MOTORS SAPI DE CV  # str, required
  taxId: MMO1808067L7         # str, required
  address:                    # object, required
    street: Avenida 5 de Febrero
    streetNumber: "9940"
    interior: null
    neighborhood: Jurica
    postalCode: "76100"
    city: Querétaro
    state: Querétaro
    country: México
  phone: 442 522 8797         # str, optional
  email: ventas@maberqro.com  # str, optional
  contractNumber: 26009       # str, optional
  advisor:                    # object, optional
    id: 1
    name: Jossymar López Cakoulides
    email: J.lopez2@jlr.maberqro.com
  executive:                  # object, optional
    id: 1
    name: Alejandra Cerda
    email: null
```

El **`GET /api/suppliers`** (permiso `catalogs:list`) devuelve la misma
estructura de proveedor, ahora con el correo y el domicilio por partes en vez de
las líneas separadas por `|`. El buscador (`q`) sigue filtrando por razón
social, RFC y número de contrato.

## Empresas que facturan

- [x] POST /api/billing-entities — da de alta una empresa
- [x] PUT /api/billing-entities/{billing_entity_id} — edita una empresa
- [x] GET /api/billing-entities — la respuesta ahora trae el domicilio por partes

```yaml
# POST /api/billing-entities
security:
  type: jwt
  role: admin (o permiso catalogs:manage)
request:
  legalName: Plan B Administración de Activos S.A. de C.V.  # str, required, máx: 255
  taxId: pmv170428n74         # str, required, RFC de 12 o 13 caracteres; se guarda en mayúsculas
  taxRegimeId: 1              # int, required, identificador del catálogo de regímenes fiscales
  address:                    # object, required, domicilio fiscal por partes
    street: Av. Moctezuma 3515 Planta baja  # str, required, máx: 255
    streetNumber: Local 4E    # str, required, máx: 50
    interior: null            # str, optional, máx: 100
    neighborhood: Col. Cd. del Sol  # str, required, máx: 255
    postalCode: "45050"       # str, required, máx: 20
    city: Zapopan             # str, required, máx: 120
    state: Jalisco            # str, required, máx: 120
    country: México           # str, optional, por defecto "México", máx: 120
  email: hola@planbarrendadora.com  # str, required, formato email
response:
  id: 1                          # int, required
  legalName: Plan B Administración de Activos S.A. de C.V.  # str, required
  taxId: PMV170428N74            # str, required
  taxRegime:                     # object, required
    id: 1
    code: "601"
    name: General de Ley Personas Morales
  address:                       # object, required
    street: Av. Moctezuma 3515 Planta baja
    streetNumber: Local 4E
    interior: null
    neighborhood: Col. Cd. del Sol
    postalCode: "45050"
    city: Zapopan
    state: Jalisco
    country: México
  email: hola@planbarrendadora.com  # str, optional
```

El **régimen fiscal** se elige del catálogo oficial del SAT (`tax_regimes`), que
solo se consulta. Si el identificador no existe, la API responde `404`. Si el
RFC ya está registrado, responde `412` con el código
`catalog_entry_already_exists`.

```yaml
# PUT /api/billing-entities/{billing_entity_id}
security:
  type: jwt
  role: admin (o permiso catalogs:manage)
request:
  billing_entity_id: 1         # int, required, en la ruta
  legalName: Plan B Administración de Activos S.A. de C.V.  # str, required
  taxId: PMV170428N74           # str, required
  taxRegimeId: 1                # int, required
  address:                      # object, required, mismo cuerpo que en el alta
    street: Av. Moctezuma 3515 Planta baja
    streetNumber: Local 4E
    interior: null
    neighborhood: Col. Cd. del Sol
    postalCode: "45050"
    city: Zapopan
    state: Jalisco
    country: México
  email: hola@planbarrendadora.com  # str, required
response:
  id: 1                          # int, required
  legalName: Plan B Administración de Activos S.A. de C.V.  # str, required
  taxId: PMV170428N74            # str, required
  taxRegime:                     # object, required
    id: 1
    code: "601"
    name: General de Ley Personas Morales
  address:                       # object, required
    street: Av. Moctezuma 3515 Planta baja
    streetNumber: Local 4E
    interior: null
    neighborhood: Col. Cd. del Sol
    postalCode: "45050"
    city: Zapopan
    state: Jalisco
    country: México
  email: hola@planbarrendadora.com  # str, optional
```

## Perfil del usuario

- [x] GET /api/users/me — datos del usuario autenticado

```yaml
# GET /api/users/me
security:
  type: jwt
  role: cualquier usuario autenticado
response:
  id: 1                       # int, required
  username: admin             # str, required, con el que inicia sesión
  fullName: Miguel Galindo    # str, optional
  email: mgldrz@gmail.com     # str, optional, formato email
  roles:                      # list of str, required
    - admin
  isActive: true              # bool, required
  createdAt: 2026-12-17T16:54:15Z  # str, required, ISO 8601
```

La edición de los datos del usuario (nombre, correo y contraseña) sigue el
`PUT /api/users/{user_id}` documentado en
[`../001-user-management/api.md`](../001-user-management/api.md): el usuario
cambia su propia contraseña confirmando la actual; la sesión abierta sigue
siendo válida.
