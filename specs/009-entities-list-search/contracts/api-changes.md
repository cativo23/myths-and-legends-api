# Contract changes (v0.2.0 to v0.2.1)

Visible in the OpenAPI document that the web repo snapshots from the `v0.2.1` tag. Everything not listed here is identical to v0.2.0.

## GET /api/v1/entities/ : new optional query parameter `q`

- `q`: string, 1 to 200 characters, optional. Case-insensitive substring match on `name`, `description` or `origin` (the rule of `/entities/search`).
- Composes with `entity_type`, `category`, `is_active` (default `true`), `sort`, `order`, `page`, `size` as a logical AND. The paginated response (`items`, `total`, `page`, `size`, `pages`) counts only the matches.
- Without `q`: identical to v0.2.0.
- `q` empty or longer than 200 characters: `422` with the standard validation body.
- Difference from `/entities/search`: inactive entities are excluded unless `is_active=false`.

## GET /api/v1/entities/search : deprecated

- OpenAPI operation gains `"deprecated": true`; the description points to `q` on the list.
- Parameters, matching, status codes, headers and response body are unchanged.

## OpenAPI `info.version`

- `0.2.0` becomes `0.2.1`.
