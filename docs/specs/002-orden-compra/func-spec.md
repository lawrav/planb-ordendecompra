---
version: 1.0.0
updated: 2026-12-14
---

# orden-compra — Especificación funcional

> **Estado: borrador v1.** Definido a partir del PDF de referencia
> [`reference/26009-orden-de-compra.pdf`](reference/26009-orden-de-compra.pdf)
> (Orden de compra 531 de FQ Leasing) y de las decisiones tomadas con el
> cliente. Los campos, catálogos y reglas marcados como **[POR CONFIRMAR]** se
> cierran en la siguiente revisión.

## Descripción general

La aplicación permite capturar una **orden de compra** de un activo (equipo,
maquinaria, vehículo de transporte o auto de lujo) y emitirla como **PDF con
el formato oficial de la arrendadora**. Cada orden va dirigida a un
**cliente final** (quien-va a usar el activo), identificado por su **RFC**, y
queda registrada en su historial junto con el **número de contrato** con el que
se Contrata. El documento generado replica la estructura del PDF de
referencia: encabezado con el logo y los datos de la empresa, bloque de
proveedor, bloque de "Facturar a", datos del cliente final, ficha del equipo
con su imagen, tabla de importes, nota, espacio de firma y pie de página.

Todo lo que se repite (proveedores, clientes finales, empresas que facturan,
asesores, formas de pago, usos de CFDI, tipos de activo) se registra una vez
en **catálogos** y después se elige con un desplegable al capturar la orden,
para no volver a escribirlo a mano.

El PDF se arma a partir de una **plantilla configurable**: el logo, el nombre
de la empresa, la dirección y el correo del pie se toman de la configuración,
de modo que la misma aplicación sirve para más de una marca.

## Funcionalidad

### Catálogos base

El usuario administra los catálogos que alimentan el formulario. El catálogo
de **proveedores** guarda razón social, RFC, dirección, teléfono, asesor,
correo del asesor, contrato y ejecutivo; el de **clientes finales** guarda
nombre, RFC (su identificador), número de contrato y tipo de persona (física o
moral); el de **empresas que facturan** guarda razón social, RFC, dirección y
correo; el de **asesores** y el de **ejecutivos** guardan nombre y correo. Los
catálogos de **método de pago**, **forma de pago** y **uso de CFDI** guardan
códigos y descripciones tomados de la disposición fiscal. Cada catálogo se
consulta en una lista con búsqueda por texto, y desde ahí se da de alta o se
edita un registro.

### Captura de la orden de compra

El solicitante elige al cliente final, al proveedor y a la empresa a la que se
va a facturar, y captura el resto de los datos de la orden: fecha, forma de
pago, fecha programada de pago, tipo de activo y la ficha del equipo con su
imagen. La orden guarda un solo equipo, como en el PDF de referencia. El
sistema calcula el importe de la partida y los totales —subtotal, descuento y
total—, y la orden puede quedar en borrador hasta que esté lista. Al
guardarla se le asigna el número consecutivo y la fecha, y ya puede
descargarse en PDF.

### Emisión del PDF

El sistema genera el PDF de la orden a partir de la plantilla configurable: el
logo y los datos de la empresa, el título "Orden de compra", la fecha y el
número de la orden; el bloque del proveedor con su RFC, dirección, teléfono,
asesor, correo, contrato y ejecutivo; el bloque de "Facturar a" con RFC,
dirección, correo, método y forma de pago y uso de CFDI; el texto estándar de
confirmación; la fecha programada de pago; los datos del cliente final con su
RFC y su número de contrato; la ficha del equipo (marca, unidad, versión, año
modelo, color, número de serie, equipo incluido) con la imagen del producto;
la tabla de importes y los totales; la nota; el nombre de quien solicitó y el
espacio de firma en blanco; y el pie con la fecha y hora de impresión, la
dirección y el correo de la empresa. La imagen del equipo y la imagen del logo
se obtienen de un link web, por lo que el PDF se arma con las imágenes
descargadas de esas direcciones.

### Lista de órdenes por cliente

Cada cliente final (identificado por su RFC) tiene su propio historial: al
consultarlo se ven las órdenes de compra que le corresponden, con su número,
fecha, equipo, total y estado, y desde ahí se puede abrir y volver a
descargar el PDF. El personal autorizado puede consultar el historial de
cualquier cliente, y también existe una vista general de todas las órdenes
por número, fecha o cliente.

## Campos a capturar

Los ejemplos de la columna "PDF de referencia" son los valores del documento
`26009 Orden de compra.pdf`.

### Encabezado

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Logo y datos de la empresa | LEASING / FQ INVEST | Vienen de la plantilla configurable, no se capturan por orden |
| Título | Orden de compra | Fijo |
| Fecha | 11/09/2026 | Fecha de emisión de la orden, formato dd/mm/aaaa |
| Nº de orden | 531 | Consecutivo que asigna el sistema **[POR CONFIRMAR]** si debe continuar la numeración de otro sistema |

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

### Bloque de "Facturar a" (catálogo de empresas que facturan)

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Facturar a | FQ INVEST S.A. de C.V. | Se elige del catálogo de empresas que facturan |
| R.F.C. | FIN210524NV5 | De la empresa seleccionada |
| Dirección | Av. Moctezuma 3515 Planta baja / Hotel Presidente Local 4D / Col. Cd. del Sol 45050 / Zapopan, Jalisco | De la empresa seleccionada |
| Correo | direccion@fqleasing.mx | De la empresa seleccionada |
| Método de pago | PPD | Catálogo: método de pago (PPD, PUE, …) **[POR CONFIRMAR]** lista completa |
| Forma de pago | 99 | Catálogo: forma de pago (99 = otros; 01 efectivo, 02 cheque, 03 transferencia, 04 tarjeta…) **[POR CONFIRMAR]** lista completa |
| Uso de CFDI | I03 Equipo de Transporte | Catálogo: uso de CFDI (I01, I02, I03 Equipo de Transporte, I04, I05…) **[POR CONFIRMAR]** lista completa |

### Texto estándar y fecha de pago

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Texto de confirmación | "En confirmación a nuestras conversaciones telefónicas, agradeceremos suministrar la unidad descrita a continuación de acuerdo a los términos establecidos en la presente Orden de Compra" | Texto fijo de la plantilla; editable si PlanB lo requiere **[POR CONFIRMAR]** |
| Fecha programada de pago | 17/09/2026 | Fecha en que se programó el pago al proveedor, formato dd/mm/aaaa |

### Cliente final (catálogo de clientes)

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Usuario final | (PF) VICTOR MANUEL GUERRERO GONZALEZ | Se elige del catálogo de clientes; el prefijo (PF)/(PM) se imprime antes del nombre |
| RFC | GUGV720701FB8 | **Es el identificador único del cliente**; no puede repetirse |
| Número de contrato | *no existe en el PDF* | **Dato nuevo**: número de contrato del cliente final. Se guarda con el cliente y se imprime en la orden |
| Tipo de persona | PF (persona física) | Catálogo PF / PM; se imprime como prefijo junto al nombre |

### Ficha del equipo (un solo equipo por orden)

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Marca | LAND ROVER | Texto libre |
| Unidad | DEFENDER | Texto libre |
| Versión | 110 L663 4.4 V8 P8S AWD 5DR SWB OCTA | Texto libre |
| Año modelo | 2026 | Número de 4 dígitos **[POR CONFIRMAR]** rango permitido |
| Color | Sargasso Blue | Texto libre |
| No. de serie | SALEA7B92T2636850 | Texto libre |
| Equipo | El propio de la versión | Texto libre: describe el equipo incluido con la unidad |
| Imagen del producto | foto del Defender | **Link web (URL) de una imagen**; el sistema la descarga al generar el PDF |
| Tipo de activo | *no aparece como campo propio* | Catálogo: equipo, maquinaria, vehículo de transporte, auto de lujo; define qué campos son obligatorios **[POR CONFIRMAR]** |

### Importes

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Cantidad | 1 | Número entero mayor que cero |
| Precio/Uni. | $5,300,000.00 | Importe con dos decimales y signo de pesos |
| Total de la partida | $5,300,000.00 | Cantidad × precio unitario, calculado por el sistema |
| Subtotal | $5,300,000.00 | Suma de los totales de las partidas |
| Descuento | $0.00 | Importe capturado; se resta del subtotal |
| Total | $5,300,000.00 | Subtotal − descuento |
| IVA | *no aparece en el PDF* | **[POR CONFIRMAR]** si debe mostrarse una línea de IVA y con qué tasa |

### Cierre y pie de página

| Campo | PDF de referencia | Reglas |
|---|---|---|
| Nota | "Favor de no entregar la unidad y/o Equipo hasta recibir una instrucción por escrito de nuestra parte." | Texto libre; se propone un texto fijo editable **[POR CONFIRMAR]** |
| Solicitado por | Javier Velazquez | Usuario que capturó la orden (se llena solo) |
| Firma | firma manuscrita | **Espacio en blanco** para imprimir y firmar a mano |
| Impreso | 11/09/26, 1:18:37 p.m. | Automático: fecha y hora de generación del PDF |
| Pie | Av. Moctezuma 3515… / javier@fqleasing.mx | De la plantilla configurable |

## Catálogos y sus valores

| Catálogo | Valores de arranque (del PDF de referencia) | Notas |
|---|---|---|
| Proveedores | MABER MOTORS SAPI DE CV · RFC MMO1808067L7 | Se dan de alta los que PlanB use |
| Clientes finales (ID = RFC) | VICTOR MANUEL GUERRERO GONZALEZ · RFC GUGV720701FB8 · PF | Cada cliente guarda su número de contrato |
| Empresas que facturan | FQ INVEST S.A. de C.V. · RFC FIN210524NV5 | Con la plantilla configurable puede haber varias marcas **[POR CONFIRMAR]** |
| Asesores | Jossymar López Cakoulides · J.lopez2@jlr.maberqro.com | Asesor del proveedor |
| Ejecutivos | Alejandra Cerda | Personal de la empresa que participa en la orden |
| Método de pago | PPD | Lista completa **[POR CONFIRMAR]** |
| Forma de pago | 99 | Lista completa **[POR CONFIRMAR]** |
| Uso de CFDI | I03 Equipo de Transporte | Lista completa **[POR CONFIRMAR]** |
| Tipo de activo | equipo · maquinaria · vehículo de transporte · auto de lujo | Define los campos obligatorios de la ficha del equipo **[POR CONFIRMAR]** |

## Requisitos

### Catálogos base

- [ ] El usuario puede consultar, dar de alta y editar proveedores.
- [ ] El usuario puede consultar, dar de alta y editar clientes finales.
- [ ] El sistema impide registrar dos clientes finales con el mismo RFC.
- [ ] El cliente final guarda su número de contrato.
- [ ] El usuario puede consultar, dar de alta y editar empresas que facturan.
- [ ] El usuario puede consultar y elegir asesor, ejecutivo, método de pago,
      forma de pago, uso de CFDI y tipo de activo desde sus catálogos.
- [ ] Los catálogos se consultan con búsqueda por texto.

### Captura de la orden de compra

- [ ] El solicitante elige el cliente final, el proveedor y la empresa a la
      que se factura desde sus catálogos.
- [ ] El sistema completa automáticamente los datos que pertenecen al
      proveedor, al asesor, al cliente final y a la empresa que factura.
- [ ] El solicitante captura la fecha, la fecha programada de pago, la forma
      de pago, el uso de CFDI y el tipo de activo.
- [ ] El solicitante captura la ficha del equipo: marca, unidad, versión, año
      modelo, color, no. de serie y equipo incluido.
- [ ] El solicitante pega el link web de la imagen del equipo.
- [ ] El solicitante captura cantidad, precio unitario y, si aplica, descuento.
- [ ] El sistema calcula el total de la partida, el subtotal y el total.
- [ ] El solicitante puede dejar una nota en la orden.
- [ ] El solicitante puede guardar la orden como borrador y retomarla.
- [ ] Al guardar la orden, el sistema le asigna número y fecha.

### Emisión del PDF

- [ ] El usuario puede descargar el PDF de una orden guardada.
- [ ] El PDF lleva el logo y los datos de la empresa tomados de la plantilla
      configurable.
- [ ] El PDF muestra el título, la fecha y el número de la orden.
- [ ] El PDF muestra el bloque del proveedor con RFC, dirección, teléfono,
      asesor, correo, contrato y ejecutivo.
- [ ] El PDF muestra el bloque de "Facturar a" con RFC, dirección, correo,
      método de pago, forma de pago y uso de CFDI.
- [ ] El PDF muestra el texto estándar de confirmación y la fecha programada
      de pago.
- [ ] El PDF muestra los datos del cliente final con su RFC y su número de
      contrato.
- [ ] El PDF muestra la ficha del equipo con la imagen descargada del link web
      capturado.
- [ ] El PDF muestra la tabla de cantidad, precio unitario y total, y los
      totales de subtotal, descuento y total.
- [ ] El PDF muestra la nota y el nombre de quien solicitó.
- [ ] El PDF deja un espacio en blanco para la firma.
- [ ] El PDF muestra en el pie la fecha y hora de impresión, la dirección y el
      correo de la empresa.
- [ ] El PDF se puede volver a descargar y sale igual que la primera vez.

### Lista de órdenes por cliente

- [ ] El usuario puede ver el historial de órdenes de un cliente final
      seleccionándolo por su RFC.
- [ ] El historial muestra número, fecha, equipo, total y estado de cada orden.
- [ ] Desde el historial se puede abrir y volver a descargar el PDF de una
      orden.
- [ ] El personal autorizado puede consultar el historial de cualquier
      cliente.
- [ ] El usuario puede ver la lista general de todas las órdenes, con filtro
      por número, fecha y cliente.
- [ ] El sistema no muestra a un cliente las órdenes de otro.

## Decisiones por confirmar

1. ¿El número de orden debe continuar la numeración existente (531 y
   siguientes) o empieza de nuevo en la aplicación?
2. ¿El bloque "Facturar a" lleva siempre la misma empresa o cambia según la
   orden?
3. ¿Se muestra una línea de IVA en el PDF y con qué tasa?
4. ¿El texto estándar de confirmación y la nota son fijos o editables por
   orden?
5. ¿Los catálogos de forma de pago, uso de CFDI y tipo de activo se capturan
   con sus listas oficiales completas?
6. ¿Qué campos de la ficha del equipo son obligatorios según el tipo de
   activo (por ejemplo, placa y VIN para un vehículo de transporte)?
7. ¿Quiénes pueden ver la orden completa y quién solo el historial de sus
   clientes?
8. ¿La orden puede tener estados (borrador, enviada, autorizada, cancelada) o
   solo se guarda e imprime?
