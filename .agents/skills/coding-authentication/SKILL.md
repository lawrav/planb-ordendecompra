---
name: coding-authentication
description: "Trigger: when the user asks to implement, review, extend, or document authentication, login, JWT tokens, password hashing, roles, or permission checks in the backend — or asks how to protect an endpoint, add a new role/permission, or verify auth/authorization code follows project conventions."
metadata:
    type: skill
    version: "1.3.0"
    updated-at: "2026-12-14"
    author:
      name: "Miguel Galindo Rodriguez"
      email: "mgldrz@gmail.com"
---

# Critical Patterns

- Stateless JWT over OAuth2 password grant. No sessions, no refresh token.
- Authorization is permission-based (`noun:action`), not role-name checks. Roles just group permissions.
- Roles/permissions: DB-managed only, no CRUD API — do not add one unless asked.
- Disabling a user blocks new logins but does not revoke already-issued tokens (no revocation list).

## Secure Algorithms

- JWT signing: `HS256` (`settings.jwt.algorithm` default) — symmetric, single shared secret signs and verifies.
- Symmetric encryption: AES-256-GCM (authenticated mode; never ECB).
- Asymmetric preferred: ECC / Curve25519.
- Asymmetric optional: RSA ≥2048 bits, OAEP padding only (never PKCS#1 v1.5).
- Compression (gzip/Brotli/zstd — any of them): never compress a secret alongside attacker-reflected input in the same response (BREACH/CRIME). Project already runs `GZipMiddleware` globally.
- Secrets (JWT key, admin password hash) come from env config, never hardcoded; `"change-me"` default must be overridden in prod.
- Passwords: bcrypt only, cost ≥12 (library default; OWASP min is 10, do not lower), salt embedded in the hash itself (no separate `salt` column), constant-time compare (`bcrypt.checkpw`).

## Authentication

1. Verify bcrypt hash; reject missing user, wrong password, or `is_active = false` with one generic error (no user enumeration).
2. Issue JWT: `sub`, `username`, `roles`, `permissions`, `iat`, `exp`.
3. Respond with standard OAuth2 bearer shape (`access_token`, `token_type`).

- Password min length enforced at the request schema, not ad hoc in a service.
- Token lifetime is short (30 min default) because there's no revocation — don't extend casually.

## Authorization

Permission format: `<noun>:<action>`, noun = plural resource name.

| Action | Verb / use case | Example |
|---|---|---|
| `list` | GET collection w/ filters | `users:list` |
| `find` | GET by id | `users:find` |
| `create` | POST | `users:create` |
| `update` | PUT/PATCH | `users:update` |
| `delete` | DELETE | `users:delete` |

Use `authorize()` (core.security) as a FastAPI dependency; takes `has_roles` and/or `has_permissions` lists, OR semantics across both:

```python
RequireUsersList = Annotated[TokenPayload, Depends(authorize(has_permissions=["users:list"]))]
```

- `admin` role has wildcard `"*"` permission — `authorize` matches it against any requested permission, no hardcoded role-name branches needed for new code.
- Role-based checks (`has_roles=[...]`) still exist for legacy/bootstrap cases (e.g. admin-only endpoints) but prefer permission-based for new endpoints.
- Self-service (user acting on own resource) is a separate check: compare `token.user_id` to the target id.
- 403 never states which permission was missing.
