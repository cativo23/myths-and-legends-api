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

```bash
git stash -u -q; git checkout -q v0.2.0
./myths python -c "import json; from app.main import app; print(json.dumps(app.openapi(), indent=1, sort_keys=True))" > /tmp/openapi-0.2.0.json
git checkout -q -; git stash pop -q
./myths python -c "import json; from app.main import app; print(json.dumps(app.openapi(), indent=1, sort_keys=True))" > /tmp/openapi-0.2.1.json
diff /tmp/openapi-0.2.0.json /tmp/openapi-0.2.1.json
```

Expected: only the `q` parameter on the list, `deprecated` and the description on `/entities/search`, and `info.version`. (The agent runs this with the scratchpad directory instead of `/tmp` and without stashing user changes.)
