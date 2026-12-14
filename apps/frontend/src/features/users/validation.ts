// Keep in sync with the backend rules (modules/users/schemas.py).
export const USERNAME_MIN_LENGTH = 3
export const USERNAME_MAX_LENGTH = 30
export const USERNAME_PATTERN = '[A-Za-z0-9][A-Za-z0-9._\\-]{2,29}'
export const USERNAME_HINT = '3–30 characters: letters, numbers, . _ - (start with a letter or number).'

export const PASSWORD_MIN_LENGTH = 8
export const PASSWORD_MAX_LENGTH = 72
export const PASSWORD_PATTERN = '(?=.*[A-Za-z])(?=.*\\d)\\S{8,72}'
export const PASSWORD_HINT = '8–72 characters, at least one letter and one number, no spaces.'

export const EMAIL_MAX_LENGTH = 254
