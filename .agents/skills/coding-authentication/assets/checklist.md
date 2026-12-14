# Authentication & Authorization Verification Checklist

**Very Important**: This checklist is a guide to verify the implementation is completed is not required to create an output document with this list of items.

## Secure Algorithms

- [ ] Symmetric encryption, if any: AES, ≥128 bits (ideally 256), authenticated mode (GCM/CCM), never ECB.
- [ ] Asymmetric encryption, if any: ECC preferred; RSA only ≥2048 bits with OAEP.
- [ ] No response compresses a secret alongside attacker-reflected input.
- [ ] bcrypt cost factor ≥12 (default), never lowered below the OWASP minimum of 10.
- [ ] No separate `salt` column — bcrypt's salt lives inside the stored hash.

## Authentication

- [ ] Passwords hashed with bcrypt; never logged, stored, or returned in plaintext.
- [ ] Password compare uses the existing verify helper, never `==`.
- [ ] JWT secret/algorithm come from config, never hardcoded.
- [ ] Token claims never include the password hash.
- [ ] Disabled users rejected at login even with correct credentials.
- [ ] Failed login returns the same generic error regardless of cause (no user enumeration).

## Authorization

- [ ] Endpoint uses `authorize(has_permissions=[...])` (or `has_roles=[...]` only for legacy/bootstrap cases), not manual header/JWT parsing.
- [ ] Permission string follows `noun:action` (plural noun + `list`/`find`/`create`/`update`/`delete`).
- [ ] New endpoints prefer permission-based checks over hardcoded role-name checks (e.g. `"admin"`) — wildcard `"*"` permission covers admin through the same check.
- [ ] Self-service vs admin-only rules preserved (own resource only, no self role-elevation).
- [ ] Auth failures raise `AuthenticationError`/`AuthorizationError` subclasses, never a bare `Exception`.
- [ ] 403 doesn't reveal which permission was required.

## Roles & Permissions Data

- [ ] New roles/permissions are DB-inserted directly, no new CRUD API, unless explicitly requested.
- [ ] New permission strings follow the `noun:action` convention.
