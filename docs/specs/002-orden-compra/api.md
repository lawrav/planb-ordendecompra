---
version: 1.3.0
updated: 2026-12-17
---

# orden-compra — API

Contrato HTTP del módulo de órdenes de compra. El alcance funcional está en
[`func-spec.md`](func-spec.md) y el modelo de datos en
[`db-schema.md`](db-schema.md). Los ajustes de roles y permisos del ajuste
[`003-ajustes-ui-roles`](../003-ajustes-ui-roles/api.md) se describen allí.

Todas las rutas se sirven bajo el prefijo `/api`. Salvo `POST /api/token`
(heredado del módulo `users`), todas exigen un JWT válido.

## Autenticación y permisos

| Permiso | Recurso | Quién lo tiene |
|---|---|---|
| `catalogs:list` | Consulta de catálogos | Rol `ventas` y `admin` |
| `purchase_orders:create` | Captura de la orden | Rol `ventas` y `admin` |
| `purchase_orders:find` | Detalle y PDF de cualquier orden | Rol `ventas` y `admin` |
| `purchase_orders:list` | Historial de órdenes | Rol `ventas` y `admin` |
| `purchase_orders:update` | Edición de una orden (estatus y contrato) | Solo `admin` |
| `purchase_orders:delete` | Borrado de una orden | Solo `admin` |

El rol `admin` lleva el comodín `*` y satisface cualquier permiso.

Regla de autoatención: `GET /api/purchase-orders/{id}` y
`GET /api/purchase-orders/{id}/pdf` responden `200` al usuario que capturó la
orden aunque no tenga `purchase_orders:find`; para el resto de órdenes
responden `403`.

## Catálogos

- [x] GET /api/suppliers — busca proveedores por texto
```yaml
# GET /api/suppliers
security:
  type: jwt
  role: user (o permiso catalogs:list)
request:
  q: maber        # str, optional, busca en razón social, RFC y contrato, máx: 100
response:
  items:
    - id: 1                       # int, required
      legalName: MABER MOTORS SAPI DE CV  # str, required
      taxId: MMO1808067L7         # str, required, RFC de 12 o 13 caracteres
      address:                    # object, required, domicilio fiscal por partes
        street: Avenida 5 de Febrero
        streetNumber: "9940"
        interior: null
        neighborhood: Jurica
        postalCode: "76100"
        city: Querétaro
        state: Querétaro
        country: México
      phone: 442 522 8797         # str, optional
      email: null                 # str, optional
      contractNumber: 26009       # str, optional
      advisor:                    # str, optional
        id: 1
        name: Jossymar López Cakoulides
        email: J.lopez2@jlr.maberqro.com
      executive:                  # str, optional
        id: 1
        name: Alejandra Cerda
        email: alejandra@planbarrendadora.com
```

- [x] GET /api/end-users — busca clientes finales por texto
```yaml
# GET /api/end-users
security:
  type: jwt
  role: user (o permiso catalogs:list)
request:
  q: guerrero    # str, optional, busca en nombre y RFC, máx: 100
response:
  items:
    - id: 1                          # int, required
      taxId: GUGV720701FB8           # str, required, RFC: identificador único del cliente
      fullName: VICTOR MANUEL GUERRERO GONZALEZ  # str, required
      contractNumber: 26009          # str, optional
      personType: PF               # str, required, enum: [PM, PF]
```

- [x] GET /api/billing-entities — busca empresas que facturan por texto
```yaml
# GET /api/billing-entities
security:
  type: jwt
  role: user (o permiso catalogs:list)
request:
  q: plan b       # str, optional, busca en razón social y RFC, máx: 100
response:
  items:
    - id: 1                          # int, required
      legalName: Plan B Administración de Activos S.A. de C.V.  # str, required
      taxId: PMV170428N74            # str, required
      taxRegime:                     # str, required
        id: 601
        code: "601"
        name: General de Ley Personas Morales
      address:                       # object, required, domicilio fiscal por partes
        street: Av. Moctezuma 3515 Planta baja
        streetNumber: Local 4E
        interior: Hotel Presidente Local 4E
        neighborhood: Col. Cd. del Sol
        postalCode: "45050"
        city: Zapopan
        state: Jalisco
        country: México
      email: hola@planbarrendadora.com  # str, optional, formato email
```

- [x] GET /api/advisors — busca asesores por texto
```yaml
# GET /api/advisors
security:
  type: jwt
  role: user (o permiso catalogs:list)
request:
  q: lopez        # str, optional, busca en nombre y correo, máx: 100
response:
  items:
    - id: 1                                # int, required
      name: Jossymar López Cakoulides      # str, required
      email: J.lopez2@jlr.maberqro.com     # str, optional, formato email
```

- [x] GET /api/company-executives — busca ejecutivos de la empresa por texto
```yaml
# GET /api/company-executives
security:
  type: jwt
  role: user (o permiso catalogs:list)
request:
  q: alejandra    # str, optional, busca en nombre y correo, máx: 100
response:
  items:
    - id: 1                            # int, required
      name: Alejandra Cerda            # str, required
      email: alejandra@planbarrendadora.com  # str, optional, formato email
```

- [x] GET /api/payment-methods — métodos de pago (catálogo oficial del SAT)
```yaml
# GET /api/payment-methods
security:
  type: jwt
  role: user (o permiso catalogs:list)
request: {}
response:
  items:
    - id: 1                          # int, required
      code: PPD                      # str, required
      name: Pago en parcialidades o diferido  # str, required
```

- [x] GET /api/payment-terms — formas de pago (catálogo oficial del SAT)
```yaml
# GET /api/payment-terms
security:
  type: jwt
  role: user (o permiso catalogs:list)
request: {}
response:
  items:
    - id: 1                          # int, required
      code: "01"                     # str, required
      name: Efectivo                 # str, required
```

- [x] GET /api/cfdi-usages — usos de CFDI (catálogo oficial del SAT)
```yaml
# GET /api/cfdi-usages
security:
  type: jwt
  role: user (o permiso catalogs:list)
request: {}
response:
  items:
    - id: 1                          # int, required
      code: I03                      # str, required
      name: Equipo de Transporte     # str, required
```

- [x] GET /api/tax-regimes — regímenes fiscales (catálogo oficial del SAT)
```yaml
# GET /api/tax-regimes
security:
  type: jwt
  role: user (o permiso catalogs:list)
request: {}
response:
  items:
    - id: 1                          # int, required
      code: "601"                    # str, required
      name: General de Ley Personas Morales  # str, required
```

- [x] GET /api/asset-types — tipos de activo
```yaml
# GET /api/asset-types
security:
  type: jwt
  role: user (o permiso catalogs:list)
request: {}
response:
  items:
    - id: 1                          # int, required
      code: auto                     # str, required
      name: Auto                     # str, required
    - id: 2                          # int, required
      code: maquinaria               # str, required
      name: Maquinaria               # str, required
    - id: 3                          # int, required
      code: equipo                   # str, required
      name: Equipo                   # str, required
```

## Captura de la orden de compra

- [x] POST /api/purchase-orders — captura una orden de compra y calcula sus importes
```yaml
# POST /api/purchase-orders
security:
  type: jwt
  role: user (o permiso purchase_orders:create)
request:
  issuedOn: "2026-09-11"             # date, optional, ISO 8601; el servidor asigna hoy si se omite
  scheduledPaymentDate: "2026-09-17" # date, required, ISO 8601
  contractNumber: "26009"            # str, optional, máx: 50; solo lo guarda el admin
  endUserName: VICTOR MANUEL GUERRERO GONZALEZ  # str, required, 1-255
  endUserTaxId: GUGV720701FB8        # str, required, 1-13, RFC del cliente final
  endUserPersonType: PF            # str, required, enum: [PM, PF]
  supplierId: 1                      # int, required, debe existir en el catálogo de proveedores
  billingEntityId: 1                 # int, required, debe existir en el catálogo de empresas que facturan
  advisorId: 1                       # int, optional, asesor del proveedor
  executiveId: 1                     # int, optional, ejecutivo de la empresa
  assetTypeId: 1                     # int, required, debe existir en el catálogo de tipos de activo
  paymentMethodId: 1                 # int, required, debe existir en el catálogo de métodos de pago
  paymentTermId: 1                   # int, required, debe existir en el catálogo de formas de pago
  cfdiUsageId: 1                     # int, required, debe existir en el catálogo de usos de CFDI
  discount: "0.00"                   # decimal, optional, default: 0, mayor o igual que 0
  item:
    brand: LAND ROVER                # str, required, 1-120
    model: DEFENDER                  # str, required, 1-120
    version: 110 L663 4.4 V8 P8S AWD 5DR SWB OCTA  # str, required, 1-255
    modelYear: 2026                  # int, required, 4 dígitos, no anterior a (año actual - 10)
    color: Sargasso Blue             # str, required, 1-120
    serialNumber: SALEA7B92T2636850  # str, required, 1-120
    equipment: El propio de la versión  # str, required, 1-500
    imageUrl: https://example.com/defender.jpg  # str, required, URL http/https, máx: 1000
    quantity: 1                      # int, required, mayor que 0
    unitPrice: "5300000.00"          # decimal, required, mayor que 0
response:
  id: 1                              # int, required
  orderNumber: "0001"               # str, required, asignado por la aplicación
  contractNumber: "26009"           # str, optional, el número de contrato de la orden
  issuedOn: "2026-09-11"             # date, required
  scheduledPaymentDate: "2026-09-17" # date, required
  status: draft                      # str, required, enum: [draft, sent, authorized, cancelled]
  endUser:                           # str, required
    taxId: GUGV720701FB8
    fullName: VICTOR MANUEL GUERRERO GONZALEZ
    contractNumber: 26009
    personType: PF
  supplier:                          # str, required
    legalName: MABER MOTORS SAPI DE CV
    taxId: MMO1808067L7
    contractNumber: 26009
    advisor: { id: 1, name: Jossymar López Cakoulides, email: J.lopez2@jlr.maberqro.com }
    executive: { id: 1, name: Alejandra Cerda }
  billingEntity:                     # str, required
    legalName: Plan B Administración de Activos S.A. de C.V.
    taxId: PMV170428N74
    taxRegime: { code: "601", name: General de Ley Personas Morales }
  assetType: { code: auto, name: Auto }        # str, required
  paymentMethod: { code: PPD, name: Pago en parcialidades o diferido }  # str, required
  paymentTerm: { code: "99", name: Otros }     # str, required
  cfdiUsage: { code: I03, name: Equipo de Transporte }  # str, required
  items:                             # list[obj], required, un solo equipo en la versión 1
    - brand: LAND ROVER
      model: DEFENDER
      version: 110 L663 4.4 V8 P8S AWD 5DR SWB OCTA
      modelYear: 2026
      color: Sargasso Blue
      serialNumber: SALEA7B92T2636850
      equipment: El propio de la versión
      imageUrl: https://example.com/defender.jpg
      quantity: 1
      unitPrice: "5300000.00"
      lineTotal: "5300000.00"
  subtotal: "5300000.00"             # decimal, required, suma de los totales de las partidas
  discount: "0.00"                   # decimal, required
  total: "5300000.00"                # decimal, required, subtotal menos descuento
  requestedBy: Javier Velázquez       # str, required, nombre completo de la cuenta que capturó la orden
  createdAt: "2026-09-11T18:00:00Z"  # str, required, ISO 8601
```

## Historial de órdenes de compra

- [x] GET /api/purchase-orders — lista el historial de órdenes
```yaml
# GET /api/purchase-orders
security:
  type: jwt
  role: user (o permiso purchase_orders:list)
request:
  q: 531                # str, optional, busca en número de orden, número de contrato y cliente final, máx: 100
  status: draft         # str, optional, enum: [draft, sent, authorized, cancelled]
  page: 1               # int, optional, default: 1
  size: 20              # int, optional, default: 20, máximo: 100
response:
  items:
    - id: 1                              # int, required
      orderNumber: "531"                 # str, required
      issuedOn: "2026-09-11"             # date, required
      endUserName: VICTOR MANUEL GUERRERO GONZALEZ  # str, required
      equipment: LAND ROVER DEFENDER     # str, required, marca y unidad de la partida
      total: "5300000.00"                # decimal, required
      status: draft                      # str, required, enum: [draft, sent, authorized, cancelled]
  totalItems: 1                          # int, required
  page: 1                                # int, required
  size: 20                               # int, required
```

- [x] GET /api/purchase-orders/{purchase_order_id} — detalle de una orden
```yaml
# GET /api/purchase-orders/{purchase_order_id}
security:
  type: jwt
  role: user (o permiso purchase_orders:find, o el usuario que la capturó)
request: {}
response:
  id: 1                                  # int, required
  orderNumber: "0001"                   # str, required, asignado por la aplicación
  contractNumber: "26009"               # str, optional, el número de contrato de la orden
  issuedOn: "2026-09-11"                 # date, required
  scheduledPaymentDate: "2026-09-17"     # date, required
  status: draft                          # str, required
  endUser:                               # str, required
    taxId: GUGV720701FB8
    fullName: VICTOR MANUEL GUERRERO GONZALEZ
    contractNumber: 26009
    personType: PF
  supplier:                              # str, required
    legalName: MABER MOTORS SAPI DE CV
    taxId: MMO1808067L7
    address: "Avenida 5 de Febrero 9940|Jurica|76100 Querétaro|Querétaro"
    phone: 442 522 8797
    contractNumber: 26009
    advisor: { id: 1, name: Jossymar López Cakoulides, email: J.lopez2@jlr.maberqro.com }
    executive: { id: 1, name: Alejandra Cerda, email: alejandra@planbarrendadora.com }
  billingEntity:                         # str, required
    legalName: Plan B Administración de Activos S.A. de C.V.
    taxId: PMV170428N74
    taxRegime: { code: "601", name: General de Ley Personas Morales }
    address: "Av. Moctezuma 3515 Planta baja|Hotel Presidente Local 4E|Col. Cd. del Sol|45050|Zapopan, Jalisco|México"
    email: hola@planbarrendadora.com
  assetType: { code: auto, name: Auto }              # str, required
  paymentMethod: { code: PPD, name: Pago en parcialidades o diferido }  # str, required
  paymentTerm: { code: "99", name: Otros }           # str, required
  cfdiUsage: { code: I03, name: Equipo de Transporte }  # str, required
  items:                                 # list[obj], required
    - brand: LAND ROVER
      model: DEFENDER
      version: 110 L663 4.4 V8 P8S AWD 5DR SWB OCTA
      modelYear: 2026
      color: Sargasso Blue
      serialNumber: SALEA7B92T2636850
      equipment: El propio de la versión
      imageUrl: https://example.com/defender.jpg
      quantity: 1
      unitPrice: "5300000.00"
      lineTotal: "5300000.00"
  subtotal: "5300000.00"                 # decimal, required
  discount: "0.00"                       # decimal, required
  total: "5300000.00"                    # decimal, required, subtotal menos descuento
  requestedBy: Javier Velázquez            # str, required
  createdAt: "2026-09-11T18:00:00Z"      # str, required, ISO 8601
```

- [x] GET /api/purchase-orders/{purchase_order_id}/pdf — descarga el PDF oficial
```yaml
# GET /api/purchase-orders/{purchase_order_id}/pdf
security:
  type: jwt
  role: user (o permiso purchase_orders:find, o el usuario que la capturó)
request: {}
response:
  # application/pdf; nombre de archivo: orden-compra-{order_number}.pdf
```

## Edición y eliminación de la orden de compra

- [x] PUT /api/purchase-orders/{purchase_order_id} — edita una orden (solo `admin`)
```yaml
# PUT /api/purchase-orders/{purchase_order_id}
security:
  type: jwt
  role: user (o permiso purchase_orders:update)
request:
  issuedOn: "2026-09-11"             # date, optional, ISO 8601
  scheduledPaymentDate: "2026-09-17" # date, required, ISO 8601
  contractNumber: "26010"            # str, optional, máx: 50
  status: authorized                 # str, required, enum: [draft, sent, authorized, cancelled]
  endUserName: VICTOR MANUEL GUERRERO GONZALEZ  # str, required, 1-255
  endUserTaxId: GUGV720701FB8        # str, required, 1-13
  endUserPersonType: PF            # str, required, enum: [PM, PF]
  supplierId: 1                      # int, required
  billingEntityId: 1                 # int, required
  advisorId: 1                       # int, optional
  executiveId: 1                     # int, optional
  assetTypeId: 1                     # int, required
  paymentMethodId: 1                 # int, required
  paymentTermId: 1                   # int, required
  cfdiUsageId: 1                     # int, required
  discount: "0.00"                   # decimal, optional, default: 0
  item:                              # obj, required, los siete campos de la ficha
    brand: LAND ROVER
    model: DEFENDER
    version: 110 L663 4.4 V8 P8S AWD 5DR SWB OCTA
    modelYear: 2026
    color: Sargasso Blue
    serialNumber: SALEA7B92T2636850
    equipment: El propio de la versión
    imageUrl: https://example.com/defender.jpg
    quantity: 1
    unitPrice: "5300000.00"
response:
  # la misma estructura de POST /api/purchase-orders
```

- [x] DELETE /api/purchase-orders/{purchase_order_id} — elimina una orden (solo `admin`)
```yaml
# DELETE /api/purchase-orders/{purchase_order_id}
security:
  type: jwt
  role: user (o permiso purchase_orders:delete)
request: {}
response:
  # 204 sin cuerpo
```

## Reglas de negocio del módulo

| # | Regla | Error |
|---|---|---|
| 1 | El **número de orden lo genera la aplicación**: consecutivo, desde `0001` | — |
| 2 | El total es `subtotal - descuento` | `412` si el descuento supera el subtotal |
| 3 | **No se calcula IVA**: los vehículos ya lo traen | — |
| 4 | El año modelo no puede ser anterior a (año actual − 10) | `400` en el campo `item.modelYear` |
| 5 | Los siete campos de la ficha del equipo son obligatorios | `400` por campo |
| 6 | El estatus se guarda como dato, sin flujo de aprobación; lo mueve el `admin` | `403` si el rol no tiene `purchase_orders:update` |
| 7 | El logo y la imagen del equipo se descargan de su link web al generar el PDF | `412` si no se pueden descargar |
| 8 | El cliente final se registra o actualiza por su RFC | `400` si falta el nombre, el RFC o el tipo de persona |
| 9 | Solo el `admin` guarda el número de contrato de la orden | — (el rol `ventas` lo guarda vacío) |
