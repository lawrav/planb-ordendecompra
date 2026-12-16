---
name: "Plan b) Arrendadora — Sistema Editorial Minimalista"
description: "Sistema de diseño minimalista en escala de grises arquitectónicos con acento rojo institucional de tercer nivel para la gestión y emisión oficial de órdenes de compra."
---

## Overview

Sistema de diseño corporativo y minimalista para **Plan b) Arrendadora**, orientado a la captura precisa de órdenes de compra de activos (vehículos) y la emisión de documentos PDF oficiales configurables por marca. La interfaz prioriza la claridad documental, el espaciado generoso, la jerarquía tipográfica nítida y el rigor numérico para datos fiscales mexicanos (RFC, CFDI, VIN).

El estilo visual sigue una línea **Minimalista Corporativa**: superficies claras en tonos hueso y gris neutro, tipografía grotesca de alta legibilidad, bordes sutiles de 1px sin sombras pesadas, y el uso estricto del **rojo institucional** únicamente como tercer nivel de jerarquía (acentos de marca, indicadores de acción crítica o estatus clave).

## Colors

La paleta se construye sobre una base neutra en grises arquitectónicos para el 90% de la interfaz, reservando el rojo institucional (`brand-red` / `tertiary`) exclusivamente como tercer nivel visual para acentos de marca y alertas puntuales.

- **Primary (Gris Grafito):** Botones principales, encabezados de tabla, texto de alto contraste y elementos activos de navegación.
- **Secondary (Gris Pizarra):** Etiquetas de formulario, metadatos, iconos secundarios y controles auxiliares.
- **Tertiary / Brand Red (Rojo Plan b):** Tercer nivel de énfasis: acentos de marca, indicadores obligatorios, totales destacados o estados de cancelación/alerta.
- **Surfaces:** Capas tonales limpias desde blanco puro (`surface-container-lowest`) para tarjetas y hoja de PDF hasta gris muy tenue (`surface`) para el lienzo de trabajo.

```yaml
colors:
  brand-red: "#9E2420"
  brand-gray: "#737577"
  success: "#1F6E43"
  on-success: "#FFFFFF"
  success-container: "#E4F4EB"
  on-success-container: "#13472A"
  warning: "#8F5200"
  on-warning: "#FFFFFF"
  warning-container: "#FFF0D9"
  on-warning-container: "#5C3400"
  light:
    primary: "#333639"
    on-primary: "#FFFFFF"
    primary-container: "#4A4D50"
    on-primary-container: "#F0F1F3"
    secondary: "#5C5F61"
    on-secondary: "#FFFFFF"
    secondary-container: "#DFE0E2"
    on-secondary-container: "#2E3132"
    tertiary: "#A32F2B"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#FFEDEA"
    on-tertiary-container: "#690005"
    error: "#AE302A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#690005"
    background: "#F9F9FB"
    on-background: "#191C1E"
    surface: "#F9F9FB"
    surface-dim: "#D9DADC"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F3F3F6"
    surface-container: "#EDEEF0"
    surface-container-high: "#E7E8EA"
    surface-container-highest: "#E1E2E4"
    on-surface: "#191C1E"
    surface-variant: "#E1E2E6"
    on-surface-variant: "#44474A"
    outline: "#75777A"
    outline-variant: "#C5C6CA"
    inverse-surface: "#2E3132"
    inverse-on-surface: "#F0F1F3"
    inverse-primary: "#C4C7CA"
```

## Typography

Se utiliza una estrategia tipográfica técnica y editorial: **Schibsted Grotesk** aporta estructura firme a títulos y encabezados de sección; **Commissioner** ofrece máxima legibilidad en formularios, catálogos y texto corrido; **Source Code Pro** asegura alineación exacta en RFCs, números de contrato, números de serie (VIN) y montos financieros (`tabular-nums`).

```yaml
typography:
  display-lg:
    fontFamily: "Schibsted Grotesk"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Schibsted Grotesk"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Schibsted Grotesk"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Schibsted Grotesk"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.15px
  title-md:
    fontFamily: "Schibsted Grotesk"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Commissioner"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.25px
  label-sm:
    fontFamily: "Commissioner"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.4px
  mono-md:
    fontFamily: "Source Code Pro"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
```

## Layout & Spacing

El sistema emplea una **retícula fluida con ancho máximo controlado** (`max-w-7xl`, 1280px) en escritorio con 12 columnas y canaletas de 24px (`gutter-lg`), sobre una escala base estricta de **4px / 8px**. Los formularios se organizan en bloques lógicos de dos columnas para captura ágil, dejando espacio respirable entre secciones (`section: 32px`). En pantallas móviles las retículas colapsan a una sola columna.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 32px
  page-margin: 24px
```

## Elevation & Depth

Se adopta una estrategia plana de **capas tonales y contornos de bajo contraste** (`outline-variant` de 1px). Las tarjetas y bloques de formulario descansan en `surface-container-lowest` (`#FFFFFF`) sobre el fondo `surface` (`#F9F9FB`), evitando sombras difusas pesadas. La hoja de vista previa del PDF oficial utiliza un borde sutil y una elevación mínima para simular papel impreso sin distraer del contenido.

## Shapes

Geometría limpia y técnica con radios contenidos: `sm` (4px) para insignias y celdas de tabla, `DEFAULT` (6px) para campos de entrada y botones, y `md` (8px) para tarjetas de sección. Las píldoras de estatus utilizan `full` (9999px).

```yaml
rounded:
  sm: 4px
  DEFAULT: 6px
  md: 8px
  lg: 12px
  xl: 16px
  full: 9999px
```

## Motion & Micro-interaction

Las transiciones son sobrias, rápidas y funcionales: retroalimentación inmediata en estados de foco y hover (`100ms`), y transiciones suaves para apertura de selectores de catálogo o modales de vista previa (`200ms`). Se respeta `prefers-reduced-motion` y no se animan propiedades de geometría.

```yaml
motion:
  state-change:
    duration: 100ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tono de voz:** Directo, técnico y formal-corporativo en español de México. Sin tecnicismos innecesarios ni frases promocionales.
- **Capitalización:** Tipo oración (*Sentence case*) en títulos, etiquetas de campos, botones y encabezados de tabla; mayúsculas únicamente para siglas fiscales oficiales (RFC, CFDI, IVA, VIN).
- **Terminología:** Usar consistentemente *Orden de compra*, *Cliente final*, *Proveedor*, *Facturar a*, *Ficha del equipo*, *Importes*, *Estatus* (Borrador, Enviada, Autorizada, Cancelada).
- **Etiquetas de acción:** Verbos concretos orientados al resultado: *Emitir PDF oficial*, *Guardar orden*, *Descargar PDF*, *Vista previa*.
- **Formatos numéricos y fechas:** Moneda en pesos mexicanos con separador de miles y dos decimales (`$ 485,000.00 MXN`) con `tabular-nums`; fechas en formato `DD/MM/YYYY`.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Select** → `@components/select.html` — `select-native`, `select-custom`

### Bloques de la aplicación

Piezas compuestas que arman las pantallas a partir de los componentes anteriores:

| Bloque | Descripción |
|---|---|
| **Panel lateral** (`Sidebar`) | Columna fija a la izquierda con la marca, las opciones de navegación accesibles y, al pie, la sesión del usuario y «Cerrar sesión». Permanece visible al desplazar; en pantallas estrechas se convierte en una fila de opciones desplazable. |
| **Barra superior** (`AppBar`) | Título del módulo con su subtítulo y las acciones de la pantalla (guardar, emitir PDF). Se mantiene fija al desplazar. |
| **Sección** (`Section`) | Tarjeta con encabezado (título, descripción y acciones a la derecha) y cuerpo. Es el bloque base de los formularios de dos columnas. |
| **Ficha resumen** (`SummaryList`) | Datos que el sistema completa solos al elegir un registro de catálogo: RFC, contrato, régimen fiscal, teléfono. Etiqueta pequeña sobre valor en monoespaciada. |
| **Área de texto** (`TextArea`) | Campo multilínea para descripciones largas, con la misma etiqueta, ayuda y error que el campo de texto. |
| **Vista previa del PDF** | Modal nativo (`<dialog>`) con el documento oficial generado por el servidor y la acción de descarga. |

### Pantalla de captura de orden de compra

Reproduce el formato de referencia: barra superior con las acciones, rejilla de
dos columnas —8/12 para los bloques de captura y 4/12 para los importes, que
permanecen a la vista al desplazar—, fichas resumen bajo cada catálogo, vista
previa de la imagen del equipo y desglose de importes con el total destacado en
rojo institucional. Al guardar, un aviso confirma la fecha de la orden y deja
disponible su PDF.
