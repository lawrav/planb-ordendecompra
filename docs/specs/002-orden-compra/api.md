# orden-compra — API

> **Estado: borrador.** Contratos propuestos para revisión. El detalle funcional
> está en [`func-spec.md`](func-spec.md) y el modelo de datos en
> [`db-schema.md`](db-schema.md).

## Catálogos de apoyo

- [ ] GET /api/asset-types — listar los tipos de activo disponibles
```yaml
# GET /api/asset-types
security:
  type: jwt
  role: user
request: {}
response:
  items:
    - id: 1                                  # int, required
      code: equipment                        # str, required, enum: [equipment, machinery, transport_vehicle, luxury_car]
      name: Equipo de cómputo               # str, required
      extra_fields:                          # list[str], required, campos extra que pide el formulario
        - marca
        - modelo
```

- [ ] GET /api/suppliers — listar proveedores
```yaml
# GET /api/suppliers
security:
  type: jwt
  role: user
request:
  name: Honda                # str, optional, filtro parcial sin distinguir mayúsculas
  page: 1                    # int, optional, default: 1
  size: 20                   # int, optional, default: 20, max: 100
response:
  items:
    - id: 1                  # int, required
      name: Honda México     # str, required
      tax_id: XXX-XX-XX-XX-X # str, optional, RFC / identificación fiscal
      contact_name: Juan Pérez  # str, optional
      email: ventas@honda.mx # str, optional, email format
      phone: 55 1234 5678    # str, optional
  total_items: 1             # int, required
  page: 1                    # int, required
  size: 20                   # int, required
```

- [ ] POST /api/suppliers — registrar un proveedor
```yaml
# POST /api/suppliers
security:
  type: jwt
  role: admin
request:
  name: Honda México         # str, required, min: 2, max: 150, único
  tax_id: XXX-XX-XX-XX-X     # str, optional, RFC / identificación fiscal
  contact_name: Juan Pérez   # str, optional
  email: ventas@honda.mx     # str, optional, email format
  phone: 55 1234 5678        # str, optional
response:
  id: 1                      # int, required
  name: Honda México         # str, required
  created_at: "2026-12-14T00:00:00Z"  # str, required, ISO 8601
```

## Captura de la solicitud

- [ ] POST /api/purchase-requests — crear una solicitud en estado `draft`
```yaml
# POST /api/purchase-requests
security:
  type: jwt
  role: user
request:
  asset_type_id: 1                   # int, required, debe existir en el catálogo
  supplier_id: 1                     # int, required, debe existir en el catálogo
  needed_by: "2026-01-15"            # date, required, no puede ser anterior a la fecha actual
  cost_center: CC-104                # str, optional, max: 50
  project: Flotilla 2026             # str, optional, max: 120
  justification: "Renovación de la flota de reparto"  # str, required, min: 10, max: 1000
  attributes:                        # map[str, str], optional, datos extra según el tipo de activo
    marca: Honda
    modelo: CB-2026
    anio: "2026"
    placas: ABC-123-D
response:
  id: 1                              # int, required
  folio: null                        # str, optional, se asigna al enviar la solicitud
  status: draft                      # str, required, enum: [draft, submitted, approved, rejected, ordered, received]
  subtotal: 0.0                      # number, required, 2 decimales
  total: 0.0                         # number, required, 2 decimales
  created_at: "2026-12-14T00:00:00Z" # str, required, ISO 8601
```

- [ ] GET /api/purchase-requests — listar solicitudes con filtros
```yaml
# GET /api/purchase-requests
security:
  type: jwt
  role: user
request:
  folio: SC-2026-0001      # str, optional, coincidencia exacta
  status: submitted        # str, optional, enum: [draft, submitted, approved, rejected, ordered, received]
  requester_id: 1          # int, optional, filtra por solicitante
  page: 1                  # int, optional, default: 1
  size: 20                 # int, optional, default: 20, max: 100
response:
  items:
    - id: 1                # int, required
      folio: SC-2026-0001  # str, optional
      status: submitted    # str, required
      supplier_name: Honda México  # str, required
      total: 450000.0      # number, required
      created_at: "2026-12-14T00:00:00Z"  # str, required, ISO 8601
  total_items: 1           # int, required
  page: 1                  # int, required
  size: 20                 # int, required
```

- [ ] GET /api/purchase-requests/{purchase_request_id} — ver el detalle de una solicitud
```yaml
# GET /api/purchase-requests/{purchase_request_id}
security:
  type: jwt
  role: user
request:
  purchase_request_id: 1   # int, required, en el path
response:
  id: 1                    # int, required
  folio: SC-2026-0001      # str, optional
  status: submitted        # str, required
  asset_type: luxury_car   # str, required
  supplier:
    id: 1                  # int, required
    name: Honda México     # str, required
    tax_id: XXX-XX-XX-XX-X # str, optional
  requester:
    id: 1                  # int, required
    username: jdoe         # str, required
  needed_by: "2026-01-15"  # date, required
  justification: "Renovación de la flota de reparto"  # str, required
  attributes:              # map[str, str], optional
    marca: Honda
  items:
    - id: 1                # int, required
      line_number: 1       # int, required
      description: "Camioneta de lujo"  # str, required
      quantity: 2          # number, required, max: 9999
      unit: pieza           # str, required
      unit_price: 225000.0 # number, required, min: 0
      amount: 450000.0     # number, required, quantity * unit_price
  subtotal: 450000.0       # number, required
  tax: 72000.0             # number, required
  total: 522000.0          # number, required
  created_at: "2026-12-14T00:00:00Z"  # str, required, ISO 8601
```

- [ ] PUT /api/purchase-requests/{purchase_request_id} — actualizar una solicitud en `draft`
```yaml
# PUT /api/purchase-requests/{purchase_request_id}
security:
  type: jwt
  role: user
request:
  supplier_id: 1                     # int, optional, debe existir en el catálogo
  needed_by: "2026-01-15"            # date, optional
  cost_center: CC-104                # str, optional
  project: Flotilla 2026             # str, optional
  justification: "Renovación de la flota de reparto"  # str, optional
  attributes:                        # map[str, str], optional
    marca: Honda
response:
  id: 1                              # int, required
  status: draft                      # str, required
  updated_at: "2026-12-14T00:00:00Z" # str, required, ISO 8601
```

- [ ] POST /api/purchase-requests/{purchase_request_id}/items — agregar una partida
```yaml
# POST /api/purchase-requests/{purchase_request_id}/items
security:
  type: jwt
  role: user
request:
  description: "Camioneta de lujo"   # str, required, min: 3, max: 500
  quantity: 2                        # number, required, max: 9999
  unit: pieza                         # str, required, max: 30
  unit_price: 225000.0               # number, required, min: 0
response:
  id: 1                              # int, required
  line_number: 1                     # int, required
  amount: 450000.0                   # number, required
```

- [ ] PUT /api/purchase-requests/{purchase_request_id}/items/{item_id} — editar una partida
```yaml
# PUT /api/purchase-requests/{purchase_request_id}/items/{item_id}
security:
  type: jwt
  role: user
request:
  description: "Camioneta de lujo"   # str, optional
  quantity: 2                        # number, optional
  unit: pieza                         # str, optional
  unit_price: 225000.0               # number, optional
response:
  id: 1                              # int, required
  amount: 450000.0                   # number, required
```

- [ ] DELETE /api/purchase-requests/{purchase_request_id}/items/{item_id} — eliminar una partida
```yaml
# DELETE /api/purchase-requests/{purchase_request_id}/items/{item_id}
security:
  type: jwt
  role: user
request:
  purchase_request_id: 1             # int, required, en el path
  item_id: 1                         # int, required, en el path
response: {}                          # 204 No Content
```

- [ ] POST /api/purchase-requests/{purchase_request_id}/submit — enviar la solicitud
```yaml
# POST /api/purchase-requests/{purchase_request_id}/submit
security:
  type: jwt
  role: user
request:
  purchase_request_id: 1             # int, required, en el path
response:
  id: 1                              # int, required
  folio: SC-2026-0001                # str, required, folio asignado en este momento
  status: submitted                  # str, required
  pdf_url: "/api/purchase-requests/1/pdf"  # str, required
```

## Emisión del PDF

- [ ] GET /api/purchase-requests/{purchase_request_id}/pdf — descargar el PDF de la solicitud
```yaml
# GET /api/purchase-requests/{purchase_request_id}/pdf
security:
  type: jwt
  role: user
request:
  purchase_request_id: 1             # int, required, en el path
response:                             # application/pdf
  content: <binary>                  # bytes, required, archivo PDF generado
```

## Seguimiento y bitácora

- [ ] PATCH /api/purchase-requests/{purchase_request_id}/status — cambiar el estado de la solicitud
```yaml
# PATCH /api/purchase-requests/{purchase_request_id}/status
security:
  type: jwt
  role: admin
request:
  status: approved                   # str, required, enum: [approved, rejected, ordered, received]
  comment: "Autorizado por dirección de compras"  # str, optional, max: 500
response:
  id: 1                              # int, required
  status: approved                   # str, required
  updated_at: "2026-12-14T00:00:00Z" # str, required, ISO 8601
```
