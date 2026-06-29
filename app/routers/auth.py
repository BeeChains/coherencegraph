"""
CoherenceGraph — Auth Router (API Key management)
POST /v1/api-keys — Create an API key
GET /v1/usage/:key_id — Check usage stats
"""
import hashlib
import secrets
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from app.database import get_db, APIKey

router = APIRouter()


class CreateKeyRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, description="Name for this API key")
    email: str = Field(..., description="Your email for receipts")
    plan: str = Field(default="free", description="free, single, pro, api")


PLAN_CONFIGS = {
    "free": {"credits": 3, "rate_limit": 1, "price": 0},
    "single": {"credits": 1, "rate_limit": 10, "price": 29},
    "pro": {"credits": 50, "rate_limit": 100, "price": 55},
    "api": {"credits": 500, "rate_limit": 1000, "price": 333},
}


@router.post("/api-keys", summary="Create a new API key")
async def create_api_key(body: CreateKeyRequest):
    """
    Create a new API key for programmatic access.
    
    Plans:
    - **free**: 3 credits/month, 1 request/hour
    - **single**: 10 credits, 10 requests/hour ($29)
    - **pro**: 50 credits/month, 100 requests/hour ($55/mo)
    - **api**: 500 credits/month, 1000 requests/hour ($333/mo)
    """
    if body.plan not in PLAN_CONFIGS:
        raise HTTPException(400, f"Invalid plan. Choose from: {list(PLAN_CONFIGS.keys())}")
    
    config = PLAN_CONFIGS[body.plan]
    
    # Generate key
    raw_key = f"cg_{body.plan}_{secrets.token_hex(16)}"
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    key_prefix = raw_key[:12] + "..."
    
    db = next(get_db())
    api_key = APIKey(
        key_hash=key_hash,
        key_prefix=key_prefix,
        name=body.name,
        email=body.email,
        plan=body.plan,
        credits_remaining=config["credits"],
        credits_monthly=config["credits"],
        rate_limit=config["rate_limit"],
    )
    db.add(api_key)
    db.commit()
    
    return {
        "api_key": raw_key,  # ONLY shown once
        "prefix": key_prefix,
        "plan": body.plan,
        "credits": config["credits"],
        "rate_limit": config["rate_limit"],
        "created_at": api_key.created_at.isoformat(),
        "warning": "Store this key securely. It cannot be retrieved again.",
    }


@router.get("/usage", summary="Check API key usage")
async def check_usage(api_key: str = Query(..., description="Your API key")):
    """Check your remaining credits and usage stats"""
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()
    db = next(get_db())
    key = db.query(APIKey).filter(APIKey.key_hash == key_hash).first()
    
    if not key:
        raise HTTPException(404, "API key not found")
    
    return {
        "name": key.name,
        "plan": key.plan,
        "credits_remaining": key.credits_remaining,
        "credits_monthly": key.credits_monthly,
        "rate_limit_per_hour": key.rate_limit,
        "last_used": key.last_used_at.isoformat() if key.last_used_at else None,
        "active": key.is_active,
    }
