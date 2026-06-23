"""
ml/model_registry.py — 模型版本生命周期管理 (v6.0)
支持: 注册、激活、A/B路由、回滚、快照
"""
import logging
import hashlib
from pathlib import Path
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from models.fraud import ModelVersion, ModelSnapshot

logger = logging.getLogger(__name__)

MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "models"


class ModelRegistry:
    """管理模型版本: register, get_active, promote_to_active, rollback, create_snapshot, list_versions"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(
        self, model_name: str, version: str, file_path: str,
        metrics: dict = None, status: str = "staging",
    ) -> ModelVersion:
        content = Path(file_path).read_bytes()
        sha = hashlib.sha256(content).hexdigest()
        mv = ModelVersion(
            model_name=model_name,
            version=version,
            file_path=file_path,
            sha256=sha,
            metrics_json=metrics or {},
            status=status,
        )
        self.db.add(mv)
        await self.db.commit()
        await self.db.refresh(mv)
        logger.info("Registered %s v%s (sha=%s)", model_name, version, sha[:12])
        return mv

    async def get_active(self, model_name: str) -> Optional[ModelVersion]:
        result = await self.db.execute(
            select(ModelVersion)
            .where(ModelVersion.model_name == model_name, ModelVersion.status == "active")
            .order_by(ModelVersion.created_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def promote_to_active(self, version_id: int) -> ModelVersion:
        mv = await self.db.get(ModelVersion, version_id)
        if not mv:
            raise ValueError(f"ModelVersion id={version_id} not found")
        await self.db.execute(
            update(ModelVersion)
            .where(ModelVersion.model_name == mv.model_name, ModelVersion.status == "active")
            .values(status="archived")
        )
        mv.status = "active"
        await self.db.commit()
        await self.db.refresh(mv)
        logger.info("Promoted %s v%s to active", mv.model_name, mv.version)
        return mv

    async def rollback(self, model_name: str) -> Optional[ModelVersion]:
        result = await self.db.execute(
            select(ModelVersion)
            .where(ModelVersion.model_name == model_name, ModelVersion.status == "archived")
            .order_by(ModelVersion.created_at.desc())
            .limit(1)
        )
        prev = result.scalar_one_or_none()
        if prev:
            return await self.promote_to_active(prev.id)
        return None

    async def create_snapshot(
        self, model_version_id: int, file_path: str,
        aggregated_from: int, device_count: int,
    ) -> ModelSnapshot:
        snap = ModelSnapshot(
            model_version_id=model_version_id,
            file_path=file_path,
            aggregated_from=aggregated_from,
            device_count=device_count,
        )
        self.db.add(snap)
        await self.db.commit()
        await self.db.refresh(snap)
        return snap

    async def list_versions(self, model_name: str) -> list[ModelVersion]:
        result = await self.db.execute(
            select(ModelVersion)
            .where(ModelVersion.model_name == model_name)
            .order_by(ModelVersion.created_at.desc())
        )
        return list(result.scalars().all())
