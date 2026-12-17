# user-management — API

## Authentication
- [x] POST /api/token — exchange username/password for a JWT access token (OAuth2 password grant)
```yaml
# POST /api/token
security:
  type: public
  role: public
request:                   # application/x-www-form-urlencoded (OAuth2PasswordRequestForm)
  grant_type: password     # str, optional, must equal "password" when present
  username: jdoe           # str, required, max: 30
  password: s3cr3t         # str, required
response:
  access_token: eyJhbGciOi...  # str, required, signed JWT
  token_type: bearer           # str, required, constant "bearer"
```

El JWT lleva los claims `sub` (id de la cuenta), `username`, `full_name`
(nombre completo; vacío si la cuenta no lo tiene), `roles`, `permissions`,
`iat` y `exp`. La orden de compra usa el `full_name` para imprimir el nombre de
quien la capturó; si viene vacío, se usa el `username`.

## User listing
- [x] GET /api/users — list user accounts, optionally filtered by username
```yaml
# GET /api/users
security:
  type: jwt
  role: admin (or users:list permission)
request:
  name: doe        # str, optional, filters usernames containing this value (case-insensitive)
  page: 1          # int, optional, default: 1
  size: 20         # int, optional, default: 20, max: 100
response:
  items:
    - id: 1                      # int, required
      username: jdoe             # str, required
      email: jdoe@example.com    # str, optional
      roles: [viewer]            # list[str], required
      is_active: true             # bool, required
      created_at: "2026-10-12T00:00:00Z"  # str, required, ISO 8601
  total_items: 1   # int, required
  page: 1          # int, required
  size: 20         # int, required
```

## Role listing
- [x] GET /api/roles — list the roles available for assignment (read-only)
```yaml
# GET /api/roles
security:
  type: jwt
  role: admin (or roles:list permission)
request: {}
response:
  items:
    - name: viewer             # str, required
      permissions: [users:list]  # list[str], required
```

## User creation
- [x] POST /api/users — create a new user account
```yaml
# POST /api/users
security:
  type: jwt
  role: admin
request:
  username: jdoe            # str, required, 3-30 chars, letters/digits/. _ - only, starts with letter or digit, unique
  full_name: Juan Doe      # str, optional, max: 150, full name of the person
  email: jdoe@example.com   # str, optional, email format
  password: s3cr3tpass      # str, required, 8-72 chars, at least one letter and one digit, no spaces
  roles: [viewer]           # list[str], optional, default: [], must reference existing role names
response:
  id: 1                      # int, required
  username: jdoe             # str, required
  full_name: Juan Doe        # str, optional
  email: jdoe@example.com    # str, optional
  roles: [viewer]            # list[str], required
  is_active: true             # bool, required
  created_at: "2026-10-12T00:00:00Z"  # str, required, ISO 8601
```

## User data update
- [x] PUT /api/users/{user_id} — update a user's full name, email, password, or roles
```yaml
# PUT /api/users/{user_id}
security:
  type: jwt
  role: user, admin   # a user may only target their own user_id; admin may target any user_id
request:
  full_name: Juan Doe        # str, optional, max: 150; an empty value clears it
  email: jdoe@example.com      # str, optional, email format
  password: n3wpa55word        # str, optional, 8-72 chars, at least one letter and one digit, no spaces
  current_password: s3cr3t     # str, required when password is present and caller is not admin
  roles: [viewer, editor]      # list[str], optional, admin only, must reference existing role names
response:
  id: 1                      # int, required
  username: jdoe             # str, required
  full_name: Juan Doe        # str, optional
  email: jdoe@example.com    # str, optional
  roles: [viewer, editor]    # list[str], required
  is_active: true             # bool, required
  created_at: "2026-10-12T00:00:00Z"  # str, required, ISO 8601
```

## User deletion
- [x] DELETE /api/users/{user_id} — delete a user account (no body returned)
```yaml
# DELETE /api/users/{user_id}
security:
  type: jwt
  role: admin
request: {}
response: {}   # 204 No Content
```
