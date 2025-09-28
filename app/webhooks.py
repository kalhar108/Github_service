# Authored by ChatGPT for user kalhar108
import hmac, hashlib, json, datetime
from fastapi import HTTPException, Request, BackgroundTasks
from .config import settings
from . import storage

def _sign(secret: str, body: bytes) -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()

def verify_signature(body: bytes, signature_header: str | None) -> bool:
    if not signature_header:
        return False
    expected = _sign(settings.webhook_secret, body)
    return hmac.compare_digest(expected, signature_header)

async def handle_webhook(request: Request, background: BackgroundTasks):
    delivery_id = request.headers.get("X-GitHub-Delivery","")
    event = request.headers.get("X-GitHub-Event","")
    signature = request.headers.get("X-Hub-Signature-256")
    body = await request.body()

    if not verify_signature(body, signature):
        raise HTTPException(status_code=401, detail={"code":401, "message":"Invalid signature"})

    if event not in ("issues","issue_comment","ping"):
        raise HTTPException(status_code=400, detail={"code":400, "message":"Unsupported event", "details":{"event": event}})

    payload = json.loads(body.decode() or "{}")
    action = payload.get("action", "ping")
    issue_number = (payload.get("issue") or {}).get("number") if event != "ping" else None
    ts = datetime.datetime.utcnow().isoformat() + "Z"

    def _store():
        storage.init_db()
        storage.save_event(delivery_id, event, action, issue_number, ts)

    background.add_task(_store)
