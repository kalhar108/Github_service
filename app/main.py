# Authored by ChatGPT for user kalhar108
from typing import Optional
from fastapi import FastAPI, HTTPException, Request, Response, BackgroundTasks, Header, Query
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
import logging, datetime

from .config import settings
from .models import IssueCreate, IssueUpdate, CommentCreate
from .github import GitHubClient
from .webhooks import handle_webhook
from . import storage

app = FastAPI(title="Issues Gateway API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO), format="%(message)s")

@app.middleware("http")
async def add_request_id_and_log(request: Request, call_next):
    import uuid, time, json, logging, datetime as _dt
    rid = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    start = time.time()
    response = await call_next(request)
    response.headers["X-Request-ID"] = rid
    gh_delivery = request.headers.get("X-GitHub-Delivery")
    log = {
        "ts": _dt.datetime.utcnow().isoformat() + "Z",
        "request_id": rid,
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "duration_ms": int((time.time()-start)*1000),
    }
    if gh_delivery:
        log["github_delivery_id"] = gh_delivery
    logging.getLogger("uvicorn.access").info(json.dumps(log))
    return response

@app.on_event("startup")
async def _startup():
    storage.init_db()

@app.get("/healthz")
async def healthz():
    return {"ok": True, "time": datetime.datetime.utcnow().isoformat() + "Z"}

@app.post("/issues", status_code=201)
async def create_issue(payload: IssueCreate, response: Response):
    if not payload.title or not payload.title.strip():
        raise HTTPException(status_code=400, detail={"code":400,"message":"title is required"})
    gh = GitHubClient()
    data = await gh.create_issue(payload.title.strip(), payload.body, payload.labels)
    response.headers["Location"] = f"/issues/{data.get('number')}"
    return {
        "number": data.get("number"),
        "html_url": data.get("html_url"),
        "state": data.get("state"),
        "title": data.get("title"),
        "body": data.get("body"),
        "labels": data.get("labels"),
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
    }

@app.get("/issues")
async def list_issues(
    state: str = Query(default="open", pattern="^(open|closed|all)$"),
    labels: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=30, ge=1, le=100),
    if_none_match: Optional[str] = Header(None, alias="If-None-Match"),
    response: Response = None
):
    gh = GitHubClient()
    items, etag, headers = await gh.list_issues(state, labels, page, per_page, if_none_match)
    for h in ["Link", "X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset"]:
        if headers.get(h):
            response.headers[h] = headers.get(h)
    if etag:
        response.headers["ETag"] = etag
    if items.get("not_modified"):
        return JSONResponse(status_code=304, content={"message":"Not Modified"})
    return items

@app.get("/issues/{number}")
async def get_issue(number: int):
    gh = GitHubClient()
    data = await gh.get_issue(number)
    return {
        "number": data.get("number"),
        "html_url": data.get("html_url"),
        "state": data.get("state"),
        "title": data.get("title"),
        "body": data.get("body"),
        "labels": data.get("labels"),
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
    }

@app.patch("/issues/{number}")
async def update_issue(number: int, payload: IssueUpdate):
    body = payload.model_dump(exclude_none=True)
    if "state" in body and body["state"] not in ("open","closed"):
        raise HTTPException(status_code=400, detail={"code":400,"message":"invalid state"})
    gh = GitHubClient()
    data = await gh.update_issue(number, body)
    return {
        "number": data.get("number"),
        "html_url": data.get("html_url"),
        "state": data.get("state"),
        "title": data.get("title"),
        "body": data.get("body"),
        "labels": data.get("labels"),
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
    }

@app.post("/issues/{number}/comments", status_code=201)
async def create_comment(number: int, payload: CommentCreate):
    if not payload.body or not payload.body.strip():
        raise HTTPException(status_code=400, detail={"code":400,"message":"body is required"})
    gh = GitHubClient()
    data = await gh.create_comment(number, payload.body.strip())
    return {
        "id": data.get("id"),
        "body": data.get("body"),
        "user": data.get("user"),
        "created_at": data.get("created_at"),
        "html_url": data.get("html_url"),
    }

@app.post("/webhook", status_code=204)
async def webhook(request: Request, background: BackgroundTasks):
    await handle_webhook(request, background)
    return Response(status_code=204)

@app.get("/events")
async def get_events(limit: int = 20):
    return storage.list_events(limit)
