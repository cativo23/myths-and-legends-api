# Tasks: Text search on the entity list (v0.2.1)

**Input**: `specs/009-entities-list-search/` (plan.md, spec.md, research.md, data-model.md, contracts/api-changes.md, quickstart.md)

**Tests**: Required (constitution I, Test-First). Each behavior starts with a test that is run and seen failing for the right reason (Red) before any code.

**Rules for all tasks**: sync `def`, `HTTPException` envelope, do not run `black` on `tests/`, conventional commits, one concern per commit. Run tests with `./myths test <path> --no-cov`; the stack must be up (`./myths up -d`). `docs/superpowers/plans/` is untracked and not part of this work: never `git add .` at the repo root.

## Format: `- [ ] [ID] [P?] [Story] Description with file path`

## Phase 1: Setup

- [ ] T001 Confirm a clean baseline: `./myths up -d`, then `./myths test` is green; note the passed count and coverage for the PR description
- [ ] T002 Commit `specs/009-entities-list-search/tasks.md` as `docs(specs): task the entity list search (009)`

## Phase 2: Foundational (pin the old endpoint before touching it)

- [ ] T003 Add `TestSearchEndpointContract` to `tests/domains/test_entities.py` pinning `GET /api/v1/entities/search` as it is today (spec FR-006): returns a plain JSON list (not a page); includes an inactive entity; `q` missing or empty gives 422; a term matching name, description or origin returns that entity once; response has no `Deprecation` or `Sunset` header. Run: all pass on arrival (this is a pin, not Red)
- [ ] T004 Commit `test(entities): pin /entities/search behavior before touching it`

## Phase 3: User Story 1 - Search inside the paginated catalog list (P1)

**Goal**: `GET /entities/?q=` filters by the `/search` rule and composes with every list parameter (spec FR-001 to FR-005; research decisions 1, 2, 3, 5).
**Independent test**: `./myths test tests/domains/test_entities.py --no-cov`

- [ ] T005 [US1] Red: add `TestEntitiesListSearch` to `tests/domains/test_entities.py` with a fixture of entities that differ in name, description, origin, type, category and `is_active`. Tests, one behavior each: matches in name, in description and in origin; case-insensitive; AND with `entity_type`; AND with `category`; inactive excluded by default and included with `is_active=false`; `sort`/`order`/`page`/`size` apply to matches and `total`/`pages` count only matches; no match gives an empty page with total 0; an entity matching name and description appears once; without `q` the response equals the unfiltered list; `q` of 1 and of 200 characters accepted; `q=" "` (whitespace) is accepted, not trimmed, and matches an entity containing a space; `q=` and a 201-character `q` give 422; same entities as `/entities/search` for a term when all fixture entities are active. Run and confirm they fail because `q` is ignored (results unfiltered), not because of fixture errors
- [ ] T006 [US1] Green: in `app/api/v1/domains/entities/services/entity.py` extract `_matches_term(term)` (the `or_` of the three `ilike`) and use it in `search` (behavior identical); add `q: str | None = None` to `_apply_filters` and `get_paginated`, appending `_matches_term(q)` to the AND filters when `q` is not `None` (compare with `is not None`, never truthiness: an empty `q` never reaches the service). In `app/api/v1/domains/entities/endpoints/entities.py` add `q: Annotated[str | None, Query(min_length=1, max_length=200, description=..., examples=[...])] = None` to `list_entities` and pass it through. The description states the matched fields, case-insensitivity and that, unlike `/entities/search`, inactive entities are excluded unless `is_active=false`; avoid every word in `STALE_WORDS` of `tests/test_openapi_catalog.py`
- [ ] T007 [US1] Run `./myths test tests/domains/test_entities.py tests/test_openapi_catalog.py --no-cov`: all green, including T003
- [ ] T008 [US1] Commit `feat(entities): add optional q to the entity list`

## Phase 4: User Story 2 - /entities/search deprecated, nothing else changed (P1)

**Goal**: OpenAPI marks `/entities/search` deprecated and points to `q`; version reads 0.2.1 (spec FR-006 to FR-008).
**Independent test**: `./myths test tests/test_openapi_entity_search.py tests/domains/test_entities.py --no-cov`

- [ ] T009 [US2] Red: create `tests/test_openapi_entity_search.py` asserting from `app.openapi()`: the `/api/v1/entities/search` GET operation has `deprecated` true and its description mentions the list and `q`; the `/api/v1/entities/` GET operation has a `q` query parameter, not required, with `minLength` 1 and `maxLength` 200; `info.version` is `0.2.1`. Confirm the three fail (not deprecated, no `q`, version 0.2.0)
- [ ] T010 [US2] Green: in `entities.py` set `deprecated=True` and a new `description` on the `/search` route (no behavior change; no stale words); in `app/main.py` set `version="0.2.1"`. Run T009 and T003: green
- [ ] T011 [US2] Commit `docs(api): mark /entities/search deprecated`, then `chore(release): bump the API version to 0.2.1` (two commits, one concern each; the version bump includes its assertion from T009)

## Phase 5: Polish and release

- [ ] T012 Update `CHANGELOG.md`: `## [0.2.1] - <date>` with `### Added` (optional `q` on `GET /entities`, composes with filters, sorting and paging, excludes inactive by default) and `### Deprecated` (`GET /entities/search`, behavior unchanged, to be removed in a future version). Add `docs/ROADMAP.md` risk 20: MOTHER_CHILD duplicate rows in the seed, found by the web session, not fixed here. Commit `docs: record 0.2.1 in the changelog and the seed duplicates as risk 20`
- [ ] T013 Run the full suite `./myths test` (coverage gate holds, passed count is the baseline plus the new tests); run `black --check` on `app/` only
- [ ] T014 Run the OpenAPI diff of `quickstart.md` against `v0.2.0` using a `git worktree` (not a stash) and the scratchpad directory; confirm it shows only the `q` parameter, the deprecation of `/entities/search` and `info.version`. Paste the diff in the PR description
- [ ] T015 Self-review `git diff develop...HEAD` as if written by someone else (error handling, naming, comments explain why); run `/speckit-converge` here
- [ ] T016 Push `feat/entities-list-search` and open a PR to `develop` titled `feat(entities): add q to the entity list` with the baseline numbers, the OpenAPI diff and the wildcard/inactive notes. Wait for green CI and 1 review; admin-merge only with green CI
- [ ] T017 After merge and with Carlos's confirmation: fetch `develop`, create the annotated tag `v0.2.1` on the merge commit as `v0.2.0` was, push it, verify with `git ls-remote --tags origin`
- [ ] T018 Hand off: give Carlos the prompt to resume web session 2.3 at `/speckit-plan` (re-snapshot `openapi/` from `v0.2.1` per its `openapi/SOURCE.md`)

## Dependencies

- T003 before T006 and T010 (the pin must exist before `search` is touched).
- T005 before T006; T009 before T010. US2 depends on US1 only for the shared `entities.py` file, so run them in order.
- T012 to T018 are strictly sequential and follow T011.

## Implementation strategy

MVP is US1 (T001 to T008): the list works with `q`. US2 is documentation and version metadata and ships in the same PR so the tag carries both.
