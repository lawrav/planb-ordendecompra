# orden-compra — Especificación funcional

> **Estado: borrador.** Documento generado a partir de la idea inicial del
> cliente. Los puntos marcados con `[POR CONFIRMAR]` necesitan validación de
> PlanB antes de implementar.

## Descripción general

Este módulo permite capturar solicitudes de compra de activos y emitirlas como
PDF oficial de PlanB. El solicitante (personal de la empresa) levanta una
solicitud con las partidas del bien o servicio que requiere compra —equipos,
maquinaria, vehículos de transporte o autos de lujo— indica el proveedor
propuesto, la fecha en que lo necesita y la justificación del gasto. El
sistema guarda la solicitud con un folio único, la deja en estado
`draft` mientras se arma y, al enviarla, la pasa a `submitted` y genera el PDF
con el formato oficial: encabezado con el logo de PlanB, folio, datos del
solicitante y del proveedor, tabla de partidas con importes, totales, datos
para firma y condiciones de compra. La solicitud queda registrada y puede
volverse a descargar en PDF las veces que haga falta.

El módulo se apoya en la autenticación y los roles que ya trae la plantilla
(ver [`001-user-management`](../001-user-management/func-spec.md)): sólo un
usuario autenticado puede crear solicitudes y sólo quien tenga el permiso
correspondiente puede cambiar su estado.

## Funcionalidad

### Catálogos de apoyo

El sistema mantiene dos catálogos que alimentan el formulario de solicitud: el
catálogo de **tipos de activo** (equipo, maquinaria, vehículo de transporte,
auto de lujo) y el catálogo de **proveedores**. Los tipos de activo se
consultan para determinar qué datos adicionales se piden en el formulario; por
ejemplo, un vehículo de transporte pide marca, modelo, año y placas, mientras
que un equipo de cómputo pide descripción y cantidad. Los proveedores se
registran con su razón social y datos de contacto para que la orden imprima
los datos de contacto correctos.

### Captura de la solicitud

El solicitante crea una solicitud indicando tipo de activo, proveedor
propuesto, proyecto o centro de costo, fecha requerida y justificación. A
continuación agrega una o más partidas, cada una con descripción, cantidad,
unidad y precio unitario; el sistema calcula el importe de la línea y mantiene
el total de la solicitud. En el borrador se pueden agregar, editar y quitar
partidas. Al enviar la solicitud, el sistema valida que tenga al menos una
partida, que la fecha requerida no sea anterior a la fecha actual y que la
justificación esté captured, genera el folio y cambia el estado a `submitted`.

### Emisión del PDF

El sistema genera el documento PDF oficial de la solicitud a partir de una
plantilla versionada. El PDF incluye el logo y el nombre de PlanB, el folio y
la fecha de emisión, los datos del solicitante, los datos del proveedor, el
tipo de activo, las partidas con cantidad, unidad, precio unitario e importe,
los totales —subtotal, impuestos y total—, la justificación y los bloques de
firma y autorización. El documento se descarga directamente desde el navegador
y también se puede volver a generar desde la bitácora.

### Seguimiento y bitácora

El solicitante consulta sus solicitudes y el personal con permiso de
supervisión consulta todas las solicitudes. El listado se filtra por folio,
por estado y por solicitante, y muestra el total de cada solicitud. Desde el
detalle se puede cambiar el estado conforme avanza la autorización
(`submitted` → `approved` → `ordered` → `received`, o `rejected`) y volver a
descargar el PDF en cualquiera de esos estados.

## Requisitos

### Catálogos de apoyo

- [ ] El usuario puede consultar el catálogo de tipos de activo.
- [ ] El sistema registra los tipos de activo con su nombre y con los campos
      adicionales que exige su formulario.
- [ ] El usuario puede consultar el catálogo de proveedores.
- [ ] El sistema registra un proveedor con su razón social, identificación
      fiscal y datos de contacto.
- [ ] El sistema impide registrar dos proveedores con la misma razón social.

### Captura de la solicitud

- [ ] El usuario autenticado puede crear una solicitud indicando tipo de
      activo, proveedor propuesto, fecha requerida y justificación.
- [ ] El usuario puede registrar en la solicitud el proyecto o centro de
      costo al que se carga la compra.
- [ ] El usuario puede agregar partidas con descripción, cantidad, unidad y
      precio unitario.
- [ ] El sistema calcula el importe de cada partida y el total de la solicitud.
- [ ] El usuario puede editar y eliminar partidas mientras la solicitud está
      en estado `draft`.
- [ ] El sistema asigna un folio único y consecutivo a cada solicitud enviada.
- [ ] El sistema rechaza el envío si la solicitud no tiene partidas.
- [ ] El sistema rechaza el envío si la fecha requerida es anterior a la fecha
      actual.
- [ ] El sistema rechaza el envío si la justificación está vacía.
- [ ] El sistema cambia el estado de la solicitud a `submitted` al enviarla.
- [ ] El sistema registra quién creó la solicitud y en qué momento.

### Emisión del PDF

- [ ] El usuario puede descargar el PDF de una solicitud enviada.
- [ ] El PDF incluye el logo y el nombre de PlanB, el folio y la fecha de
      emisión.
- [ ] El PDF incluye los datos del solicitante y los datos del proveedor.
- [ ] El PDF incluye el tipo de activo, las partidas con sus importes y los
      totales de la solicitud.
- [ ] El PDF incluye la justificación de la compra.
- [ ] El PDF incluye los bloques de firma y autorización.
- [ ] El PDF se genera a partir de una plantilla versionada en el backend.
- [ ] El PDF generado es idéntico en una reimpresión posterior de la misma
      solicitud. `[POR CONFIRMAR]`

### Seguimiento y bitácora

- [ ] El usuario puede consultar el listado de solicitudes con filtro por
      folio, por estado y por solicitante.
- [ ] El listado muestra el total de cada solicitud.
- [ ] El usuario puede abrir el detalle de una solicitud.
- [ ] El usuario con permiso de supervisión puede consultar todas las
      solicitudes, no solo las propias.
- [ ] El usuario puede cambiar el estado de una solicitud conforme avanza la
      autorización.
- [ ] El usuario puede volver a descargar el PDF de una solicitud en
      cualquier estado.

## Pendientes de confirmar

Estos puntos no están decididos y bloquean el diseño definitivo:

1. ¿El PDF es un solo formato para los cuatro tipos de activo o hay variantes
   por tipo (por ejemplo, una hoja de datos de vehículo)?
2. ¿Qué impuestos se calculan y con qué tasa (IVA,_ISR)? ¿Se capturan o se
   calculan en el sistema?
3. ¿El folio es numérico consecutivo, alfanumérico por año, o lo define otro
   sistema de PlanB?
4. ¿Quién autoriza y con qué firma (digital, manuscrita escaneada, o se
   imprime y se firma en físico)?
5. ¿El catálogo de proveedores, proyectos y centros de costo se captura aquí o
   se integra con un ERP existente?
6. ¿El documento debe llevar el número de orden de compra oficial de PlanB o
   solo el folio interno de la solicitud?
