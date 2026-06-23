"""schemas/model_sync.py — 模型同步 Schema"""
from typing import Optional, List
from pydantic import BaseModel, Field


class SyncDeltaRequest(BaseModel):
    device_id: str = Field(..., min_length=8, max_length=64)
    base_version: str = Field(..., min_length=3, max_length=32)
    delta_data: bytes = Field(..., description="差分权重数据")
    delta_size: int = Field(..., ge=0)
    sample_count: int = Field(..., ge=0)
    metrics_json: dict = Field(default={})
    sha256: str = Field(..., min_length=64, max_length=64)


class SyncDeltaResponse(BaseModel):
    success: bool
    message: str
    new_version: Optional[str] = None


class ModelVersionItem(BaseModel):
    id: int
    model_name: str
    version: str
    status: str
    metrics_json: dict
    created_at: str


class ModelVersionListResponse(BaseModel):
    versions: List[ModelVersionItem]
    total: int


class ModelRollbackRequest(BaseModel):
    version_id: int = Field(..., ge=1)
