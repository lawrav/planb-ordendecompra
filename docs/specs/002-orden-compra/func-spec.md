---
version: 1.3.0
updated: 2026-12-14
---

# orden-compra — Especificación funcional

> **Estado: v1.3 — cerrado con el cliente.** Definido a partir del PDF de
> referencia [`reference/26009-orden-de-compra.pdf`](reference/26009-orden-de-compra.pdf)
> (Orden de compra 531 de FQ Leasing) y de las decisiones del cliente.
> La v1.3 agrega la referencia al sistema de diseño; no cambia el alcance
> funcional. No quedan puntos pendientes.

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

## Descripción general

La aplicación permite capturar una **orden de compra** de un activo y emitirla
como **PDF con el formato oficial de la arrendadora**. Cada orden va dirigida
a un **cliente final** (quien va a usar el activo), identificado por su
**RFC**, y guarda su **número de contrato**. El número de orden lo captura el
usuario a mano y puede repetirse. El documento generado replica la estructura
del PDF de referencia: encabezado con el logo y los datos de la empresa,
bloque de proveedor, bloque de "Facturar a", datos del cliente final, ficha
del equipo con su imagen, tabla de importes, nota, espacio de firma y pie de
página.

La orden se imprime en PDF y se reparte por fuera del sistema: el usuario
descarga el PDF y lo envía al **proveedor**, al **agente vendedor** y al
**cliente final**. El **historial de órdenes de compra** (la lista) es privado
y solo lo consulta el **perfil del director general** de la empresa.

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

El solicitante elige al cliente final, al proveedor y a la empresa a la que se
va a facturar, y captura el resto de los datos: número de orden (a mano),
fecha, forma de pago, uso de CFDI, tipo de activo, fecha programada de pago y
la ficha del equipo con su link web de imagen. La orden guarda **un solo
equipo**, como en el PDF de referencia, y **todos los campos de la ficha del
equipo son obligatorios**: marca, unidad, versión, año modelo, color, número
de serie y equipo. El año modelo admite como máximo diez años hacia atrás.
El sistema aplica el **IVA del 16 % sobre el importe después del descuento** y
calcula el importe de la partida, el subtotal, el descuento, la base
imponible, el IVA y el total. La orden guarda un **estatus** —borrador,
enviada, autorizada o cancelada— que se registra únicamente como dato, sin
disparar notificaciones ni flujos de aprobación. Al guardar la orden se le
asigna la fecha y queda disponible su PDF.

### Emisión del PDF

El sistema genera el PDF de la orden a partir de la plantilla configurable: el
logo y los datos de la empresa, el título "Orden de compra", la fecha y el
número de la orden; el bloque del proveedor con su RFC, dirección, teléfono,
asesor, correo, contrato y ejecutivo; el bloque de "Facturar a" con los datos
fiscales de la empresa elegida: razón social, RFC, régimen fiscal, domicilio
fiscal y correo; el método y la forma de pago y el uso de CFDI; el texto
estándar de confirmación, que es fijo; la fecha programada de pago; los datos
del cliente final con su RFC y su número de contrato; la ficha del equipo
(marca, unidad, versión, año modelo, color, número de serie, equipo
incluido) con la imagen del producto; la tabla de importes con el IVA y los
totales; la nota, que también es fija; el nombre de quien solicitó y el
espacio de firma en blanco; y el pie con la fecha y hora de impresión, la
dirección y el correo de la empresa. La imagen del equipo y el logo se
obtienen de un link web, por lo que el PDF se arma con las imágenes
descargadas de esas direcciones.

### Historial de órdenes de compra

Existe una lista con todas las órdenes de compra: número, fecha, cliente
final, equipo, total y estatus. **Solo el perfil del director general de la
empresa puede entrar a esta lista** y abrir el detalle de cualquier orden y
volver a descargar su PDF. El personal que captura órdenes trabaja sobre la
orden que está capturando y su PDF, sin acceso al historial.

## Campos a capturar

Los ejemplos de la columna "PDF de referencia" son los valores del documento
`26009 Orden de compra.pdf`.

### Encabezado

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Logo y datos de la empresa | LEASING / FQ INVEST | Vienen de la plantilla configurable, no se capturan por orden |
| Título | Orden de compra | Fijo |
| Fecha | 11/09/2026 | Fecha de emisión de la orden, formato dd/mm/aaaa; la asigna el sistema al guardar |
| Nº de orden | 531 | **Lo captura el usuario a mano**; obligatorio. **Puede repetirse** |

### Bloque de proveedor (catálogo de proveedores)

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Proveedor (razón social) | MABER MOTORS SAPI DE CV | Se elige del catálogo de proveedores |
| R.F.C. | MMO1808067L7 | Del proveedor seleccionado |
| Dirección | Avenida 5 de Febrero 9940 / Jurica / Querétaro / 76100 / Querétaro | Del proveedor seleccionado, se imprime en varias líneas |
| Teléfono | 442 522 8797 | Del proveedor seleccionado |
| Asesor | Jossymar López Cakoulides | Se elige del catálogo de asesores (del proveedor) |
| Correo del asesor | J.lopez2@jlr.maberqro.com | Del asesor seleccionado |
| Contrato | 26009 | Del proveedor seleccionado |
| Ejecutivo | Alejandra Cerda | Se elige del catálogo de ejecutivos de la empresa |

### Bloque de "Facturar a" (catálogo de datos fiscales de empresas)

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Facturar a | Plan B Administración de Activos S.A. de C.V. | Se elige del catálogo de datos fiscales de empresas |
| R.F.C. | PMV170428N74 | Del registro seleccionado |
| Régimen fiscal | *no aparece en el PDF* | **Se imprime** en el bloque; dato fiscal del catálogo, con la lista oficial del SAT (601–606) |
| Domicilio fiscal | Av. Moctezuma 3515 Planta baja / Hotel Presidente Local 4E / Col. Cd. del Sol 45050 / Zapopan, Jalisco | Del registro seleccionado (calle, número, interior, colonia, CP, municipio, estado, país) |
| Correo | hola@planbarrendadora.com | Del registro seleccionado |
| Método de pago | PPD | Catálogo oficial: PPD (pago en parcialidades o diferido) o PUE (pago único) |
| Forma de pago | 99 | Catálogo oficial de formas de pago del SAT (01–23 y 99 otros) |
| Uso de CFDI | I03 Equipo de Transporte | Catálogo oficial de usos de CFDI del SAT (A01–A15 ingresos, B01–B11 egresos, I01–I08 inversión, D01–D08 nómina) |

### Texto estándar y fecha de pago

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Texto de confirmación | "En confirmación a nuestras conversaciones telefónicas, agradeceremos suministrar la unidad descrita a continuación de acuerdo a los términos establecidos en la presente Orden de Compra" | **Fijo**, no se edita |
| Fecha programada de pago | 17/09/2026 | Fecha en que se programó el pago al proveedor, formato dd/mm/aaaa |

### Cliente final (catálogo de clientes)

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Usuario final | (PF) VICTOR MANUEL GUERRERO GONZALEZ | Se elige del catálogo de clientes; el prefijo (PF)/(PM) se imprime antes del nombre |
| RFC | GUGV720701FB8 | **Es el identificador único del cliente**; no puede repetirse |
| Número de contrato | *no existe en el PDF* | **Dato nuevo**: número de contrato del cliente final. Se guarda con el cliente y se imprime en la orden |
| Tipo de persona | PF (persona física) | PF / PM; se imprime como prefijo junto al nombre |

### Ficha del equipo (un solo equipo por orden)

Todos los campos de la ficha son **obligatorios**, en la versión 1.

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Marca | LAND ROVER | Obligatorio |
| Unidad | DEFENDER | Obligatorio |
| Versión | 110 L663 4.4 V8 P8S AWD 5DR SWB OCTA | Obligatorio |
| Año modelo | 2026 | Obligatorio, cuatro dígitos, **máximo diez años hacia atrás** (no puede ser anterior a año actual − 10) |
| Color | Sargasso Blue | Obligatorio |
| No. de serie | SALEA7B92T2636850 | Obligatorio |
| Equipo | El propio de la versión | Opcional: describe el equipo incluido con la unidad |
| Imagen del producto | foto del Defender | **Link web (URL) de una imagen**; el sistema la descarga al generar el PDF |
| Tipo de activo | *no aparece como campo propio* | Catálogo: en la versión 1 solo **Auto**; el modelo queda preparado para que cada tipo defina sus campos |

### Importes

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Cantidad | 1 | Número entero mayor que cero |
| Precio/Uni. | $5,300,000.00 | Importe con dos decimales y signo de pesos |
| Total de la partida | $5,300,000.00 | Cantidad × precio unitario, calculado por el sistema |
| Descuento | $0.00 | Importe capturado |
| Subtotal | $5,300,000.00 | Suma de los totales de las partidas |
| IVA | *no aparece en el PDF* | **16 % del subtotal**, es decir, aplicado **después** del descuento |
| Total | $5,300,000.00 | Subtotal + IVA |

### Cierre y pie de página

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Nota | "Favor de no entregar la unidad y/o Equipo hasta recibir una instrucción por escrito de nuestra parte." | **Fija**, no se edita |
| Solicitado por | Javier Velazquez | Usuario que capturó la orden (se llena solo) |
| Firma | firma manuscrita | **Espacio en blanco** para imprimir y firmar a mano |
| Estatus | *no aparece en el PDF* | Catálogo: borrador, enviada, autorizada, cancelada. **Solo se guarda** como dato; no dispara avisos ni aprobaciones |
| Impreso | 11/09/26, 1:18:37 p.m. | Automático: fecha y hora de generación del PDF |
| Pie | Av. Moctezuma 3515… / javier@planbarrendadora.com | De la plantilla configurable |

## Catálogos y sus valores

En la versión 1 todos los catálogos se administran **directamente en la base
de datos**; la app solo los consulta.

| Catálogo | Valores de arranque | Notas |
|---|---|---|
| Proveedores | MABER MOTORS SAPI DE CV · RFC MMO1808067L7 | Se dan de alta los que PlanB use |
| Clientes finales (ID = RFC) | VICTOR MANUEL GUERRERO GONZALEZ · RFC GUGV720701FB8 · PF · contrato 26009 | Cada cliente guarda su número de contrato |
| Datos fiscales de empresas | Plan B Administración de Activos S.A. de C.V. · RFC PMV170428N74 · régimen fiscal | Campos: razón social, RFC, régimen fiscal, domicilio fiscal, correo |
| Asesores | Jossymar López Cakoulides · J.lopez2@jlr.maberqro.com | Asesor del proveedor |
| Ejecutivos | Alejandra Cerda | Personal de la empresa que participa en la orden |
| Método de pago | PPD (pago en parcialidades o diferido) · PUE (pago único) | Lista oficial `c_MetodoPago` del SAT |
| Forma de pago | 01 Efectivo · 02 Cheque · 03 Transferencia SPEI · 04 Tarjeta de crédito · 08 Pago en especie · 20 Depósito en efectivo · 99 Otros | Lista oficial `c_FormaPago` del SAT, completa |
| Uso de CFDI | I03 Equipo de Transporte · I04 … · (A01–A15, B01–B11, I01–I08, D01–D08) | Lista oficial `c_usoCFDI` del SAT, completa |
| Régimen fiscal | 601 General de Ley Personas Morales · 602 General de Ley Personas Físicas · 603 Actividades empresariales y profesionales (PF) · 604 Actividades empresariales y profesionales (PM) · 605 Actividades empresariales con ingresos a través de plataformas digitales · 606 Simplificado de Confianza (RESICO) | Lista oficial `c_RegimenFiscal` del SAT, completa |
| Tipo de activo | Auto | En la v1 solo Auto; el catálogo admite más tipos después |

## Acceso y permisos

| Acción | Quién puede |
|---|---|
| Capturar una orden de compra y descargar su PDF | Personal de la empresa (agente vendedor) |
| Administrar los catálogos | **Directamente en la base de datos**, fuera de la aplicación (versión 1) |
| Ver el **historial de órdenes de compra** (la lista) y abrir cualquier orden | **Solo el perfil del director general** |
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
- [ ] El formulario permite elegir proveedor, cliente final, empresa que
      factura, asesor, ejecutivo, tipo de activo, método de pago, forma de
      pago, uso de CFDI y régimen fiscal desde sus catálogos.
- [ ] Los catálogos se consultan con búsqueda por texto.
- [ ] El catálogo de clientes finales usa el RFC como identificador único.
- [ ] Los catálogos de método de pago, forma de pago, uso de CFDI y régimen
      fiscal se cargan con las listas oficiales de las normas fiscales
      mexicanas.

### Captura de la orden de compra

- [ ] El solicitante elige el cliente final, el proveedor y la empresa a la
      que se factura desde sus catálogos.
- [ ] El sistema completa automáticamente los datos que pertenecen al
      proveedor, al asesor, al cliente final y a la empresa que factura.
- [ ] El solicitante captura a mano el número de la orden, que puede repetirse.
- [ ] El solicitante captura la fecha, la fecha programada de pago, la forma
      de pago, el uso de CFDI y el tipo de activo.
- [ ] El solicitante captura la ficha del equipo: marca, unidad, versión, año
      modelo, color, no. de serie y equipo, **todos obligatorios**.
- [ ] El sistema no acepta un año modelo anterior a diez años.
- [ ] El solicitante pega el link web de la imagen del equipo.
- [ ] El solicitante captura cantidad, precio unitario y, si aplica, descuento.
- [ ] El sistema calcula el total de la partida, el subtotal, el descuento, la
      base imponible, el IVA del 16 % aplicado después del descuento y el
      total.
- [ ] El solicitante puede elegir el estatus de la orden: borrador, enviada,
      autorizada o cancelada.
- [ ] El sistema guarda el estatus como dato, sin generar avisos ni flujo de
      aprobación.
- [ ] Al guardar la orden, el sistema le asigna la fecha.

### Emisión y distribución del PDF

- [ ] El usuario puede descargar el PDF de una orden guardada.
- [ ] El PDF lleva el logo y los datos de la empresa tomados de la plantilla
      configurable.
- [ ] El PDF muestra el título, la fecha y el número capturado de la orden.
- [ ] El PDF muestra el bloque del proveedor con RFC, dirección, teléfono,
      asesor, correo, contrato y ejecutivo.
- [ ] El PDF muestra el bloque de "Facturar a" con los datos fiscales de la
      empresa elegida: razón social, RFC, régimen fiscal, domicilio fiscal y
      correo.
- [ ] El PDF muestra el método de pago, la forma de pago y el uso de CFDI.
- [ ] El PDF muestra el texto estándar de confirmación, fijo, y la fecha
      programada de pago.
- [ ] El PDF muestra los datos del cliente final con su RFC y su número de
      contrato.
- [ ] El PDF muestra la ficha del equipo con la imagen descargada del link web
      capturado.
- [ ] El PDF muestra la tabla de cantidad, precio unitario y total, el
      subtotal, el descuento, el IVA del 16 % y el total.
- [ ] El PDF muestra la nota fija y el nombre de quien solicitó.
- [ ] El PDF deja un espacio en blanco para la firma.
- [ ] El PDF muestra en el pie la fecha y hora de impresión, la dirección y el
      correo de la empresa.
- [ ] El PDF se puede volver a descargar y sale igual que la primera vez.
- [ ] La distribución al proveedor, al agente vendedor y al cliente final se
      hace por fuera del sistema: el usuario descarga el PDF y lo envía.

### Historial de órdenes de compra

- [ ] El director general puede ver la lista de todas las órdenes de compra,
      con número, fecha, cliente, equipo, total y estatus.
- [ ] El director general puede abrir el detalle de cualquier orden y volver
      a descargar su PDF.
- [ ] El personal que captura órdenes **no** puede ver el historial.
- [ ] El sistema no muestra a un cliente las órdenes de otro.

## Decisiones confirmadas

| # | Decisión |
|---|---|
| 1 | El número de orden se captura a mano y **puede repetirse** |
| 2 | El régimen fiscal **se imprime** en el bloque "Facturar a" |
| 3 | El IVA del 16 % se aplica **después del descuento** |
| 4 | La distribución del PDF es **externa**: se descarga y se envía por fuera |
| 5 | Los catálogos se administran **directamente en la base de datos** en la versión 1 |
| 6 | La versión 1 maneja **solo el tipo de activo Auto**, con la ficha de siete campos obligatorios, y el modelo queda preparado para campos por tipo |
| 7 | El año modelo admite como máximo **diez años hacia atrás** |
| 8 | La interfaz y la vista previa del PDF siguen el **sistema de diseño** de `docs/architecture/DESIGN.md`: sus tokens y componentes son la fuente de verdad |

## Fuera de alcance de la versión 1

- Pantallas de alta y edición de catálogos dentro de la app.
- Envío automático del PDF por correo.
- Tipos de activo distintos a Auto y campos específicos por tipo.
- Flujo de aprobación del estatus (notificaciones, comparaciones).
- Historial visible para roles distintos al director general.
