---
version: 1.1.0
updated: 2026-12-14
---

# orden-compra — Especificación funcional

> **Estado: v1.1 — cerrado con el cliente.** Definido a partir del PDF de
> referencia [`reference/26009-orden-de-compra.pdf`](reference/26009-orden-de-compra.pdf)
> (Orden de compra 531 de FQ Leasing) y de las decisiones del cliente.
> Los puntos marcados con **[POR CONFIRMAR]** siguen abiertos.

## Descripción general

La aplicación permite capturar una **orden de compra** de un activo (equipo,
maquinaria, vehículo de transporte o auto de lujo) y emitirla como **PDF con
el formato oficial de la arrendadora**. Cada orden va dirigida a un **cliente
final** (quien va a usar el activo), identificado por su **RFC**, y guarda su
**número de contrato**. El número de orden lo captura el usuario a mano. El
documento generado replica la estructura del PDF de referencia: encabezado con
el logo y los datos de la empresa, bloque de proveedor, bloque de "Facturar
a", datos del cliente final, ficha del equipo con su imagen, tabla de
importes, nota, espacio de firma y pie de página.

La orden se imprime en PDF y se distribuye a varias personas: el **proveedor**,
el **agente vendedor** y el **cliente final**. El **historial de órdenes de
compra** (la lista) es privado y solo lo consulta el **perfil del director
general** de la empresa.

Todo lo que se repite (proveedores, clientes finales, datos fiscales de las
empresas que facturan, asesores, ejecutivos, formas de pago, usos de CFDI,
tipos de activo) se registra una vez en **catálogos** y después se elige con un
desplegable al capturar la orden, para no volver a escribirlo a mano. Los
catálogos fiscales se siembran con las **listas oficiales de las normas
fiscales de México**.

El PDF se arma a partir de una **plantilla configurable**: el logo, el nombre
de la empresa, la dirección y el correo del pie se toman de la configuración,
de modo que la misma aplicación sirve para más de una marca.

## Funcionalidad

### Catálogos base

El usuario administra los catálogos que alimentan el formulario. El catálogo
de **proveedores** guarda razón social, RFC, dirección, teléfono, asesor,
correo del asesor, contrato y ejecutivo; el de **clientes finales** guarda
nombre, RFC (su identificador), número de contrato y tipo de persona (física o
moral); el de **datos fiscales de las empresas** guarda razón social, RFC,
régimen fiscal, domicilio fiscal y correo, y es el que alimenta el bloque
"Facturar a"; el de **asesores** y el de **ejecutivos** guardan nombre y
correo. Los catálogos de **método de pago**, **forma de pago** y **uso de CFDI**
se cargan con las listas oficiales fiscales mexicanas y se seleccionan de
esa lista. Cada catálogo se consulta en una lista con búsqueda por texto, y
desde ahí se da de alta o se edita un registro.

### Captura de la orden de compra

El solicitante elige al cliente final, al proveedor y a la empresa a la que se
va a facturar, y captura el resto de los datos: número de orden (a mano),
fecha, forma de pago, uso de CFDI, tipo de activo, fecha programada de pago y
la ficha del equipo con su link web de imagen. La orden guarda **un solo
equipo**, como en el PDF de referencia, y **todos los campos de la ficha del
equipo son obligatorios**: marca, unidad, versión, año modelo, color, número
de serie y equipo. El sistema aplica el **IVA del 16 %** y calcula el importe
de la partida, el subtotal, el descuento y el total. La orden guarda un
**estatus** —borrador, enviada, autorizada o cancelada— que se registra
únicamente como dato, sin disparando notificaciones ni flujos de aprobación.
Al guardar la orden se le asigna la fecha y queda disponible su PDF.

### Emisión y distribución del PDF

El sistema genera el PDF de la orden a partir de la plantilla configurable: el
logo y los datos de la empresa, el título "Orden de compra", la fecha y el
número de la orden; el bloque del proveedor con su RFC, dirección, teléfono,
asesor, correo, contrato y ejecutivo; el bloque de "Facturar a" con los datos
fiscales de la empresa elegida, con su RFC, domicilio fiscal y correo; el
método y la forma de pago y el uso de CFDI; el texto estándar de
confirmación, que es fijo; la fecha programada de pago; los datos del cliente
final con su RFC y su número de contrato; la ficha del equipo (marca, unidad,
versión, año modelo, color, número de serie, equipo incluido) con la imagen
del producto; la tabla de importes con el IVA y los totales; la nota, que
también es fija; el nombre de quien solicitó y el espacio de firma en blanco;
y el pie con la fecha y hora de impresión, la dirección y el correo de la
empresa. La imagen del equipo y el logo se obtienen de un link web, por lo que
el PDF se arma con las imágenes descargadas de esas direcciones. El PDF
impreso se entrega al proveedor, al agente vendedor y al cliente final.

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
| Nº de orden | 531 | **Lo captura el usuario a mano**; obligatorio. Se recomienda que no se repita **[POR CONFIRMAR]** |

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
| Facturar a | FQ INVEST S.A. de C.V. | Se elige del catálogo de datos fiscales de empresas |
| R.F.C. | FIN210524NV5 | Del registro seleccionado |
| Régimen fiscal | *no aparece en el PDF* | **Dato fiscal del catálogo**; se carga con la lista oficial del SAT (601–606) y se imprime en el bloque **[POR CONFIRMAR]** |
| Domicilio fiscal | Av. Moctezuma 3515 Planta baja / Hotel Presidente Local 4D / Col. Cd. del Sol 45050 / Zapopan, Jalisco | Del registro seleccionado (calle, número, interior, colonia, CP, municipio, estado, país) |
| Correo | direccion@fqleasing.mx | Del registro seleccionado |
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

Todos los campos de la ficha son **obligatorios**.

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Marca | LAND ROVER | Obligatorio |
| Unidad | DEFENDER | Obligatorio |
| Versión | 110 L663 4.4 V8 P8S AWD 5DR SWB OCTA | Obligatorio |
| Año modelo | 2026 | Obligatorio, cuatro dígitos **[POR CONFIRMAR]** rango |
| Color | Sargasso Blue | Obligatorio |
| No. de serie | SALEA7B92T2636850 | Obligatorio |
| Equipo | El propio de la versión | Obligatorio: describe el equipo incluido con la unidad |
| Imagen del producto | foto del Defender | **Link web (URL) de una imagen**; el sistema la descarga al generar el PDF |
| Tipo de activo | *no aparece como campo propio* | Catálogo: equipo, maquinaria, vehículo de transporte, auto de lujo |

### Importes

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Cantidad | 1 | Número entero mayor que cero |
| Precio/Uni. | $5,300,000.00 | Importe con dos decimales y signo de pesos |
| Total de la partida | $5,300,000.00 | Cantidad × precio unitario, calculado por el sistema |
| Subtotal | $5,300,000.00 | Suma de los totales de las partidas |
| Descuento | $0.00 | Importe capturado; se resta del subtotal |
| Base imponible | *no aparece en el PDF* | Subtotal − descuento |
| IVA | *no aparece en el PDF* | **16 % de la base imponible**, calculado por el sistema |
| Total | $5,300,000.00 | Base imponible + IVA |

### Cierre y pie de página

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Nota | "Favor de no entregar la unidad y/o Equipo hasta recibir una instrucción por escrito de nuestra parte." | **Fija**, no se edita |
| Solicitado por | Javier Velazquez | Usuario que capturó la orden (se llena solo) |
| Firma | firma manuscrita | **Espacio en blanco** para imprimir y firmar a mano |
| Estatus | *no aparece en el PDF* | Catálogo: borrador, enviada, autorizada, cancelada. **Solo se guarda** como dato; no dispara avisos ni aprobaciones |
| Impreso | 11/09/26, 1:18:37 p.m. | Automático: fecha y hora de generación del PDF |
| Pie | Av. Moctezuma 3515… / javier@fqleasing.mx | De la plantilla configurable |

## Catálogos y sus valores

| Catálogo | Valores de arranque | Notas |
|---|---|---|
| Proveedores | MABER MOTORS SAPI DE CV · RFC MMO1808067L7 | Se dan de alta los que PlanB use |
| Clientes finales (ID = RFC) | VICTOR MANUEL GUERRERO GONZALEZ · RFC GUGV720701FB8 · PF · contrato 26009 | Cada cliente guarda su número de contrato |
| Datos fiscales de empresas | FQ INVEST S.A. de C.V. · RFC FIN210524NV5 | Campos: razón social, RFC, régimen fiscal, domicilio fiscal, correo |
| Asesores | Jossymar López Cakoulides · J.lopez2@jlr.maberqro.com | Asesor del proveedor |
| Ejecutivos | Alejandra Cerda | Personal de la empresa que participa en la orden |
| Método de pago | PPD (pago en parcialidades o diferido) · PUE (pago único) | Lista oficial `c_MetodoPago` del SAT |
| Forma de pago | 01 Efectivo · 02 Cheque · 03 Transferencia SPEI · 04 Tarjeta de crédito · 08 Pago en especie · 20 Depósito en efectivo · 99 Otros | Lista oficial `c_FormaPago` del SAT, completa |
| Uso de CFDI | I03 Equipo de Transporte · I04 … · (A01–A15, B01–B11, I01–I08, D01–D08) | Lista oficial `c_usoCFDI` del SAT, completa |
| Régimen fiscal | 601 General de Ley Personas Morales · 602 General de Ley Personas Físicas · 603 Actividades empresariales y profesionales (PF) · 604 Actividades empresariales y profesionales (PM) · 605 Actividades empresariales con ingresos a través de plataformas digitales · 606 Simplificado de Confianza (RESICO) | Lista oficial `c_RegimenFiscal` del SAT, completa |
| Tipo de activo | equipo · maquinaria · vehículo de transporte · auto de lujo | Define los campos obligatorios de la ficha del equipo **[POR CONFIRMAR]** |

## Acceso y permisos

| Acción | Quién puede |
|---|---|
| Capturar una orden de compra y descargarla en PDF | Personal de la empresa (agente vendedor) |
| Administrar catálogos | Personal autorizado (altas y edición de proveedores, clientes, datos fiscales, asesores, ejecutivos) |
| Ver el **historial de órdenes de compra** (la lista) y abrir cualquier orden | **Solo el perfil del director general** |
| Proveedor y cliente final | **No acceden al sistema**; reciben el PDF impreso o distribuido por correo **[POR CONFIRMAR]** si la distribución se hace desde la app |

## Requisitos

### Catálogos base

- [ ] El usuario puede consultar, dar de alta y editar proveedores.
- [ ] El usuario puede consultar, dar de alta y editar clientes finales.
- [ ] El sistema impide registrar dos clientes finales con el mismo RFC.
- [ ] El cliente final guarda su número de contrato.
- [ ] El usuario puede consultar, dar de alta y editar datos fiscales de
      empresas (razón social, RFC, régimen fiscal, domicilio fiscal, correo).
- [ ] El usuario puede consultar y elegir asesor, ejecutivo y tipo de activo
      desde sus catálogos.
- [ ] Los catálogos de método de pago, forma de pago, uso de CFDI y régimen
      fiscal se cargan con las listas oficiales de las normas fiscales
      mexicanas.
- [ ] Los catálogos se consultan con búsqueda por texto.

### Captura de la orden de compra

- [ ] El solicitante elige el cliente final, el proveedor y la empresa a la
      que se factura desde sus catálogos.
- [ ] El sistema completa automáticamente los datos que pertenecen al
      proveedor, al asesor, al cliente final y a la empresa que factura.
- [ ] El solicitante captura a mano el número de la orden.
- [ ] El solicitante captura la fecha, la fecha programada de pago, la forma
      de pago, el uso de CFDI y el tipo de activo.
- [ ] El solicitante captura la ficha del equipo: marca, unidad, versión, año
      modelo, color, no. de serie y equipo, **todos obligatorios**.
- [ ] El solicitante pega el link web de la imagen del equipo.
- [ ] El solicitante captura cantidad, precio unitario y, si aplica, descuento.
- [ ] El sistema calcula el total de la partida, el subtotal, la base
      imponible, el IVA del 16 % y el total.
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
- [ ] La orden se puede distribuir al proveedor, al agente vendedor y al
      cliente final.

### Historial de órdenes de compra

- [ ] El director general puede ver la lista de todas las órdenes de compra,
      con número, fecha, cliente, equipo, total y estatus.
- [ ] El director general puede abrir el detalle de cualquier orden y volver
      a descargar su PDF.
- [ ] El personal que captura órdenes **no** puede ver el historial.
- [ ] El sistema no muestra a un cliente las órdenes de otro.

## Decisiones por confirmar

1. ¿El número de orden capturado a mano debe ser único (el sistema rechaza
   repetidos) o puede repetirse?
2. ¿El bloque "Facturar a" muestra el régimen fiscal en el PDF, o el catálogo
   solo lo usa para otros efectos?
3. ¿El IVA del 16 % se calcula también sobre el descuento o el descuento se
   aplica después del IVA?
4. ¿La distribución del PDF al proveedor, al agente vendedor y al cliente se
   hace desde la aplicación (correo) o el usuario lo comparte por fuera?
5. ¿Quién puede dar de alta y editar los catálogos: solo el director general
   o también el agente vendedor?
6. ¿El tipo de activo condiciona qué campos de la ficha del equipo son
   obligatorios, o los siete campos lo son siempre?
7. ¿El año modelo tiene un rango permitido (por ejemplo, del año actual hasta
   cinco años atrás)?
