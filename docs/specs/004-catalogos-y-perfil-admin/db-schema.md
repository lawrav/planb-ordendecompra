---
version: 1.0.0
updated: 2026-12-17
---

# catalogos-y-perfil-admin — Modelo relacional

Cambios en el modelo de datos del módulo de órdenes de compra. El alcance
funcional está en [`func-spec.md`](func-spec.md) y el contrato HTTP en
[`api.md`](api.md).

La feature **no crea tablas nuevas**: el administrador captura los proveedores y
las empresas que facturan en las mismas tablas que ya usa la aplicación
(`suppliers` y `billing_entities`), de modo que quedan disponibles de inmediato
en el buscador de la captura de la orden de compra y en el bloque «Facturar a»
del PDF oficial.

## Cambios en tablas existentes

### suppliers

Se agrega la columna del **correo** del proveedor: el catálogo lo conserva y la
sección «Catálogos» lo captura y lo edita.

```dbml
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
  email           varchar(255)  [note: 'nuevo: correo del proveedor']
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
```

La columna es **nueva**; el resto de la tabla no cambia. La migración que la
agrega es `b2c3d4e5f6a7_add_email_to_suppliers.py` (`alembic upgrade head`).

### advisors

La tabla no cambia: cuando el administrador escribe un asesor que no existe en
el catálogo, el sistema **crea la fila** con ese nombre. El catálogo de
asesores sigue siendo de solo lectura para el resto de la aplicación.

### users

La tabla no cambia: la columna `full_name` ya existe (agregada en
`f7a8b9c0d1e2_add_full_name_to_users.py`) y la pantalla de perfil la edita con
el `PUT /api/users/{user_id}` que ya existía.

## Migración

```dbml
// b2c3d4e5f6a7_add_email_to_suppliers.py
alter table suppliers add column email varchar(255) null;
```

## Cuentas del equipo

La migración `c3d4e5f6a7b8_seed_the_people_and_keep_only_two_companies.py`
escribe las cuentas de las personas que usan la aplicación, con su nombre
completo, su correo y su rol:

| Usuario | Nombre completo | Correo | Rol |
|---|---|---|---|
| `Javier` | Javier Velázquez | planbarrendadora@gmail.com | `admin` |
| `Moni` | Monica Ledesma | promo@planbarrendadora.com | `ventas` |
| `Paloma` | Paloma Castro | control@planbarrendadora.com | `ventas` |
| `Rebeca` | Rebeca Anaya | rebeca@planbarrendadora.com | `ventas` |
| `Janet` | Janet Pérez | janet@planbarrendadora.com | `ventas` |

Las cuentas que no estaban en la lista salen de la base de datos, con su
asignación de rol. La **contraseña inicial** de las cinco es `PlanB2026` y cada
persona la cambia desde «Mi perfil». El bootstrap del usuario `admin` (la red
de seguridad de una base de datos recién creada) solo crea su cuenta cuando
nadie tiene el rol `admin`, de modo que no vuelve a aparecer.

La misma migración escribe a esas personas en el catálogo de **ejecutivos de la
empresa**, para que la captura de la orden de compra las ofrezca, y deja el
catálogo de **empresas que facturan** con solo dos registros:

| Razón social | RFC |
|---|---|
| Plan B Administracion de Activos SA de CV | PBA050830IKA |
| Plan Multiasistencia SA de CV | PMV170428N74 |

Las empresas que solo eran de ejemplo se eliminan, y con ellas las órdenes que
apuntaban a ellas.

## Permisos del módulo

| Permiso | Permite |
|---|---|
| `catalogs:list` | Consultar los catálogos desde el formulario |
| `catalogs:manage` | Dar de alta y editar proveedores y empresas que facturan |

El rol `admin` ya existe con el comodín `*`, así que satisface
`catalogs:manage` sin cambios en la base de datos. El rol `ventas` **no** lo
recibe: los catálogos se siguen consultando en solo lectura desde la captura de
la orden.
