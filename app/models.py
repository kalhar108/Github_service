# Authored by ChatGPT for user kalhar108
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field

class ErrorModel(BaseModel):
    code: int
    message: str
    details: Dict[str, Any] = Field(default_factory=dict)

class IssueCreate(BaseModel):
    title: str
    body: Optional[str] = None
    labels: Optional[List[str]] = None

class IssueUpdate(BaseModel):
    title: Optional[str] = None
    body: Optional[str] = None
    state: Optional[str] = Field(default=None, pattern="^(open|closed)$")

class IssueOut(BaseModel):
    number: int
    html_url: str
    state: str
    title: str
    body: Optional[str] = None
    labels: Optional[list] = None
    created_at: str
    updated_at: str

class CommentCreate(BaseModel):
    body: str

class CommentOut(BaseModel):
    id: int
    body: str
    user: dict
    created_at: str
    html_url: str
