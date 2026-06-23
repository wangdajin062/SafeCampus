"""schemas/auth.py — 认证 Schema"""
from pydantic import BaseModel, Field


class SendCodeRequest(BaseModel):
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$", description="11位手机号")


class LoginRequest(BaseModel):
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$")
    code:  str = Field(..., min_length=6, max_length=6)


class TokenResponse(BaseModel):
    model_config = {"from_attributes": True}
    token: str
    user:  dict
