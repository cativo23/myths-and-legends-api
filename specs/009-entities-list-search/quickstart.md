# Quickstart: validating the entity list search

Prerequisites: stack running (`./myths up -d`), database migrated and seeded.

## Automated

```bash
./myths test tests/domains/test_entities.py --no-cov   # list q, composition, /search regression
./myths test tests/test_openapi_catalog.py --no-cov    # new OpenAPI text has no stale words
./myths test                                           # full suite with the 68% gate
```

## Manual (see [contracts](contracts/api-changes.md))

```bash
curl -s 'http://localhost:8000/api/v1/entities/?q=<term>&category=LEGEND&sort=name&order=asc&page=1&size=5'
curl -s -o /dev/null -w '%{http_code}\n' 'http://localhost:8000/api/v1/entities/?q='        # 422
curl -s 'http://localhost:8000/api/v1/entities/search?q=<term>'                              # unchanged list
```

## OpenAPI diff against v0.2.0

Use a worktree so local changes (including untracked files) are never touched, and a scratch directory instead of `/tmp`.

```bash
SCRATCH=<scratch directory>
git worktree add "$SCRATCH/v020" v0.2.0
(cd "$SCRATCH/v020" && python -c "import json; from app.main import app; print(json.dumps(app.openapi(), indent=1, sort_keys=True))") > "$SCRATCH/openapi-0.2.0.json"
python -c "import json; from app.main import app; print(json.dumps(app.openapi(), indent=1, sort_keys=True))" > "$SCRATCH/openapi-0.2.1.json"
git worktree remove "$SCRATCH/v020"
diff "$SCRATCH/openapi-0.2.0.json" "$SCRATCH/openapi-0.2.1.json"
```

Run the Python lines with the project's environment (`./myths python` runs in the container; export from the mounted tree and the worktree with the same interpreter). Expected: only the `q` parameter on the list, `deprecated` and the description on `/entities/search`, and `info.version`.
