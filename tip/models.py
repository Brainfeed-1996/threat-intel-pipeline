from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

IocType = Literal["ip", "domain", "url", "sha256"]


class Ioc(BaseModel):
    value: str
    type: IocType
    source: str
    first_seen: datetime = Field(default_factory=datetime.utcnow)
    last_seen: datetime = Field(default_factory=datetime.utcnow)
    confidence: float = Field(ge=0.0, le=1.0, default=0.5)


class IngestStats(BaseModel):
    inserted: int
    updated: int
    skipped: int
