"""ml/fraud_rules.py — 规则引擎 (v6.0)
确定性规则：号码库匹配、关键词检测、行为模式
从 fraud_detector.py 拆分而来"""
import math
import logging
from typing import Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

@dataclass
class PhoneFeatures:
    report_count:     int   = 0
    query_count:      int   = 0
    confirmed_count:  int   = 0
    days_since_first: float = 0.0
    source:           str   = "user_report"
    location_code:    int   = 0
    carrier_code:     int   = 0

@dataclass
class SmsFeatures:
    keyword_hits:    int   = 0
    keyword_weight:  float = 0.0
    urgency_score:   float = 0.0
    has_url:         bool  = False
    url_count:       int   = 0
    money_mentioned: bool  = False
    impersonation:   bool  = False
    char_count:      int   = 0
    digit_ratio:     float = 0.0
    sender_is_number:bool  = False

@dataclass
class DetectionResult:
    risk_level:     str   = "safe"
    risk_score:     int   = 0
    ml_probability: float = 0.0
    ml_risk_level:  str   = "safe"
    features_used:  list  = field(default_factory=list)
    rule_triggered: Optional[str] = None


class RuleEngine:
    HARD_HIGH_RULES = [
        ("安全账户",     "转账至安全账户"),
        ("公安冻结",     "公安冻结资产"),
        ("配合调查转账", "配合调查要求转账"),
        ("涉案资金",     "涉及刑事案件资金"),
    ]
    KEYWORD_WEIGHT_MAP = {
        "安全账户":100,"立即转账":90,"公安局":90,
        "涉案资金":92, "资产冻结":88,"配合调查":85,
        "刷单":85,     "刷好评":80,  "解冻":80,
        "验证码":70,   "贷款":60,    "兼职":45,
        "助学贷款":70, "内部名额":65,"恭喜中奖":80,
        "账户异常":75, "点击链接":70,
    }

    def check_sms(self, keywords, has_url, urgency_score, money_mentioned, impersonation):
        for kw, reason in self.HARD_HIGH_RULES:
            if kw in keywords:
                return "high", 100, reason
        score = sum(self.KEYWORD_WEIGHT_MAP.get(kw, 10) for kw in keywords)
        if has_url:        score += 40
        if money_mentioned: score += 20
        if impersonation:   score += 25
        score += int(urgency_score * 30)
        score = min(100, score)
        level = "high" if score >= 70 else "medium" if score >= 35 else "safe"
        return level, score, None

    def check_phone(self, features: PhoneFeatures):
        if features.report_count == 0 and features.confirmed_count == 0:
            return "safe", 0
        score = min(60, int(20 * math.log1p(features.report_count)))
        score += min(30, features.confirmed_count * 10)
        if features.source == "police":   score += 20
        elif features.source == "system": score += 10
        score = min(100, score)
        return ("high" if score >= 70 else "medium" if score >= 35 else "safe"), score
