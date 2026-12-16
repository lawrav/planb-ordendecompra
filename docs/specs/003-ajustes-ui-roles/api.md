---
version: 1.0.0
updated: 2026-12-16
---

# ajustes-ui-roles — API

Cambios del contrato HTTP que introduce el ajuste
[`003-ajustes-ui-roles`](func-spec.md). El contrato completo del módulo de
órdenes de compra está en
[`002-orden-compra/api.md`](../002-orden-compra/api.md) y el de los usuarios en
[`001-user-management/api.md`](../001-user-management/api.md).

## Roles y permisos

La aplicación tiene dos roles. El backend sigue autorizando **por permiso**,
no por nombre de rol.

| Rol | Permisos |
|---|---|
| `admin` | `*` (todos) |
| `ventas` | `catalogs:list`, `purchase_orders:create`, `purchase_orders:find`, `purchase_orders:list` |

Los permisos `purchase_orders:update` y `purchase_orders:delete` solo los
tiene `admin`. El módulo `users` (listar, crear, editar y borrar usuarios y
consultar los roles) exige `users:list`, `users:create`, `roles:list` o el rol
`admin`: el rol `ventas` recibe `403` en todas ellas.

Los roles se crean y se mantienen al arrancar la aplicación: si la base de
datos tiene otros roles, sus cuentas pasan al rol `ventas` y los roles
sobrantes se eliminan.

## Usuarios

- [x] DELETE /api/users/{user_id} — elimina la cuenta de un usuario
```yaml
# DELETE /api/users/{user_id}
security:
  type: jwt
  role: user (o rol admin)
request: {}
response:
  # 204 sin cuerpo
```

El borrado es **real**: el registro del usuario y sus asignaciones de rol
desaparecen. Las órdenes que capturó **no se borran**: conservan el nombre de
quien las capturó (`purchase_orders.requested_by_name`) y su referencia al
usuario queda nula.

Un usuario **no puede eliminarse a sí mismo**: la ruta responde `403`.

## Órdenes de compra

Los cambios del módulo de órdenes de compra (número de orden generado, número
de contrato de la orden, cliente final capturado en el formulario y las rutas
de edición y eliminación) están en
[`002-orden-compra/api.md`](../002-orden-compra/api.md#captura-de-la-orden-de-compra).

| Ruta | Permiso | Qué hace |
|---|---|---|
| `POST /api/purchase-orders` | `purchase_orders:create` | Captura la orden; la aplicación asigna el número de orden |
| `PUT /api/purchase-orders/{id}` | `purchase_orders:update` | Edita la orden: estatus, número de contrato y el resto de sus datos |
| `DELETE /api/purchase-orders/{id}` | `purchase_orders:delete` | Elimina la orden y su partida |

El número de contrato solo lo guarda `admin`: cuando el rol `ventas` captura
una orden, el backend lo descarta y la orden se queda sin contrato.

## Archivos estáticos

El backend sirve el build del frontend como archivos estáticos. La identidad de
la aplicación viaja en la carpeta `public/` del frontend, que Vite copia al
build.

| Ruta | Tipo | Contenido |
|---|---|---|
| `/favicon.png` | `image/png` | Favicon de 512×512 con la marca `b)` de Plan b) Arrendadora |
| `/favicon.ico` | `image/x-icon` | Íconos de 16×16, 32×32 y 48×48 |
| `/apple-touch-icon.png` | `image/png` | Ícono de 180×180 para iOS |

Ninguna de estas rutas requiere autenticación: las responde el *fallback* del
SPA, que devuelve el archivo estático si existe y `index.html` en cualquier
otro caso.
