---
version: 1.0.0
updated: 2026-12-16
---

# Relational Model — ajustes-ui-roles

Cambios de modelo de datos que introduce el ajuste
[`003-ajustes-ui-roles`](func-spec.md). El modelo del módulo de órdenes de
compra está en
[`002-orden-compra/db-schema.md`](../002-orden-compra/db-schema.md) y el de los
usuarios en
[`001-user-management/db-schema.md`](../001-user-management/db-schema.md).

## Secuencia del número de orden

```dbml
Table purchase_order_number_seq {
  // Secuencia de Postgres que alimenta el número de orden: 1, 2, 3…
  // El backend la consume con nextval() y la formatea con cuatro dígitos.
}
```

## Cambios en tablas existentes

- `purchase_orders`:
  - **nueva columna** `contract_number varchar(50)`: el número de contrato de
    la orden, que asigna el administrador;
  - `requested_by_user_id` pasa a **opcional** con `ON DELETE SET NULL`: al
    borrar a un usuario sus órdenes se conservan con el nombre de quien las
    capturó;
  - `order_number` deja de capturarse a mano: lo genera la aplicación desde
    la secuencia `purchase_order_number_seq`.
- `end_users`:
  - `person_type` pasa de `varchar(2)` a `varchar(4)`: los tipos de persona
    son `PM` (persona moral) y `PFAE` (persona física con actividades
    empresariales).
- `asset_types`:
  - se agregan las filas `maquinaria` (Maquinaria) y `equipo` (Equipo) al
    catálogo sembrado, que queda con `auto` (Auto), `maquinaria` y `equipo`.

## Roles

La tabla `roles` no cambia de columnas: sus permisos siguen siendo un `jsonb`.
Lo que cambia es su contenido, que la aplicación mantiene al arrancar:

| Rol | Permisos |
|---|---|
| `admin` | `["*"]` |
| `ventas` | `["catalogs:list", "purchase_orders:create", "purchase_orders:find", "purchase_orders:list"]` |

Si la base de datos tiene otros roles, sus cuentas se reasignan al rol
`ventas` y los roles sobrantes se eliminan: la aplicación tiene **solo dos
roles**.

## Permisos

| Permiso | Permite |
|---|---|
| `catalogs:list` | Consultar los catálogos desde el formulario |
| `purchase_orders:create` | Capturar una orden de compra |
| `purchase_orders:find` | Abrir el detalle y descargar el PDF de cualquier orden |
| `purchase_orders:list` | Consultar el historial de órdenes |
| `purchase_orders:update` | Editar una orden (número de contrato y estatus) |
| `purchase_orders:delete` | Eliminar una orden de compra |
| `users:list` | Consultar las cuentas de usuario |
| `users:create` | Crear cuentas de usuario |
| `roles:list` | Consultar los roles disponibles |

## Migraciones

| Revisión | Qué hace |
|---|---|
| `e5f6a7b8c9d0` | Crea la secuencia del número de orden, agrega `purchase_orders.contract_number`, vuelve opcional `requested_by_user_id`, ensancha `end_users.person_type` y siembra los tipos de activo `maquinaria` y `equipo` |
