# GitHub Issues Gateway (FastAPI)

Wraps the GitHub Issues API for a single repo: CRUD endpoints, comments, webhook receiver (HMAC), OpenAPI 3.1, tests, Docker/devcontainer.

> Authored for **kalhar108**.

## Run (local)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # fill values
make run
# http://localhost:8080/docs
# http://localhost:8080/healthz
```

## Docker

```bash
make docker-build
PORT=8080 make docker-run
```

## API

- POST /issues
- GET /issues
- GET /issues/{number}
- PATCH /issues/{number}
- POST /issues/{number}/comments
- POST /webhook
- GET /events
- GET /healthz

See `openapi.yaml` for schemas and examples.

## Webhooks

Set on GitHub repo:
- Payload URL: `https://<your-tunnel>/webhook`
- Content type: `application/json`
- Secret: `WEBHOOK_SECRET`
- Events: Issues + Issue comments (ping accepted)

## Tests

```bash
pytest -q                # unit + mocked
pytest -q -m integration # needs real env
```

### Postman
Import `postman/issues-gateway.postman_collection.json` and set `{{baseUrl}}`.

