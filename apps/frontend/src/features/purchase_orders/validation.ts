// Keep in sync with the backend rules (modules/purchase_orders/schemas.py).
export const ORDER_NUMBER_MAX_LENGTH = 50
export const BRAND_MAX_LENGTH = 120
export const MODEL_MAX_LENGTH = 120
export const VERSION_MAX_LENGTH = 255
export const COLOR_MAX_LENGTH = 120
export const SERIAL_NUMBER_MAX_LENGTH = 120
export const EQUIPMENT_MAX_LENGTH = 500
export const IMAGE_URL_MAX_LENGTH = 1000

// The model year accepts at most ten years back.
export const MAX_MODEL_YEAR_AGE = 10

export const IVA_RATE = 0.16

export const MODEL_YEAR_HINT =
  'Cuatro dígitos. No puede ser anterior a diez años hacia atrás.'
export const IMAGE_URL_HINT = 'Link web (http o https) de una imagen del equipo.'
export const UNIT_PRICE_HINT = 'Importe con dos decimales, por ejemplo 5300000.00.'
export const DISCOUNT_HINT = 'Importe capturado. El IVA se aplica después del descuento.'
export const ORDER_NUMBER_HINT = 'Se captura a mano y puede repetirse.'

export function minimumModelYear(): number {
  return new Date().getFullYear() - MAX_MODEL_YEAR_AGE
}

export function maximumModelYear(): number {
  return new Date().getFullYear() + 1
}
