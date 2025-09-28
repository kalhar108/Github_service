# Authored by ChatGPT for user kalhar108
import hmac, hashlib, json
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings

client = TestClient(app)

def sign(body: bytes):
    return "sha256=" + hmac.new(settings.webhook_secret.encode(), body, hashlib.sha256).hexdigest()

def test_webhook_invalid_signature():
    resp = client.post("/webhook", data=b"{}", headers={"X-Hub-Signature-256":"sha256=deadbeef"})
    assert resp.status_code == 401

def test_webhook_valid_signature_ping():
    body = json.dumps({"zen":"Keep it logically awesome."}).encode()
    resp = client.post("/webhook", data=body, headers={
        "X-Hub-Signature-256": sign(body),
        "X-GitHub-Event": "ping",
        "X-GitHub-Delivery": "unit-test-1",
    })
    assert resp.status_code == 204
