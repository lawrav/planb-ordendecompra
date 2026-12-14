# Modelo relacional — orden-compra

> **Estado: borrador.** Propuesta de modelo de datos para revisión. El detalle
> funcional está en [`func-spec.md`](func-spec.md) y los contratos de API en
> [`api.md`](api.md).

## Tablas nuevas

```dbml
Table asset_types {
  id            integer       [pk, increment]
  code          varchar(50)   [not null, unique, note: 'equipment | machinery | transport_vehicle | luxury_car']
  name          varchar(100)  [not null, note: 'nombre para mostrar en la UI y el PDF']
  extra_fields  jsonb         [not null, default: '[]', note: 'campos extra que exige el formulario, ej. marca, modelo, anio, placas']
  created_at    timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at    timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    code [name: 'uq_asset_types_code', unique]
  }
}

Table suppliers {
  id            integer       [pk, increment]
  name          varchar(150)  [not null, note: 'razon social']
  tax_id        varchar(20)   [note: 'RFC / identificacion fiscal']
  contact_name  varchar(150)  [note: 'persona de contacto']
  email         varchar(255)  [note: 'correo de contacto']
  phone         varchar(50)   [note: 'telefono de contacto']
  created_at    timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at    timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    name [name: 'uq_suppliers_name', unique]
  }
}

Table purchase_requests {
  id             integer       [pk, increment]
  folio          varchar(30)   [unique, note: 'folio consecutivo, se asigna al enviar la solicitud']
  requester_id   integer       [ref: > users.id, not null, note: 'usuario que creo la solicitud']
  asset_type_id  integer       [ref: > asset_types.id, not null]
  supplier_id    integer       [ref: > suppliers.id, not null]
  needed_by      date          [not null, note: 'fecha en que se necesita el activo']
  cost_center    varchar(50)   [note: 'centro de costo al que se carga la compra']
  project        varchar(120)  [note: 'proyecto al que se carga la compra']
  justification  varchar(1000) [not null, note: 'justificacion de la compra']
  attributes     jsonb         [not null, default: '{}', note: 'datos especificos del tipo de activo, ej. marca, modelo, anio, placas']
  status         varchar(20)   [not null, default: 'draft', note: 'draft | submitted | approved | rejected | ordered | received']
  subtotal       numeric(14,2) [not null, default: 0, note: 'suma de los importes de las partidas']
  tax            numeric(14,2) [not null, default: 0, note: 'impuestos aplicados']
  total          numeric(14,2) [not null, default: 0, note: 'subtotal + tax']
  created_at     timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at     timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    folio [name: 'uq_purchase_requests_folio', unique]
    (status) [name: 'idx_purchase_requests_status']
    (requester_id) [name: 'idx_purchase_requests_requester']
    (created_at) [name: 'idx_purchase_requests_created_at']
  }
}

Table purchase_request_items {
  id                  integer       [pk, increment]
  purchase_request_id integer       [ref: > purchase_requests.id, not null]
  line_number         integer       [not null, note: 'numero de linea dentro de la solicitud']
  description         varchar(500)  [not null, note: 'descripcion de la partida']
  quantity            numeric(12,2) [not null, default: 1]
  unit                varchar(30)   [not null, note: 'pieza, lote, hora, juego']
  unit_price          numeric(14,2) [not null, default: 0]
  amount              numeric(14,2) [not null, default: 0, note: 'quantity * unit_price']
  created_at          timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at          timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    (purchase_request_id) [name: 'idx_purchase_request_items_request']
    (purchase_request_id, line_number) [name: 'uq_purchase_request_items_line', unique]
  }
}
```

## Cambios en tablas existentes

- `roles`: sembrar los permisos del módulo para que los roles puedan
  asignarse desde la base de datos: `purchase_requests:create`,
  `purchase_requests:list`, `purchase_requests:list_all`,
  `purchase_requests:submit`, `purchase_requests:approve`,
  `purchase_requests:download_pdf`, `suppliers:create`.
