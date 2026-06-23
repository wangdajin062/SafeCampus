"""ml/fraud_gbm.py — GBM 分类器 (v6.0)
梯度提升模型训练、加载、推理、概率校准
从 fraud_detector.py 拆分而来"""
import math
import logging
import pickle
from pathlib import Path
import numpy as np

from ml.fraud_rules import PhoneFeatures, SmsFeatures

logger = logging.getLogger(__name__)


class GradientBoostingDetector:
    _BASE_DIR   = Path(__file__).resolve().parent
    MODEL_PATH  = _BASE_DIR / "models" / "fraud_detector.pkl"
    FEATURE_DIM = 12

    def __init__(self):
        self._model = None
        self._load_model()

    def _load_model(self):
        if self.MODEL_PATH.exists():
            try:
                with open(self.MODEL_PATH, "rb") as f:
                    self._model = pickle.load(f)
                logger.info("ML model loaded")
            except Exception as e:
                logger.warning("Model load failed: %s", e)

    def vectorize_sms(self, feat: SmsFeatures) -> np.ndarray:
        return np.array([
            min(feat.keyword_hits/5.0, 1.0),
            min(feat.keyword_weight/100.0, 1.0),
            feat.urgency_score,
            1.0 if feat.has_url else 0.0,
            min(feat.url_count/3.0, 1.0),
            1.0 if feat.money_mentioned else 0.0,
            1.0 if feat.impersonation else 0.0,
            min(feat.char_count/300.0, 1.0),
            feat.digit_ratio,
            1.0 if feat.sender_is_number else 0.0,
            float(feat.keyword_hits > 0 and feat.has_url),
            float(feat.impersonation and feat.money_mentioned),
        ], dtype=np.float32)

    def vectorize_phone(self, feat: PhoneFeatures) -> np.ndarray:
        se = {"user_report":0.3,"system":0.6,"police":1.0,"manual":0.8}
        return np.array([
            min(feat.report_count/50.0, 1.0),
            min(feat.confirmed_count/20.0, 1.0),
            min(feat.query_count/100.0, 1.0),
            min(feat.days_since_first/365.0, 1.0),
            se.get(feat.source, 0.3),
            float(feat.location_code == 1),
            float(feat.carrier_code == 0),
            float(feat.report_count >= 10),
            float(feat.confirmed_count >= 3),
            float(feat.report_count > 0 and feat.confirmed_count == 0),
            math.log1p(feat.report_count)/6.0,
            float(feat.source == "police"),
        ], dtype=np.float32)

    def predict(self, vec: np.ndarray) -> float:
        if self._model is not None:
            try:
                return float(self._model.predict_proba(vec.reshape(1,-1))[0][1])
            except Exception: pass
        if float(np.sum(np.abs(vec))) < 0.001:
            return 0.05
        w = np.array([0.35,0.25,0.20,0.30,0.15,0.20,0.40,0.05,0.10,0.25,0.45,0.55])
        logit = float(np.dot(vec, w) - 0.3)
        return 1.0 / (1.0 + math.exp(-logit * 3.5))
