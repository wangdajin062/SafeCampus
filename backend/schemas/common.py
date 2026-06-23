"""schemas/common.py — 通用 Schema"""
from typing import Any
from pydantic import BaseModel, Field
from enum import Enum


class RiskLevelEnum(str, Enum):
    safe   = "safe"
    medium = "medium"
    high   = "high"


class Resp(BaseModel):
    code: int = 200
    data: Any = None
    message: str = "ok"


class PageMeta(BaseModel):
    total: int
    page: int = Field(..., ge=1)
    limit: int = Field(..., ge=1, le=50)
