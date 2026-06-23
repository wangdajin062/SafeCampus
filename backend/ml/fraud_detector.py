"""ml/fraud_detector.py — Backward-compatible re-exports (v6.0)
v6.0: 拆分为 fraud_rules / fraud_gbm / ensemble，本文件保留向后兼容"""
from ml.fraud_rules import PhoneFeatures, SmsFeatures, DetectionResult, RuleEngine
from ml.fraud_gbm import GradientBoostingDetector
from ml.ensemble import EnsembleDetector, detector

__all__ = [
    "PhoneFeatures", "SmsFeatures", "DetectionResult",
    "RuleEngine", "GradientBoostingDetector",
    "EnsembleDetector", "detector",
]
