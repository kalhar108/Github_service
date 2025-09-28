# Authored by ChatGPT for user kalhar108
from typing import Dict, Any, Optional, Tuple
import time
import httpx
from fastapi import HTTPException
from .config import settings

BASE = "https://api.github.com"

def _headers(etag: Optional[str] = None) -> Dict[str,str]:
    h = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {settings.github_token}",
        "User-Agent": "issues-gateway/1.0 (fastapi)",
    }
    if etag and settings.etag_enabled:
        h["If-None-Match"] = etag
    return h

def _rate_limit_to_retry_after(headers: httpx.Headers) -> Optional[int]:
    remaining = headers.get("X-RateLimit-Remaining")
    reset = headers.get("X-RateLimit-Reset")
    try:
        if remaining == "0" and reset:
            now = int(time.time())
            return max(int(reset) - now, 1)
    except Exception:
        return None
    return None

async def _handle_errors(resp: httpx.Response):
    if resp.status_code == 403:
        ra = _rate_limit_to_retry_after(resp.headers)
        if ra is not None:
            raise HTTPException(status_code=503, detail={"code":503,"message":"GitHub rate limit exceeded"}, headers={"Retry-After": str(ra)})
    if resp.is_success:
        return
    try:
        data = resp.json()
    except Exception:
        data = {"message": resp.text}
    raise HTTPException(status_code=resp.status_code if resp.status_code < 500 else 502,
                        detail={"code": resp.status_code, "message": data.get("message","GitHub error"), "details": data})

class GitHubClient:
    def __init__(self):
        self.owner = settings.github_owner
        self.repo = settings.github_repo

    async def create_issue(self, title: str, body: Optional[str], labels: Optional[list]):
        async with httpx.AsyncClient(base_url=BASE, timeout=30) as client:
            payload = {"title": title}
            if body is not None:
                payload["body"] = body
            if labels is not None:
                payload["labels"] = labels
            resp = await client.post(f"/repos/{self.owner}/{self.repo}/issues", headers=_headers(), json=payload)
            await _handle_errors(resp)
            return resp.json()

    async def list_issues(self, state: str, labels: Optional[str], page: int, per_page: int, etag: Optional[str] = None):
        params = {"state": state, "page": page, "per_page": per_page}
        if labels:
            params["labels"] = labels
        async with httpx.AsyncClient(base_url=BASE, timeout=30) as client:
            resp = await client.get(f"/repos/{self.owner}/{self.repo}/issues", headers=_headers(etag), params=params)
            if resp.status_code == 304:
                return {"not_modified": True}, "", resp.headers
            await _handle_errors(resp)
            return resp.json(), resp.headers.get("ETag",""), resp.headers

    async def get_issue(self, number: int):
        async with httpx.AsyncClient(base_url=BASE, timeout=30) as client:
            resp = await client.get(f"/repos/{self.owner}/{self.repo}/issues/{number}", headers=_headers())
            await _handle_errors(resp)
            return resp.json()

    async def update_issue(self, number: int, payload):
        async with httpx.AsyncClient(base_url=BASE, timeout=30) as client:
            resp = await client.patch(f"/repos/{self.owner}/{self.repo}/issues/{number}", headers=_headers(), json=payload)
            await _handle_errors(resp)
            return resp.json()

    async def create_comment(self, number: int, body: str):
        async with httpx.AsyncClient(base_url=BASE, timeout=30) as client:
            resp = await client.post(f"/repos/{self.owner}/{self.repo}/issues/{number}/comments", headers=_headers(), json={"body": body})
            await _handle_errors(resp)
            return resp.json()
