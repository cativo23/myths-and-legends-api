# Research: Text search on the entity list

## Decision 1: Share the match rule through one private helper

- **Decision**: `EntityService._matches_term(term)` returns the `or_(name, description, origin ILIKE %term%)` clause. `search` and the list filter both call it.
- **Rationale**: FR-002 requires the same rule in both places; one definition prevents drift. It is a three-line extraction, not an abstraction for future needs.
- **Alternatives**: duplicate the clause (drifts silently); make the list call `search` (not possible, `search` returns an unpaginated list); leave `search` untouched and copy the clause (cheaper to diff, but two sources of truth for a rule the spec says must be identical).

## Decision 2: `q` is validated in the endpoint with `Query(min_length=1, max_length=200)`, default `None`

- **Decision**: Same bounds and 422 behavior as `/entities/search`. No trimming.
- **Rationale**: The brief fixes 1 to 200; parity means whitespace is not stripped.
- **Alternatives**: treat empty `q` as absent (hides client bugs, breaks the "1 to 200" contract); trim (changes matching versus `/search`).

## Decision 3: Wildcards stay unescaped

- **Decision**: `%` and `_` in `q` act as wildcards, as in `/entities/search`.
- **Rationale**: Roadmap risk 10 records it as a known, accepted limit; escaping would make the two endpoints differ or change `/search` behavior (forbidden).
- **Alternatives**: escape only on the list (breaks FR-002); escape in both (changes `/search`, violates FR-006).

## Decision 4: Deprecation is documentation only

- **Decision**: `deprecated=True` and a description pointing to the list's `q`. No `Deprecation` or `Sunset` header.
- **Rationale**: `/entities/search` must stay byte-for-byte identical in responses; a header would change them.
- **Alternatives**: header or sunset date (changes responses, invents a removal policy nobody asked for).

## Decision 5: No duplicate rows by construction

- **Decision**: The match is a `WHERE` on `entity` columns only, with no join that multiplies rows (category and type filters use `has()`, i.e. `EXISTS`; related data loads with `selectinload`). FR-005 is covered by a test where a term hits name and description of one entity.
- **Rationale**: Nothing to deduplicate; the test guards against a future join.

## Decision 6: OpenAPI text must avoid stale words

- **Decision**: New descriptions are written without any word in `STALE_WORDS` of `tests/test_openapi_catalog.py`, and they use catalog terms (name, description, origin).
- **Rationale**: That test scans the whole schema, including the new text.
