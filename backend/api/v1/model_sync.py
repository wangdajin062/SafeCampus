"""
api/v1/model_sync.py — 模型同步 API (v6.0)
POST /v1/models/sync     — 端侧上传差分权重
GET  /v1/models/versions — 查询模型版本列表
POST /v1/models/rollback — 管理员回滚
"""
import logging
import hashlib
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.security import get_current_user
from core.rate_limit import rate_limit
from models.user import User
from models.fraud import DeviceSyncLog
from ml.model_registry import ModelRegistry
from schemas.model_sync import (
    SyncDeltaRequest, SyncDeltaResponse,
    ModelVersionListResponse, ModelVersionItem,
    ModelRollbackRequest,
)

logger = logging.getLogger(__name__)
router = APIRouter()

DELTA_STAGING = Path(__file__).resolve().parent.parent.parent.parent / "data" / "models" / "staging"
DELTA_STAGING.mkdir(parents=True, exist_ok=True)


@router.post("/sync", response_model=SyncDeltaResponse)
async def upload_delta(
    body: SyncDeltaRequest,
    _=Depends(rate_limit),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """接收端侧差分权重并记录"""
    computed = hashlib.sha256(body.delta_data).hexdigest()
    if computed != body.sha256:
        raise HTTPException(status_code=400, detail="SHA256 校验失败，数据可能已损坏")

    staging_path = DELTA_STAGING / f"{body.device_id}_{body.base_version}_{body.sha256[:12]}.delta"
    staging_path.write_bytes(body.delta_data)

    log_entry = DeviceSyncLog(
        device_id=body.device_id,
        base_version=body.base_version,
        delta_size=body.delta_size,
        sample_count=body.sample_count,
        metrics_json=body.metrics_json,
    )
    db.add(log_entry)
    await db.commit()

    logger.info(
        "Delta received: device=%s base=%s size=%d samples=%d",
        body.device_id[:12], body.base_version, body.delta_size, body.sample_count,
    )
    return SyncDeltaResponse(success=True, message="差分数据已接收，将在后台合并处理后生效")


@router.get("/versions", response_model=ModelVersionListResponse)
async def list_model_versions(
    model_name: str = "fraud_detector",
    db: AsyncSession = Depends(get_db),
):
    """查询模型版本列表"""
    registry = ModelRegistry(db)
    versions = await registry.list_versions(model_name)
    return ModelVersionListResponse(
        versions=[
            ModelVersionItem(
                id=v.id,
                model_name=v.model_name,
                version=v.version,
                status=v.status,
                metrics_json=v.metrics_json,
                created_at=v.created_at.isoformat() if v.created_at else "",
            )
            for v in versions
        ],
        total=len(versions),
    )


@router.post("/rollback")
async def rollback_model(
    body: ModelRollbackRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """回滚到指定版本（管理员）"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="仅管理员可执行回滚")
    registry = ModelRegistry(db)
    mv = await registry.promote_to_active(body.version_id)
    return {"success": True, "message": f"已切换到 {mv.model_name} v{mv.version}"}
