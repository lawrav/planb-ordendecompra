---
version: 1.3.0
updated: 2026-12-17
---

# Relational Model — orden-compra

Modelo de datos del módulo de órdenes de compra. El alcance funcional está en
[`func-spec.md`](func-spec.md) y el contrato HTTP en [`api.md`](api.md). Los
ajustes de roles y permisos del ajuste
[`003-ajustes-ui-roles`](../003-ajustes-ui-roles/db-schema.md) se describen
allí.

En la versión 1 los catálogos se administran **directamente en la base de
datos**: no hay pantallas de alta ni de edición en la aplicación, solo lectura.
Los catálogos fiscales (método de pago, forma de pago, uso de CFDI y régimen
fiscal) se siembran con las listas oficiales de las normas fiscales mexicanas.

## New tables

```dbml
Table advisors {
  id          integer       [pk, increment]
  name        varchar(150)  [not null, note: 'nombre del asesor del proveedor']
  email       varchar(255)  [note: 'correo del asesor']
  created_at  timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at  timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    name [name: 'ix_advisors_name']
  }
}

Table company_executives {
  id          integer       [pk, increment]
  name        varchar(150)  [not null, note: 'ejecutivo de la empresa que participa en la orden']
  email       varchar(255)
  created_at  timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at  timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    name [name: 'ix_company_executives_name']
  }
}

Table tax_regimes {
  id          integer       [pk, increment]
  code        varchar(10)   [not null, unique, note: 'clave del catálogo oficial c_RegimenFiscal del SAT (601-606)']
  name        varchar(255)  [not null]
  created_at  timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at  timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    code [name: 'uq_tax_regimes_code', unique]
  }
}

Table payment_methods {
  id          integer       [pk, increment]
  code        varchar(10)   [not null, unique, note: 'clave del catálogo oficial c_MetodoPago del SAT (PPD, PUE)']
  name        varchar(255)  [not null]
  created_at  timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at  timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    code [name: 'uq_payment_methods_code', unique]
  }
}

Table payment_terms {
  id          integer       [pk, increment]
  code        varchar(10)   [not null, unique, note: 'clave del catálogo oficial c_FormaPago del SAT (01-23, 99)']
  name        varchar(255)  [not null]
  created_at  timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at  timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    code [name: 'uq_payment_terms_code', unique]
  }
}

Table cfdi_usages {
  id          integer       [pk, increment]
  code        varchar(10)   [not null, unique, note: 'clave del catálogo oficial c_usoCFDI del SAT']
  name        varchar(255)  [not null]
  created_at  timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at  timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    code [name: 'uq_cfdi_usages_code', unique]
  }
}

Table asset_types {
  id          integer       [pk, increment]
  code        varchar(50)   [not null, unique, note: 'auto | maquinaria | equipo']
  name        varchar(150)  [not null]
  created_at  timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at  timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    code [name: 'uq_asset_types_code', unique]
  }
}

Table end_users {
  id               integer       [pk, increment]
  tax_id           varchar(13)   [not null, unique, note: 'RFC del cliente final: identificador único']
  full_name        varchar(255)  [not null]
  contract_number  varchar(50)   [note: 'número de contrato del cliente final']
  person_type      varchar(2)    [not null, note: 'PM (persona moral) o PF (persona física)']
  created_at       timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at       timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    tax_id [name: 'uq_end_users_tax_id', unique]
    full_name [name: 'ix_end_users_full_name']
  }
}

Table suppliers {
  id              integer       [pk, increment]
  legal_name      varchar(255)  [not null, note: 'razón social']
  tax_id          varchar(13)   [not null, unique, note: 'RFC del proveedor']
  street          varchar(255)
  street_number   varchar(50)
  interior        varchar(100)
  neighborhood    varchar(255)
  postal_code     varchar(20)
  city            varchar(120)
  state           varchar(120)
  country         varchar(120)  [default: 'México']
  phone           varchar(50)
  email           varchar(255)  [note: 'correo del proveedor']
  contract_number varchar(50)
  advisor_id      integer       [ref: > advisors.id]
  executive_id    integer       [ref: > company_executives.id]
  created_at      timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at      timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    tax_id [name: 'uq_suppliers_tax_id', unique]
    legal_name [name: 'ix_suppliers_legal_name']
  }
}

Table billing_entities {
  id            integer       [pk, increment]
  legal_name    varchar(255)  [not null, note: 'razón social de la empresa que factura']
  tax_id        varchar(13)   [not null, unique, note: 'RFC de la empresa que factura']
  tax_regime_id integer       [not null, ref: > tax_regimes.id]
  street        varchar(255)
  street_number varchar(50)
  interior      varchar(100)
  neighborhood  varchar(255)
  postal_code   varchar(20)
  city          varchar(120)
  state         varchar(120)
  country       varchar(120)  [default: 'México']
  email         varchar(255)
  created_at    timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at    timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    tax_id [name: 'uq_billing_entities_tax_id', unique]
    legal_name [name: 'ix_billing_entities_legal_name']
  }
}

Table purchase_orders {
  id                     integer        [pk, increment]
  order_number           varchar(50)    [not null, note: 'asignado por la aplicación: consecutivo desde 0001']
  contract_number        varchar(50)    [note: 'número de contrato de la orden; lo asigna el admin']
  issued_on              date           [not null, note: 'fecha de emisión de la orden']
  scheduled_payment_date date           [not null, note: 'fecha programada de pago al proveedor']
  status                 varchar(20)    [not null, default: 'draft', note: 'draft | sent | authorized | cancelled; solo se guarda como dato']
  end_user_id            integer        [not null, ref: > end_users.id]
  supplier_id            integer        [not null, ref: > suppliers.id]
  billing_entity_id      integer        [not null, ref: > billing_entities.id]
  advisor_id             integer        [ref: > advisors.id]
  executive_id           integer        [ref: > company_executives.id]
  asset_type_id          integer        [not null, ref: > asset_types.id]
  payment_method_id      integer        [not null, ref: > payment_methods.id]
  payment_term_id        integer        [not null, ref: > payment_terms.id]
  cfdi_usage_id          integer        [not null, ref: > cfdi_usages.id]
  subtotal               numeric(14,2)  [not null, note: 'suma de los totales de las partidas']
  discount               numeric(14,2)  [not null, default: 0]
  total                  numeric(14,2)  [not null, note: 'subtotal menos descuento; los vehículos ya traen el IVA']
  requested_by_user_id   integer        [ref: > users.id, note: 'puede quedar nulo si se borra al usuario']
  requested_by_name      varchar(150)   [not null, note: 'nombre del usuario que capturó la orden, al momento de guardarla']
  created_at             timestamp      [default: `CURRENT_TIMESTAMP`]
  updated_at             timestamp      [default: `CURRENT_TIMESTAMP`]

  indexes {
    order_number [name: 'ix_purchase_orders_order_number']
    contract_number [name: 'ix_purchase_orders_contract_number']
    issued_on [name: 'ix_purchase_orders_issued_on']
    end_user_id [name: 'ix_purchase_orders_end_user_id']
  }
}

Table purchase_order_items {
  id                integer       [pk, increment]
  purchase_order_id integer       [not null, ref: > purchase_orders.id]
  brand             varchar(120)  [not null, note: 'marca']
  model             varchar(120)  [not null, note: 'unidad']
  version           varchar(255)  [not null]
  model_year        integer       [not null, note: 'año modelo: no anterior a (año actual - 10)']
  color             varchar(120)  [not null]
  serial_number     varchar(120)  [not null, note: 'número de serie']
  equipment         varchar(500)  [not null, note: 'equipo incluido con la unidad']
  image_url         varchar(1000) [not null, note: 'link web de la imagen del producto']
  quantity          integer       [not null, note: 'número entero mayor que cero']
  unit_price        numeric(14,2) [not null]
  line_total        numeric(14,2) [not null, note: 'cantidad por precio unitario, calculado por el sistema']
  created_at        timestamp     [default: `CURRENT_TIMESTAMP`]
  updated_at        timestamp     [default: `CURRENT_TIMESTAMP`]

  indexes {
    purchase_order_id [name: 'ix_purchase_order_items_purchase_order_id']
  }
}
```

## Cambios en tablas existentes

- `users`: la columna `id` se referencia desde
  `purchase_orders.requested_by_user_id` para registrar quién capturó la orden.
  La referencia es **opcional** (`ON DELETE SET NULL`): al borrar a un usuario
  sus órdenes se conservan con el nombre de quien las capturó.
- `roles`: sin cambios de columnas. Los dos roles de la aplicación (`admin` y
  `ventas`) los crea y mantiene la propia aplicación al arrancar; sus
  permisos se describen en la sección siguiente.

## Permisos del módulo

| Permiso | Permite |
|---|---|
| `catalogs:list` | Consultar los catálogos desde el formulario |
| `purchase_orders:create` | Capturar una orden de compra |
| `purchase_orders:find` | Abrir el detalle y descargar el PDF de cualquier orden |
| `purchase_orders:list` | Consultar el historial de órdenes |
| `purchase_orders:update` | Editar una orden (número de contrato y estatus) |
| `purchase_orders:delete` | Eliminar una orden de compra |

El rol `admin` ya existe con el comodín `*`; el rol `ventas` lleva los cuatro
primeros permisos.
