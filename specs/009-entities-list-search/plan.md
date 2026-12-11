# Implementation Plan: Text search on the entity list (v0.2.1)

**Branch**: `feat/entities-list-search` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

Add an optional `q` to `GET /entities`. The match rule moves into one private helper in `EntityService`, used by both the list filter and the existing `search`, so the two cannot drift (FR-002). `/entities/search` keeps its code path and gets only `deprecated=True` and a new description. The `app/main.py` version becomes `0.2.1`. Then CHANGELOG, ROADMAP (risk 20), a PR to `develop`, and, after merge and confirmation, the `v0.2.1` tag.

## Technical Context

**Language/Version**: Python 3.10 (lock target), FastAPI 0.135, Pydantic 2
**Primary Dependencies**: SQLAlchemy 2.0, fastapi-pagination (no new dependencies)
**Storage**: PostgreSQL 15; no schema change, no migration. Existing trigram indexes on `entity.name`, `description` and `origin` (spec 003) serve the same `ILIKE` predicate
**Testing**: `./myths test` (full, 68% gate), `./myths test <file> --no-cov`
**Target Platform**: Linux container / GitHub Actions
**Project Type**: web-service
**Performance Goals**: none new; same predicate and indexes as `/entities/search`
**Constraints**: sync `def`; `HTTPException` envelope; do not run `black` on `tests/`; OpenAPI text must pass `tests/test_openapi_catalog.py` (no stale words such as "deity" or "creature")
**Scale/Scope**: 3 source files (`entities.py` endpoint, `entity.py` service, `main.py`), ~10 tests, 3 docs files

## Constitution Check (v1.0.0)

| Principle | Status | Note |
|---|---|---|
| I Test-First | Pass | Failing tests first for each behavior: `q` filtering, composition, paging total, 422 bounds, OpenAPI `q` and deprecated flag, version string. A regression test for `/entities/search` is written first and must already pass (it pins behavior, it is not Red) |
| II Security-First | Pass | `q` is validated at the boundary (1 to 200); the term is bound as a query parameter by SQLAlchemy, never concatenated into SQL; reads stay public and rate limited; 422 carries no internals |
| III Minimalism | Pass | One helper shared by two callers, no new module, flag or config. Wildcard escaping, relevance ranking and accent folding are not added (risk 10) |
| IV Layered | Pass | Endpoint stays thin and passes `q` to the service; sync `def`; `get_db` injection; errors stay `HTTPException` |
| V Migrations | N/A | No schema change |

No violations; Complexity Tracking not needed. Re-check after design: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/009-entities-list-search/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/api-changes.md
├── checklists/requirements.md
└── tasks.md            # created by /speckit-tasks
```

### Source Code (touched)

```text
app/api/v1/domains/entities/endpoints/entities.py  # q on list_entities; deprecated + description on /search
app/api/v1/domains/entities/services/entity.py     # _matches_term helper; q in _apply_filters/get_paginated; search reuses helper
app/main.py                                        # version 0.2.1
tests/domains/test_entities.py                     # list q tests, /search regression, deprecation
tests/test_openapi_catalog.py                      # (read only: new text must pass)
CHANGELOG.md, docs/ROADMAP.md
```

**Structure Decision**: existing layout; no new modules.

## Commit sequence (one concern each)

1. `docs(specs): specify text search on the entity list (009)` (done)
2. `docs(specs): plan the entity list search (009)` and `docs(specs): task the entity list search (009)`
3. `test(entities): pin /entities/search behavior before touching it` (passes on arrival)
4. `feat(entities): add optional q to the entity list` (tests first inside the commit history: Red seen, then Green)
5. `docs(api): mark /entities/search deprecated`
6. `chore(release): bump the API version to 0.2.1`
7. `docs: record 0.2.1 in the changelog and the seed duplicates as risk 20`

## Risks and notes

- `app/main.py` version and `/entities/search` description feed the web snapshot; the OpenAPI diff against `v0.2.0` is checked in the quickstart.
- The list's default `is_active=true` is the only intended difference from `/entities/search`; it is documented in the `q` description so the web client does not assume parity.
- The tag is created only after the PR merges and CI is green, with Carlos's confirmation.
