# Authored by ChatGPT for user kalhar108
import respx, httpx
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from app.github import BASE

client = TestClient(app)

@respx.mock
def test_list_forwards_link_header():
    link_val = '<https://api.github.com/repositories/1/issues?page=2>; rel="next"'
    data = [{"number":1,"html_url":"u","state":"open","title":"t","body":"b","labels":[],"created_at":"x","updated_at":"x"}]
    respx.get(f"{BASE}/repos/{settings.github_owner}/{settings.github_repo}/issues").mock(
        return_value=httpx.Response(200, json=data, headers={"Link": link_val, "ETag": "W/\"etag\""})
    )
    resp = client.get("/issues")
    assert resp.status_code == 200
    assert resp.headers.get("Link") == link_val
    assert resp.headers.get("ETag") is not None
