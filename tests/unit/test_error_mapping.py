# Authored by ChatGPT for user kalhar108
import respx, httpx
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from app.github import BASE

client = TestClient(app)

@respx.mock
def test_rate_limit_maps_to_503():
    respx.post(f"{BASE}/repos/{settings.github_owner}/{settings.github_repo}/issues").mock(
        return_value=httpx.Response(403, headers={"X-RateLimit-Remaining":"0","X-RateLimit-Reset":"9999999999"}, json={"message":"API rate limit exceeded"})
    )
    resp = client.post("/issues", json={"title":"x"})
    assert resp.status_code == 503
    assert resp.headers.get("Retry-After") is not None

@respx.mock
def test_gh_404_maps():
    respx.get(f"{BASE}/repos/{settings.github_owner}/{settings.github_repo}/issues/999999").mock(
        return_value=httpx.Response(404, json={"message":"Not Found"})
    )
    resp = client.get("/issues/999999")
    assert resp.status_code == 404
    assert resp.json()["detail"]["message"] == "Not Found"
