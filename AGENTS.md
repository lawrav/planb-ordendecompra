---
metadata:
    type: instructions
    version: "1.1.0"
    updated-at: "2026-12-14"
    author:
      name: "Miguel Galindo Rodriguez"
      email: "mgldrz@gmail.com"
---

# Project Settings
Code language: English
Comments language: English
Documentation language: Spanish
UI Language: Spanish
Communication Language: Answer to the user using the same language as the user's query. Mandatory follow the previous instruction strictly for file content.

Avoid verbosity in code and comments, code have to be self-explanatory, clear functions and variable names should be used. Keep comments short and concise and only for clarifying complex logic.

# Project Context

PlanB es una empresa arrendadora. Este proyecto genera **órdenes de compra de
activos** en PDF: equipos, maquinaria, vehículos de transporte y autos de
lujo. La app es interna: el personal de PlanB captura la orden y obtiene el
PDF oficial listo para firma.

El formato de referencia es el PDF de ejemplo de FQ Leasing guardado en
`docs/specs/002-orden-compra/reference/26009-orden-de-compra.pdf`; el detalle
funcional está en `docs/specs/002-orden-compra/func-spec.md`.

Reglas específicas del dominio:

- Los textos visibles al usuario (UI, PDF, mensajes de error de negocio) se
  escriben en **español**. El código, los nombres de funciones/variables, los
  endpoints, los nombres de tabla/columna y los comentarios se escriben en
  **inglés**.
- El glosario de dominio (términos en español → identificadores en inglés):
  - orden de compra → `purchase_order`
  - partida / línea de la orden → `purchase_order_item`
  - cliente final / usuario final → `end_user` (su identificador es su RFC,
    campo `tax_id`)
  - proveedor → `supplier`
  - empresa que factura ("Facturar a") → `billing_entity`
  - asesor del proveedor → `advisor`
  - ejecutivo de la empresa → `company_executive`
  - tipo de activo → `asset_type` (equipo, maquinaria, vehículo de
    transporte, auto de lujo)
  - marca → `brand`; unidad → `model`; versión → `version`; año modelo →
    `model_year`; color → `color`; no. de serie → `serial_number`; equipo
    incluido → `equipment`
  - imagen del producto → `image_url` (link web de una imagen)
  - número de contrato → `contract_number`
  - número de orden → `order_number`; fecha de la orden → `issued_on`
  - método de pago → `payment_method`; forma de pago → `payment_term`; uso de
    CFDI → `cfdi_usage`
  - fecha programada de pago → `scheduled_payment_date`
  - subtotal → `subtotal`; descuento → `discount`; total → `total`
  - nota → `notes`
- Cada orden tiene **un solo equipo** y una **imagen** (link web).
- El PDF se arma en el backend a partir de una **plantilla configurable**
  (logo, nombre, dirección y correo de la empresa). El logo y las imágenes se
  descargan de sus links web al generar el documento.
- El PDF deja un **espacio en blanco para la firma** (no se captura imagen de
  firma).
- Los datos que se repiten (proveedores, clientes finales, empresas que
  facturan, asesores, ejecutivos, formas de pago, usos de CFDI, tipos de
  activo) viven en **catálogos** y se eligen al capturar la orden.
- Módulos del backend bajo `apps/backend/src/backend/modules/<module_name>/`,
  con el mismo esquema que `users` (router, schemas, domain, service,
  repository, orm). El módulo nuevo se llama `purchase_orders`.
- Los documentos de spec viven en `docs/specs/{numero}-{nombre-feature}/`
  (`func-spec.md`, `api.md`, `db-schema.md`) y se redactan en español.

# Naming Conventions
- Kebab-case only  Use lowercase and hyphens for all file and folder names e.g., `my-file.md`, `my_file.txt`, folder `project-management`. 
- Use `.md` for all documentation and text content.
- Only when creating new documentation files of the same type in a folder, include a date prefix in `YYYYMMDD` format for versioning and tracking. e.g., `20240601-project-overview.md` when format is not specified by instructions or template. 

# Versioning

- Use semantic versioning for any documents that are expected to evolve over time, especially templates and skills, architecture, database documentation
- Start with version `1.0.0` for new documents and update as needed when changes are made  include in the front matter as `version: 1.0.0` and `updated` date (format: YYYY-MM-DD)

# Working Mode
Working mode is selected in the front matter of the readme


- strict: Require creates specs before proceeding with any implementation. 
- relaxed: For non technical users, require capture specs but user only describe functionality and features without delving into technical details. agents generates technical details based on the captured specs. Every implementation require a feature file. Ask the user the name of the feature if the feature does not exist yet ask the user to describe the feature and capture it.
- yolo: For non technical users, allow proceeding without capturing detailed specs, prioritizing speed and experimentation.
