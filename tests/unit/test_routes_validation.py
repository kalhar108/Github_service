# Authored by ChatGPT for user kalhar108
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_issue_requires_title():
    resp = client.post("/issues", json={"body":"x"})
    assert resp.status_code == 400
    assert resp.json()["detail"]["message"] == "title is required"

def test_update_issue_invalid_state():
    resp = client.patch("/issues/1", json={"state":"invalid"})
    assert resp.status_code == 400
    assert resp.json()["detail"]["message"] == "invalid state"
