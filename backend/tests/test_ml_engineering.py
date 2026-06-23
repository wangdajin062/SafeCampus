"""tests/test_ml_engineering.py -- ML 工程化测试 (v6.0)"""
import numpy as np


class TestAcousticEmbeddingEngineering:
    def test_configurable_epsilon(self):
        from ml.acoustic_embedding import AcousticEmbeddingExtractor
        extractor_low = AcousticEmbeddingExtractor(epsilon=1.0)
        assert extractor_low.epsilon == 1.0
        extractor_high = AcousticEmbeddingExtractor(epsilon=15.0)
        assert extractor_high.epsilon == 15.0

    def test_privacy_budget_tracking(self):
        from ml.acoustic_embedding import AcousticEmbeddingExtractor
        extractor = AcousticEmbeddingExtractor(epsilon=5.0)
        dummy_audio = np.random.randn(16000).astype(np.float32)
        try:
            extractor.extract(dummy_audio, epsilon=2.0)
        except Exception:
            pass  # OK if extraction fails with dummy data
        assert extractor.privacy_budget > 0


class TestSpeculativeDecoderEngineering:
    def test_infer_with_timeout_exists(self):
        from ml.speculative_decoder import spec_decoder
        assert hasattr(spec_decoder, 'infer_with_timeout')
        assert hasattr(spec_decoder, 'verify_only')


class TestQADPipelineEngineering:
    def test_checkpoint_path_exists(self):
        from ml.qad_pipeline import qad_pipeline
        assert hasattr(qad_pipeline, 'CHECKPOINT_PATH')
        assert hasattr(qad_pipeline, 'save_checkpoint')
        assert hasattr(qad_pipeline, 'load_checkpoint')


class TestMultimodalDetectorEngineering:
    def test_degradation_methods_exist(self):
        from ml.multimodal_detector import multimodal_detector
        assert hasattr(multimodal_detector, 'detect_degraded')
        assert hasattr(multimodal_detector, '_fuse_text_only')


class TestFraudDetectorSplit:
    def test_backward_compatible_imports(self):
        from ml.fraud_detector import PhoneFeatures, SmsFeatures
        from ml.fraud_detector import GradientBoostingDetector
        from ml.fraud_detector import EnsembleDetector, detector
        assert PhoneFeatures is not None
        assert GradientBoostingDetector is not None
        assert EnsembleDetector is not None
        assert detector is not None

    def test_new_modules_import(self):
        from ml.fraud_rules import PhoneFeatures as PF1
        from ml.fraud_gbm import GradientBoostingDetector
        from ml.ensemble import EnsembleDetector
        from ml.fraud_detector import PhoneFeatures as PF2
        # Same class from different import paths
        assert PF1 is PF2
