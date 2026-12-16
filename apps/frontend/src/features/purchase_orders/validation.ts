// Keep in sync with the backend rules (modules/purchase_orders/schemas.py).
export const CONTRACT_NUMBER_MAX_LENGTH = 50
export const BRAND_MAX_LENGTH = 120
export const MODEL_MAX_LENGTH = 120
export const VERSION_MAX_LENGTH = 255
export const COLOR_MAX_LENGTH = 120
export const SERIAL_NUMBER_MAX_LENGTH = 120
export const EQUIPMENT_MAX_LENGTH = 500
export const IMAGE_URL_MAX_LENGTH = 1000
export const END_USER_NAME_MAX_LENGTH = 255
export const END_USER_TAX_ID_MAX_LENGTH = 13

// The model year accepts at most ten years back.
export const MAX_MODEL_YEAR_AGE = 10

export const MODEL_YEAR_HINT =
  'Cuatro dígitos. No puede ser anterior a diez años hacia atrás.'
export const IMAGE_URL_HINT = 'Link web (http o https) de una imagen del equipo.'
export const UNIT_PRICE_HINT = 'Importe con dos decimales, por ejemplo 5300000.00.'
export const DISCOUNT_HINT = 'Importe capturado. Se resta del subtotal para obtener el total.'
export const ORDER_NUMBER_HINT = 'La aplicación asigna el número al guardar la orden.'
export const CONTRACT_HINT = 'El número de contrato lo asigna el administrador.'
export const END_USER_NAME_HINT = 'Nombre o razón social de quien usa el activo.'
export const END_USER_TAX_ID_HINT = 'RFC de la persona moral o de la persona física.'

export function minimumModelYear(): number {
  return new Date().getFullYear() - MAX_MODEL_YEAR_AGE
}

export function maximumModelYear(): number {
  return new Date().getFullYear() + 1
}
