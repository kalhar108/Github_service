# Authored by ChatGPT for user kalhar108
import os
from pydantic import BaseModel, Field

class Settings(BaseModel):
    github_token: str = Field(default_factory=lambda: os.getenv("GITHUB_TOKEN",""))
    github_owner: str = Field(default_factory=lambda: os.getenv("GITHUB_OWNER",""))
    github_repo: str = Field(default_factory=lambda: os.getenv("GITHUB_REPO",""))
    webhook_secret: str = Field(default_factory=lambda: os.getenv("WEBHOOK_SECRET",""))
    port: int = Field(default_factory=lambda: int(os.getenv("PORT","8080")))
    log_level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL","INFO"))
    etag_enabled: bool = Field(default_factory=lambda: os.getenv("ETAG_ENABLED","false").lower()=="true")

settings = Settings()
