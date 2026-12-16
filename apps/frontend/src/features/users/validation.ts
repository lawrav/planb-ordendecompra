// Keep in sync with the backend rules (modules/users/schemas.py).
export const USERNAME_MIN_LENGTH = 3
export const USERNAME_MAX_LENGTH = 30
export const USERNAME_PATTERN = '[A-Za-z0-9][A-Za-z0-9._\\-]{2,29}'
export const USERNAME_HINT = 'De 3 a 30 caracteres: letras, números, . _ - (empieza con letra o número).'

export const PASSWORD_MIN_LENGTH = 8
export const PASSWORD_MAX_LENGTH = 72
export const PASSWORD_PATTERN = '(?=.*[A-Za-z])(?=.*\\d)\\S{8,72}'
export const PASSWORD_HINT = 'De 8 a 72 caracteres, al menos una letra y un número, sin espacios.'

export const EMAIL_MAX_LENGTH = 254

export const FULL_NAME_MAX_LENGTH = 150
export const FULL_NAME_HINT = 'Nombre y apellidos de la persona.'
