# Feature Specification: Text search on the entity list (v0.2.1)

**Feature Branch**: `feat/entities-list-search` (spec directory is independent of branch name)

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "API v0.2.1, additive only. Add an optional `q` (1 to 200 chars; searches name, description, origin, as `/entities/search` does) to `GET /entities`, composing with `entity_type`, `category`, `is_active` (default true), `sort`, `order`, `page` and `size`. `GET /entities/search` stays byte-for-byte unchanged in behavior and is marked deprecated in OpenAPI. Do not change any other contract. Then tag `v0.2.1` and update the CHANGELOG. Not in scope: MOTHER_CHILD duplicate rows in the seed (log as roadmap risk 20 only)."

## Investigation (2026-12-10)

- `GET /entities` is paginated (`Page[Entity]`) and filters by `entity_type`, `category` and `is_active` (default `true`), with `sort` and `order`. It has no text search.
- `GET /entities/search?q=` is a separate, unpaginated endpoint that answers a plain list. `q` is required, 1 to 200 characters. It matches a case-insensitive substring of `name`, `description` or `origin`. It ignores `is_active`, so inactive entities appear, and it has no ordering, filters or paging.
- `%` and `_` in the term are not escaped, so they act as wildcards. This is already logged as roadmap risk 10 and is not changed here.
- The web catalog (`myths-and-legends-web`, session 2.3) needs one paginated, filterable, sortable list that also takes a search term. Today it would have to choose between filters and search, or filter and page on the client.
- The web repo takes a snapshot of this API's OpenAPI at a tag. Session 2.3 is paused until `v0.2.1` exists.

## Clarifications

### Session 2026-12-10 (Carlos)

- Q: Risk number for the MOTHER_CHILD seed duplicates? → A: The next free number, 20 (the roadmap list ends at 19).
- Q: How is `v0.2.1` cut? → A: As `v0.2.0` was: an annotated tag on the `develop` merge commit after the PR merges. No `release/*` PR to `main`.
- Q: Does the version string in the OpenAPI document change? → A: Yes, 0.2.0 becomes 0.2.1, so the snapshot taken from the tag reports the right version.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Search inside the paginated catalog list (Priority: P1)

A catalog reader types a term and sees the matching entities in the same paged, sorted list they were already browsing, optionally narrowed by type or category.

**Why this priority**: It is the whole feature, and the web session 2.3 is blocked on it.

**Independent Test**: Create entities with distinct names, descriptions and origins; call the list with `q` and check which come back and how they are paged.

**Acceptance Scenarios**:

1. **Given** entities whose name, description or origin contain a term (any letter case), **When** the list is requested with `q=<term>`, **Then** exactly those entities are returned, paged in the usual page shape.
2. **Given** `q` combined with `entity_type`, `category` or `is_active`, **When** the list is requested, **Then** only entities that match the term and every filter are returned.
3. **Given** `q` with `sort`, `order`, `page` and `size`, **When** the list is requested, **Then** the matches are ordered and paged by those parameters, and the reported total counts only the matches.
4. **Given** the same term and only active entities in the data, **When** it is sent to the list and to `/entities/search`, **Then** both match the same entities (same fields, same matching rule).
5. **Given** no `q`, **When** the list is requested, **Then** the response is identical to v0.2.0.

---

### User Story 2 - Old search endpoint keeps working, flagged as deprecated (Priority: P1)

An existing consumer of `/entities/search` is not broken, and anyone reading the API docs is told to use the list instead.

**Why this priority**: The release is additive; breaking the old endpoint would not be.

**Independent Test**: Run the existing search tests unchanged, and read the OpenAPI document.

**Acceptance Scenarios**:

1. **Given** any request that worked on v0.2.0, **When** it is sent to `/entities/search`, **Then** status, headers and body are exactly the same as before (unpaginated list, inactive entities included, `q` required).
2. **Given** the OpenAPI document, **When** the operation of `/entities/search` is read, **Then** it is marked deprecated and its description points to the list endpoint's `q`.
3. **Given** the OpenAPI document, **When** any other operation or schema is compared with v0.2.0, **Then** it is unchanged, except the new `q` parameter on the list and the version string.

---

### Edge Cases

- `q` empty (`q=`) or longer than 200 characters: rejected with the standard 422 validation error, like `/entities/search`. It is not treated as "no filter".
- `q` of exactly 1 and exactly 200 characters: accepted.
- `q` with surrounding or only whitespace: not trimmed, same as `/entities/search`.
- `%` or `_` in `q`: still act as wildcards, same as `/entities/search` (roadmap risk 10; escaping would change behavior and is out of scope).
- A term that matches nothing: an empty page with a total of 0, status 200.
- A term that matches an inactive entity: not returned with the default `is_active=true`; returned with `is_active=false`. This is the list's existing filter rule, and the one intended difference from `/entities/search`, which returns inactive entities.
- An entity matching in more than one field (for example name and description): returned once.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The entity list MUST accept an optional `q` of 1 to 200 characters. When absent, behavior and response MUST be identical to v0.2.0.
- **FR-002**: When `q` is present, the list MUST return only entities whose name, description or origin contains it, case-insensitively, using the same matching rule as `/entities/search`.
- **FR-003**: `q` MUST compose with `entity_type`, `category` and `is_active` (default `true`) as a logical AND, and with `sort`, `order`, `page` and `size` unchanged. The reported total and page count MUST reflect only the matches.
- **FR-004**: An empty or over-long `q` MUST be rejected with the existing 422 validation response.
- **FR-005**: An entity MUST NOT appear twice in a result because it matches in several fields.
- **FR-006**: `/entities/search` MUST keep its current behavior exactly (parameters, matching, inclusion of inactive entities, response body and status) and MUST be marked deprecated in the OpenAPI document, with a description that points to the list's `q`.
- **FR-007**: No other contract changes: no other route, parameter, schema, status code or error body differs from v0.2.0. The only OpenAPI differences are the new `q` parameter, the deprecated flag and description of `/entities/search`, and the version string.
- **FR-008**: The OpenAPI version string MUST read `0.2.1`.
- **FR-009**: The CHANGELOG MUST gain a `0.2.1` section (Added: `q` on the list; Deprecated: `/entities/search`), and the roadmap MUST record the MOTHER_CHILD seed duplicates as risk 20, without fixing them.
- **FR-010**: Each new behavior MUST be covered by a test written first and seen failing, including a regression test that pins the unchanged behavior of `/entities/search`.

### Key Entities

- **Entity**: the existing catalog item. Only its `name`, `description` and `origin` are searched; no attribute is added or changed.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A reader can filter, sort, page and search in a single request: 100% of the combinations of `q` with each existing list parameter return the correct subset in the correct order.
- **SC-002**: For every term in the test set, the list with `q` returns the same entities as `/entities/search` once the list's default active-only filter is accounted for (0 differences).
- **SC-003**: Every request that passed against `/entities/search` on v0.2.0 gives an identical response on v0.2.1 (0 differences), and the existing suite passes without edits to existing assertions.
- **SC-004**: The OpenAPI diff between v0.2.0 and v0.2.1 contains only the `q` parameter on the list, the deprecation of `/entities/search` and the version string.
- **SC-005**: The web repo can re-snapshot its OpenAPI from the `v0.2.1` tag and resume session 2.3 without further API changes.

## Assumptions

- "Same matching rule" means the existing substring match on name, description and origin; relevance ranking, accent folding and wildcard escaping are not part of this release (roadmap risk 10).
- The list keeps its default sort by name when `q` is used; matches are not ranked by relevance.
- The consumer of the new parameter is the web catalog; no API client other than the web repo is known.
- The deprecation is documentation only: no `Deprecation` or `Sunset` header and no removal date, because the endpoint must stay byte-for-byte the same.
- The seed's duplicated MOTHER_CHILD relation rows are out of scope and only logged.
- Out of scope: pagination, filters or `is_active` on `/entities/search`; trigram or full-text ranking; any other contract change.
