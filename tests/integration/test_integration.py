# Authored by ChatGPT for user kalhar108
import os, time, pytest
from fastapi.testclient import TestClient
from app.main import app

integration = pytest.mark.integration
client = TestClient(app)

@integration
@pytest.mark.skipif(not os.getenv("GITHUB_TOKEN"), reason="Requires real GitHub env vars")
def test_create_and_get_issue_integration():
    title = f"Gateway test {int(time.time())}"
    r = client.post("/issues", json={"title": title, "body":"hello from test"})
    assert r.status_code == 201, r.text
    num = r.json()["number"]
    g = client.get(f"/issues/{num}")
    assert g.status_code == 200
    assert g.json()["title"] == title

@integration
@pytest.mark.skipif(not os.getenv("GITHUB_TOKEN"), reason="Requires real GitHub env vars")
def test_update_and_comment_integration():
    r = client.post("/issues", json={"title": "Update me"})
    assert r.status_code == 201
    num = r.json()["number"]
    u = client.patch(f"/issues/{num}", json={"state":"closed","title":"Updated"})
    assert u.status_code == 200
    c = client.post(f"/issues/{num}/comments", json={"body":"Integration comment"})
    assert c.status_code == 201
