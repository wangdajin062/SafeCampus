"""tests/test_model_sync.py -- 模型同步测试 (v6.0)"""
import pytest


class TestSyncSchemas:
    def test_sync_delta_request_validation(self):
        from schemas.model_sync import SyncDeltaRequest
        from pydantic import ValidationError

        # Valid request
        req = SyncDeltaRequest(
            device_id="test_device_001",
            base_version="1.0.0",
            delta_data=b"test_delta_data",
            delta_size=15,
            sample_count=10,
            sha256="0" * 64,
        )
        assert req.device_id == "test_device_001"

        # Invalid: short sha256
        with pytest.raises(ValidationError):
            SyncDeltaRequest(
                device_id="test",
                base_version="1.0.0",
                delta_data=b"data",
                delta_size=4,
                sample_count=10,
                sha256="too_short",
            )

    def test_model_rollback_request_validation(self):
        from schemas.model_sync import ModelRollbackRequest
        from pydantic import ValidationError

        req = ModelRollbackRequest(version_id=1)
        assert req.version_id == 1

        with pytest.raises(ValidationError):
            ModelRollbackRequest(version_id=0)


class TestModelRegistryCreation:
    def test_registry_requires_db(self):
        from ml.model_registry import ModelRegistry
        # ModelRegistry needs a db session -- verify class exists
        assert ModelRegistry is not None


class TestModelSyncRouter:
    def test_router_exists(self):
        from api.v1.model_sync import router
        assert router is not None
        # Verify routes are registered
        route_paths = [r.path for r in router.routes]
        assert "/sync" in route_paths
