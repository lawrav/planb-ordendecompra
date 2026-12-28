---
version: 1.6.0
updated: 2026-12-17
---

# orden-compra — Especificación funcional

> **Estado: v1.6 — cerrado con el cliente.** Definido a partir del PDF de
> referencia [`reference/planb-orden-de-compra.pdf`](reference/planb-orden-de-compra.pdf)
> (diseño del documento oficial de Plan b) para la orden de compra) y de las
> decisiones del cliente. La v1.4 reemplaza el formato del documento por el
> diseño de la referencia: nuevo acomodo de bloques, campos renombrados y
> **eliminación del IVA** (los vehículos ya lo traen). La v1.5 recoge los
> ajustes de la spec
> [`003-ajustes-ui-roles`](../003-ajustes-ui-roles/func-spec.md): el número de
> orden lo genera la aplicación, el contrato pasa a ser de la orden, el
> cliente final se captura en el formulario y el administrador edita y elimina
> órdenes. La v1.6 amplía la búsqueda del historial: también encuentra por
> **número de contrato**. No quedan puntos pendientes.

## Sistema de diseño

La interfaz de la aplicación y la vista previa del PDF se construyen con el
sistema de diseño del proyecto, documentado en
[`../../architecture/DESIGN.md`](../../architecture/DESIGN.md) (**Plan b)
Arrendadora — Sistema Editorial Minimalista**). Ese documento es la fuente de
verdad: al implementar este módulo se siguen sus tokens, sus componentes y sus
reglas de contenido, sin definir estilos paralelos.

| Área | Regla |
|---|---|
| Color | Base de grises arquitectónicos; el rojo institucional (`brand-red`) solo como tercer nivel de énfasis: acentos de marca, indicadores obligatorios, totales destacados y estados de cancelación o alerta |
| Tipografía | Schibsted Grotesk en títulos y encabezados de sección; Commissioner en cuerpo, etiquetas y catálogos; Source Code Pro con `tabular-nums` en RFC, número de contrato, número de serie (VIN) y montos |
| Layout | Rejilla fluida de 12 columnas con `max-w-7xl` (1280px) y canaletas de 24px; bloques de formulario a dos columnas; separación de 32px entre secciones; una sola columna en móvil |
| Profundidad | Estrategia plana: capas tonales y contornos de 1px de bajo contraste (`outline-variant`), sin sombras pesadas |
| Formas | Radios contenidos: `sm` 4px, `DEFAULT` 6px, `md` 8px, `full` 9999px para las píldoras de estatus |
| Movimiento | Transiciones de 100ms en estados de foco y hover, 200ms al abrir selectores de catálogo o la vista previa del PDF; se respeta `prefers-reduced-motion` |
| Contenido | Español de México, tono directo y formal; tipo oración en títulos, etiquetas, botones y encabezados de tabla; mayúsculas solo en siglas fiscales (RFC, CFDI, IVA, VIN) |
| Formatos | Montos en pesos con separador de miles y dos decimales (`$ 5,300,000.00 MXN`) y `tabular-nums`; fechas en `DD/MM/YYYY` |

Los componentes reutilizables (badge, botón, tarjeta, campo de texto, select)
provienen de las hojas de estilo de `components/` señaladas en el sistema de
diseño; cada archivo se lee antes de usarlo. Los textos visibles al usuario
(interfaz, PDF y mensajes de error) se escriben en español.

### Tipografía del documento oficial

El PDF oficial se arma en el backend con ReportLab e **incorpora las tipografías
del sistema de diseño** (los archivos TTF viajan con el backend y se embeben en
el documento): **Schibsted Grotesk** en el título y los encabezados de sección,
**Commissioner** en el cuerpo y las etiquetas, y **Source Code Pro** en los
datos que exigen alineación exacta: RFC, número de contrato, número de serie y
montos. Si los archivos no están disponibles, el documento cae a las fuentes
base de ReportLab sin fallar.

### Color del documento

El PDF usa los tokens del sistema de diseño: superficie blanca, bandas y
contornos en grises arquitectónicos (`surface-container`, `outline-variant`) y
el **rojo institucional** (`brand-red` / `tertiary`) como tercer nivel de
énfasis: encabezado de "Facturar a", columna de etiquetas de la ficha del
equipo y filete del pie.

Los **datos fiscales se imprimen como texto plano**, sin chip ni color: la
etiqueta en negritas y el valor (la clave del SAT en monoespaciada y, en el
uso de CFDI, también su nombre) en el color del texto. La fecha de pago es la
única cifra que conserva la píldora gris del documento de referencia.

## Descripción general

La aplicación permite capturar una **orden de compra** de un activo y emitirla
como **PDF con el formato oficial de la arrendadora**. Cada orden va dirigida
a un **cliente final** (quien va a usar el activo), cuyo **RFC** lo identifica.
El **número de orden lo genera la aplicación** (consecutivo, desde `0001`) y
el **número de contrato lo asigna el administrador**. El documento generado
replica la estructura del PDF de referencia: título y logo, banda de contrato,
orden y fecha, bloque de proveedor, bloque de "Facturar a", banda del cliente
final, ficha del equipo con su imagen, tabla de importes, notas fijas, bloque
de firmas y pie de página.

La orden se imprime en PDF y se reparte por fuera del sistema: el usuario
descarga el PDF y lo envía al **proveedor**, al **agente vendedor** y al
**cliente final**. El **historial de órdenes de compra** (la lista) lo
consultan el **administrador** y el rol **ventas**.

Los datos que se repiten (proveedores, clientes finales, datos fiscales de las
empresas que facturan, asesores, ejecutivos, formas de pago, usos de CFDI,
régimen fiscal y tipo de activo) viven en **catálogos**. En la versión 1 los
catálogos **se administran directamente en la base de datos**, fuera de la
aplicación; la app solo los consulta para alimentar los desplegables del
formulario. Los catálogos fiscales se siembran con las **listas oficiales de
las normas fiscales de México**.

La versión 1 maneja **un solo tipo de activo: Auto**. La ficha del equipo
pide sus siete campos siempre, y el diseño queda preparado para que, más
adelante, cada tipo de activo defina sus propios campos.

El PDF se arma a partir de una **plantilla configurable**: el logo, el nombre
de la empresa, la dirección y el correo del pie se toman de la configuración,
de modo que la misma aplicación sirve para más de una marca.

## Funcionalidad

### Catálogos base

Los catálogos se cargan y se mantienen **directamente en la base de datos**:
no hay pantallas de alta ni de edición dentro de la aplicación en esta
versión. El catálogo de **proveedores** guarda razón social, RFC, dirección,
teléfono, asesor, correo del asesor, contrato y ejecutivo; el de **clientes
finales** guarda nombre, RFC (su identificador), número de contrato y tipo de
persona (física o moral); el de **datos fiscales de las empresas** guarda razón
social, RFC, régimen fiscal, domicilio fiscal y correo, y es el que alimenta
el bloque "Facturar a"; el de **asesores** y el de **ejecutivos** guardan
nombre y correo. Los catálogos de **método de pago**, **forma de pago**, **uso
de CFDI** y **régimen fiscal** se cargan con las listas oficiales fiscales
mexicanas. Cada catálogo se consulta en el formulario con búsqueda por texto.

### Captura de la orden de compra

El solicitante elige al proveedor, al asesor y a la empresa a la que se va a
facturar, y captura el resto de los datos: **el nombre, el RFC y el tipo de
persona del cliente final**, fecha, forma de pago, uso de CFDI, tipo de activo,
fecha programada de pago y la ficha del equipo con su link web de imagen. El
**número de orden lo asigna la aplicación** al guardar (consecutivo, desde
`0001`) y el **número de contrato lo captura el administrador**. La orden guarda
**un solo equipo**, como en el PDF de referencia, y **todos los campos de la
ficha del equipo son obligatorios**: marca, modelo, versión, año modelo, color,
número de serie y equipo. El año modelo admite como máximo diez años hacia
atrás. El sistema calcula el importe de la partida, el subtotal y el descuento, y el
**total es el subtotal menos el descuento**: los vehículos ya traen el IVA
incluido, así que **no se calcula ni se imprime IVA**. La orden guarda un
**estatus** —borrador, enviada, autorizada o cancelada— que el **administrador**
mueve desde la edición de la orden: se registra únicamente como dato, sin
disparar notificaciones ni flujos de aprobación. Al guardar la orden se le
asigna la fecha y queda disponible su PDF.

### Emisión del PDF

El sistema genera el PDF de la orden a partir de la plantilla configurable. El
documento es de **tamaño A4**, en una sola página, y sigue el orden y el
espaciado del PDF de referencia
[`reference/planb-orden-de-compra.pdf`](reference/planb-orden-de-compra.pdf):

| Bloque | Contenido |
|---|---|
| Encabezado | Título "Orden de Compra" a la izquierda y el logo de la empresa a la derecha (ambos de la plantilla configurable) |
| Banda superior | "Contrato:" (el número de contrato de la orden), "No. Orden:" (el número que asigna la aplicación) y "Fecha:" (la fecha de emisión) |
| Bloque izquierdo | "Proveedor:" con empresa, RFC, dirección, asesor y correo |
| Bloque derecho | "Facturar a:" con empresa, RFC, dirección y régimen fiscal |
| Banda del cliente final | "Usuario Final:" con el prefijo (PM)/(PF) y el nombre, y "RFC:" del cliente |
| Ficha del equipo | Título "Detalles del Equipo:" y tabla de marca, modelo, año, color, versión, no. de serie y equipo, con la imagen del producto a la derecha |
| Importes | Cantidad, precio unitario y total de la partida; subtotal, descuento y total; a la derecha, fecha de pago, método de pago, uso de CFDI y forma de pago |
| Notas | "Importante:" con los dos textos fijos de confirmación e instrucción |
| Firmas | Tres columnas: "Solicitado por:", "Aprobado por:" y "Firma de Autorización:" |
| Pie | Filete rojo y la dirección de la empresa |

El **nombre completo de quien capturó la orden** (el de la cuenta con la que
inició sesión) se imprime como "Ejecutivo:" en la columna "Solicitado por:"; la
columna "Aprobado por:" deja la línea del director en blanco para completarla a
mano, igual que el espacio de firma. La imagen del equipo se obtiene de un link
web, por lo que el PDF se arma con la imagen descargada de esa dirección. El
**logo de la marca viaja con la aplicación** y solo se sustituye cuando se
configura `APP_TEMPLATE__LOGO_URL`; si ese link no se alcanza, el documento se
arma igual con el logo del paquete, de modo que la orden siempre sale con la
esquina superior derecha estampada.

### Historial de órdenes de compra

Existe una lista con todas las órdenes de compra: número, fecha, cliente
final, equipo, total y estatus. La consultan el **administrador** y el rol
**ventas**, que pueden abrir el detalle de cualquier orden y volver a
descargar su PDF. El **administrador** además edita la orden (cambia su estatus
y su número de contrato) y puede eliminarla.

La lista se filtra con un campo de búsqueda por texto que encuentra por
**número de orden**, **número de contrato** y **nombre del cliente final**,
y con un filtro de **estatus**.

## Campos a capturar

Los ejemplos de la columna "PDF de referencia" son los valores del documento
`reference/planb-orden-de-compra.pdf`.

### Encabezado

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Título | Orden de Compra | Fijo |
| Logo | Plan b) Arrendadora | De la plantilla configurable, no se captura por orden |
| Contrato | OC - 20261234 | **El número de contrato de la orden**; lo asigna el administrador y se imprime en la banda superior |
| No. Orden | 531 | **Lo genera la aplicación** al guardar la orden: consecutivo, desde `0001` |
| Fecha | 11/09/2026 | Fecha de emisión de la orden, formato dd/mm/aaaa; la asigna el sistema al guardar |

### Bloque de proveedor (catálogo de proveedores)

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Proveedor (razón social) | MABER MOTORS SAPI DE CV | Se imprime como "Empresa:"; se elige del catálogo de proveedores |
| R.F.C. | MMO1808067L7 | Del proveedor seleccionado |
| Dirección | Avenida 5 de Febrero 9940 / Jurica / Querétaro / 76100 / Querétaro | Del proveedor seleccionado, se imprime en varias líneas |
| Asesor | Jossymar López Cakoulides | Se elige del catálogo de asesores (del proveedor) |
| Correo | J.lopez2@jlr.maberqro.com | Correo del asesor seleccionado |
| Teléfono, contrato y ejecutivo | *no se imprimen* | Siguen en el catálogo del proveedor, pero el documento no los muestra |

### Bloque de "Facturar a" (catálogo de datos fiscales de empresas)

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Facturar a | Plan B Administración de Activos S.A. de C.V. | Se imprime como "Empresa:"; se elige del catálogo de datos fiscales de empresas |
| R.F.C. | PMV170528N74 | Del registro seleccionado |
| Dirección (domicilio fiscal) | Av. Moctezuma 3515 Planta baja / Hotel Presidente Local 4E / Col. Cd. del Sol 45050 / Zapopan, Jalisco | Del registro seleccionado (calle, número, interior, colonia, CP, municipio, estado, país) |
| Ejecutivo y correo | *no se imprimen* | Siguen en el catálogo de la empresa que factura, pero el documento no los muestra |
| Régimen fiscal | *no aparece en el ejemplo* | **Se imprime como cuarta fila** del bloque; dato fiscal del catálogo, con la lista oficial del SAT (601–606) |
| Método de pago | PPD | Catálogo oficial: PPD (pago en parcialidades o diferido) o PUE (pago único) |
| Forma de pago | 99 | Catálogo oficial de formas de pago del SAT (01–23 y 99 otros) |
| Uso de CFDI | I03 Equipo de Transporte | Catálogo oficial de usos de CFDI del SAT (A01–A15 ingresos, B01–B11 egresos, I01–I08 inversión, D01–D08 nómina) |

### Texto estándar y fecha de pago

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Texto de confirmación | "Agradeceremos suministrar la unidad descrita a continuación de acuerdo a los términos establecidos en la presente Orden de Compra." | **Fijo**, no se edita; primer punto de la sección "Importante:" |
| Texto de instrucción | "Favor de no entregar la unidad y/o equipo hasta recibir una instrucción por correo de los ejecutivos de ventas de (La Empresa Solicitante)." | **Fijo**, no se edita; segundo punto de la sección "Importante:" |
| Fecha programada de pago | 17/09/2026 | Fecha en que se programó el pago al proveedor; se imprime como "Fecha de Pago:" en la tabla de importes |

### Cliente final

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Usuario final | (PF) VICTOR MANUEL GUERRERO GONZALEZ | **Se captura en el formulario** con su nombre y su RFC; el prefijo (PM)/(PF) se imprime antes del nombre |
| RFC | GUGV720701FB8 | **Es el identificador único del cliente**; no puede repetirse. El cliente se registra o se actualiza por su RFC |
| Tipo de persona | PF (persona física) | PM (persona moral) / PF; se marca con una casilla y se imprime como prefijo junto al nombre |

### Ficha del equipo (un solo equipo por orden)

Todos los campos de la ficha son **obligatorios**, en la versión 1. El
documento los imprime en el orden del ejemplo: marca, modelo, año, color,
versión, no. de serie y equipo.

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Marca | LAND ROVER | Obligatorio |
| Modelo (unidad) | DEFENDER | Obligatorio |
| Año | 2026 | Obligatorio, cuatro dígitos, **máximo diez años hacia atrás** (no puede ser anterior a año actual − 10) |
| Color | Sargasso Blue | Obligatorio |
| Versión | 110 L663 4.4 V8 P8S AWD 5DR SWB OCTA | Obligatorio |
| No. de serie | SALEA7B92T2636850 | Obligatorio |
| Equipo | El propio de la versión | Obligatorio: describe el equipo incluido con la unidad |
| Imagen del producto | foto del Defender | **Link web (URL) de una imagen**; el sistema la descarga al generar el PDF |
| Tipo de activo | *no aparece como campo propio* | Catálogo: **Auto**, **Maquinaria** y **Equipo**; el modelo queda preparado para que cada tipo defina sus campos |

### Importes

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Cant. | 1 | Número entero mayor que cero |
| Precio Unit | $5,300,000.00 | Importe con dos decimales y signo de pesos |
| Total | $5,300,000.00 | Cantidad × precio unitario, calculado por el sistema |
| Descuento | $0.00 | Importe capturado |
| Subtotal | $5,300,000.00 | Suma de los totales de las partidas |
| IVA | *no aparece en el PDF* | **No se calcula ni se imprime**: los vehículos ya lo traen |
| Total | $5,300,000.00 | **Subtotal − descuento** |

### Cierre y pie de página

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Importante | "Agradeceremos suministrar la unidad…" / "Favor de no entregar la unidad…" | **Textos fijos**, no se editan |
| Solicitado por | Javier Velazquez | **Nombre completo** de la cuenta que capturó la orden (se llena solo), como "Ejecutivo:" |
| Aprobado por | Javier Velázquez | La línea del director **queda en blanco** para completarla a mano |
| Firma de Autorización | firma manuscrita | **Espacio en blanco** para imprimir y firmar a mano |
| Estatus | *no aparece en el PDF* | Catálogo: borrador, enviada, autorizada, cancelada. **Solo el administrador lo mueve** desde la edición de la orden; se guarda como dato, sin avisos ni aprobaciones |
| Impreso | *no aparece en el PDF* | La marca de impresión y el correo **se eliminan** del pie |
| Pie | Av. Moctezuma 3515… | Filete rojo y la dirección, de la plantilla configurable |

## Catálogos y sus valores

En la versión 1 todos los catálogos se administran **directamente en la base
de datos**; la app solo los consulta.

| Catálogo | Valores de arranque | Notas |
|---|---|---|
| Proveedores | MABER MOTORS SAPI DE CV · RFC MMO1808067L7 | Se dan de alta los que PlanB use |
| Clientes finales (ID = RFC) | VICTOR MANUEL GUERRERO GONZALEZ · RFC GUGV720701FB8 · PF | El cliente se registra o se actualiza por su RFC al capturar la orden |
| Datos fiscales de empresas | Plan B Administración de Activos S.A. de C.V. · RFC PMV170428N74 · régimen fiscal | Campos: razón social, RFC, régimen fiscal, domicilio fiscal, correo |
| Asesores | Jossymar López Cakoulides · J.lopez2@jlr.maberqro.com | Asesor del proveedor |
| Ejecutivos | Alejandra Cerda | Personal de la empresa que participa en la orden |
| Método de pago | PPD (pago en parcialidades o diferido) · PUE (pago único) | Lista oficial `c_MetodoPago` del SAT |
| Forma de pago | 01 Efectivo · 02 Cheque · 03 Transferencia SPEI · 04 Tarjeta de crédito · 08 Pago en especie · 20 Depósito en efectivo · 99 Otros | Lista oficial `c_FormaPago` del SAT, completa |
| Uso de CFDI | I03 Equipo de Transporte · I04 … · (A01–A15, B01–B11, I01–I08, D01–D08) | Lista oficial `c_usoCFDI` del SAT, completa |
| Régimen fiscal | 601 General de Ley Personas Morales · 602 General de Ley Personas Físicas · 603 Actividades empresariales y profesionales (PF) · 604 Actividades empresariales y profesionales (PM) · 605 Actividades empresariales con ingresos a través de plataformas digitales · 606 Simplificado de Confianza (RESICO) | Lista oficial `c_RegimenFiscal` del SAT, completa |
| Tipo de activo | Auto · Maquinaria · Equipo | El catálogo admite más tipos después |

## Acceso y permisos

| Acción | Quién puede |
|---|---|
| Capturar una orden de compra y descargar su PDF | Rol **ventas** y **admin** |
| Ver el **historial de órdenes de compra** (la lista) y abrir cualquier orden | Rol **ventas** y **admin** |
| Editar una orden (número de contrato y estatus) y eliminar órdenes | **Solo `admin`** |
| Administrar los usuarios (alta, edición y borrado) | **Solo `admin`** |
| Administrar los catálogos | **Directamente en la base de datos**, fuera de la aplicación (versión 1) |
| Proveedor y cliente final | **No acceden al sistema**; reciben el PDF que el usuario descarga y envía por sus propios medios |

## Requisitos

### Sistema de diseño

- [ ] La interfaz y la vista previa del PDF siguen el sistema de diseño
      documentado en `docs/architecture/DESIGN.md`.
- [ ] Color, tipografía, espaciado, radios, profundidad y movimiento se toman
      de los tokens del sistema de diseño; el módulo no define estilos
      paralelos.
- [ ] Los campos de RFC, número de contrato, número de serie y montos usan
      tipografía monoespaciada con `tabular-nums`.
- [ ] Los importes se muestran con separador de miles y dos decimales, y las
      fechas en formato `DD/MM/YYYY`.
- [ ] Los componentes reutilizables se toman de las hojas de estilo de
      `components/` antes de crear uno nuevo.
- [ ] Los títulos, etiquetas y botones usan tipo oración; el rojo
      institucional solo se usa en el tercer nivel de jerarquía visual.

### Catálogos base

- [ ] Los catálogos se administran directamente en la base de datos, sin
      pantallas de alta ni edición en la aplicación.
- [ ] El formulario permite elegir proveedor, asesor, ejecutivo, empresa que
      factura, tipo de activo, método de pago, forma de pago, uso de CFDI y
      régimen fiscal desde sus catálogos.
- [ ] Los catálogos se consultan con búsqueda por texto.
- [ ] El cliente final **se captura en el formulario** (nombre, RFC y tipo de
      persona) y se registra o actualiza por su RFC.
- [ ] Los catálogos de método de pago, forma de pago, uso de CFDI y régimen
      fiscal se cargan con las listas oficiales de las normas fiscales
      mexicanas.

### Captura de la orden de compra

- [ ] El solicitante elige el proveedor, el asesor, el ejecutivo y la empresa
      a la que se factura desde sus catálogos.
- [ ] El solicitante captura el **nombre, el RFC y el tipo de persona** del
      cliente final (PM o PF).
- [ ] El sistema completa automáticamente los datos que pertenecen al
      proveedor, al asesor y a la empresa que factura.
- [ ] **El número de orden lo asigna la aplicación** al guardar: consecutivo,
      desde `0001`.
- [ ] El **número de contrato lo captura el administrador**; el resto de los
      roles lo ven en solo lectura.
- [ ] El solicitante captura la fecha, la fecha programada de pago, la forma
      de pago, el uso de CFDI y el tipo de activo.
- [ ] El solicitante captura la ficha del equipo: marca, modelo, versión, año
      modelo, color, no. de serie y equipo, **todos obligatorios**.
- [ ] El sistema no acepta un año modelo anterior a diez años.
- [ ] El solicitante pega el link web de la imagen del equipo.
- [ ] El solicitante captura cantidad, precio unitario y, si aplica, descuento.
- [ ] El sistema calcula el total de la partida, el subtotal, el descuento y el
      total, que es **el subtotal menos el descuento**.
- [ ] El sistema **no calcula IVA**: los vehículos ya lo traen.
- [ ] El **administrador** mueve el estatus de la orden (borrador, enviada,
      autorizada o cancelada) desde la edición de la orden.
- [ ] El sistema guarda el estatus como dato, sin generar avisos ni flujo de
      aprobación.
- [ ] Al guardar la orden, el sistema le asigna la fecha.

### Emisión y distribución del PDF

- [ ] El usuario puede descargar el PDF de una orden guardada.
- [ ] El PDF es de tamaño A4, en una sola página, y sigue el orden y el
      espaciado del documento de referencia.
- [ ] El PDF **siempre** cabe en una sola página: si un valor es muy largo se
      reduce el tamaño de la tipografía y, en último caso, se acorta el texto
      con puntos suspensivos.
- [ ] El PDF lleva el logo y el título "Orden de Compra".
- [ ] El PDF muestra la banda superior con el contrato de la orden, el
      número asignado por la aplicación y la fecha de emisión.
- [ ] El PDF muestra el bloque del proveedor con empresa, RFC, dirección,
      asesor y correo.
- [ ] El PDF muestra el bloque de "Facturar a" con empresa, RFC, dirección,
      régimen fiscal.
- [ ] El PDF muestra el método de pago, la forma de pago, el uso de CFDI y la
      fecha de pago.
- [ ] El PDF muestra los dos textos fijos de la sección "Importante:".
- [ ] El PDF muestra los datos del cliente final con su prefijo y su RFC.
- [ ] El PDF muestra la ficha del equipo con la imagen descargada del link web
      capturado.
- [ ] El PDF muestra la tabla de cantidad, precio unitario y total, el
      subtotal, el descuento y el total; **sin IVA**.
- [ ] El PDF muestra el nombre de quien solicitó y deja en blanco la línea del
      director y el espacio de firma.
- [ ] El PDF cierra con el filete rojo y la dirección de la empresa.
- [ ] El PDF se puede volver a descargar y sale igual que la primera vez.
- [ ] La distribución al proveedor, al agente vendedor y al cliente final se
      hace por fuera del sistema: el usuario descarga el PDF y lo envía.

### Historial de órdenes de compra

- [ ] El administrador y el rol **ventas** pueden ver la lista de todas las
      órdenes de compra, con número, fecha, cliente, equipo, total y estatus.
- [ ] Pueden abrir el detalle de cualquier orden y volver a descargar su PDF.
- [ ] El **administrador** puede editar cualquier orden (número de contrato y
      estatus) y eliminarla.
- [ ] El rol **ventas** no puede editar ni eliminar órdenes.
- [ ] El sistema no muestra a un cliente las órdenes de otro.

## Decisiones confirmadas

| # | Decisión |
|---|---|
| 1 | El número de orden **lo genera la aplicación** al guardar: consecutivo, desde `0001` |
| 2 | El régimen fiscal **se imprime** en el bloque "Facturar a", como cuarta fila; el bloque **no muestra** el ejecutivo ni el correo de la empresa que factura |
| 3 | **El IVA se elimina del sistema**: los vehículos ya lo traen y el total es el subtotal menos el descuento |
| 4 | La distribución del PDF es **externa**: se descarga y se envía por fuera |
| 5 | Los catálogos se administran **directamente en la base de datos** en la versión 1 |
| 6 | La ficha del equipo es de siete campos obligatorios (marca, modelo, versión, año modelo, color, no. de serie y equipo) y el catálogo de tipo de activo ofrece Auto, Maquinaria y Equipo |
| 7 | El año modelo admite como máximo **diez años hacia atrás** |
| 8 | La interfaz y la vista previa del PDF siguen el **sistema de diseño** de `docs/architecture/DESIGN.md`: sus tokens y componentes son la fuente de verdad |
| 9 | El documento oficial sigue el diseño de `reference/planb-orden-de-compra.pdf`: título y logo, banda de contrato/orden/fecha, bloques de proveedor y "Facturar a", banda del cliente final, ficha del equipo con imagen, importes, notas fijas, firmas y pie |
| 10 | La banda superior imprime como "Contrato:" el **número de contrato de la orden**, que asigna el administrador |
| 11 | La columna "Aprobado por:" se deja **en blanco** para completarla a mano, igual que el espacio de firma |
| 12 | El pie del documento lleva **solo el filete rojo y la dirección**: se eliminan la marca de impresión y el correo |
| 13 | El **cliente final se captura en el formulario** (nombre, RFC y tipo de persona PM/PF) y se registra o actualiza por su RFC |
| 14 | El **estatus lo mueve el administrador** desde la edición de la orden; el resto de los roles no edita ni elimina órdenes |

## Fuera de alcance de la versión 1

- Pantallas de alta y edición de catálogos dentro de la app.
- Envío automático del PDF por correo.
- Tipos de activo con campos específicos por tipo.
- Flujo de aprobación del estatus (notificaciones, comparaciones).
- Historial visible para roles distintos al director general.
