# Design Notes

- Error mapping: GitHub 401/403/404 → structured Error; rate limit (403 + remaining=0) → 503 + Retry-After.
- Pagination: pass through GitHub query + forward `Link` & rate headers.
- Webhooks: HMAC SHA-256 (constant-time compare). Dedupe by (delivery_id, action). Store minimal fields in SQLite.
- Observability: JSON logs with `request_id` and optional `github_delivery_id`; `/healthz` endpoint.
