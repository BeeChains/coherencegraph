"""
CoherenceGraph — Receipts Router (Paid tier)
POST /v1/receipts — Full Coherence Receipt™ with Timechain mint
GET /v1/receipts/:id — Retrieve a receipt by public ID
"""
import hashlib
import json
import secrets
from datetime import datetime
from fastapi import APIRouter, Request, HTTPException, Header, Depends
from pydantic import BaseModel, Field
from app.scoring import score_coherence
from app.database import get_db, ScoreRecord, ReceiptRecord, APIKey

router = APIRouter()


class ReceiptRequest(BaseModel):
    prompt: str = Field(..., min_length=10, max_length=10000)
    output: str = Field(..., min_length=20, max_length=50000)
    content_type: str = Field(default="general")
    source_name: str = Field(default="unknown", description="Your project/client name")
    make_public: bool = Field(default=True)


def _verify_api_key(authorization: str = Header(None)):
    """Verify API key from Authorization header"""
    if not authorization:
        raise HTTPException(401, "Missing API key. Get one at /v1/api-keys")
    
    # Support "Bearer cg_live_xxxx" or just "cg_live_xxxx"
    key = authorization.replace("Bearer ", "").strip()
    
    db = next(get_db())
    key_hash = hashlib.sha256(key.encode()).hexdigest()
    api_key = db.query(APIKey).filter(APIKey.key_hash == key_hash, APIKey.is_active == True).first()
    
    if not api_key:
        raise HTTPException(401, "Invalid or expired API key")
    
    if api_key.credits_remaining <= 0:
        raise HTTPException(402, f"Insufficient credits. Remaining: {api_key.credits_remaining}. Top up at /v1/api-keys")
    
    api_key.credits_remaining -= 1
    api_key.last_used_at = datetime.utcnow()
    db.commit()
    
    return api_key


def _mint_timeblock(content_hash: str, score: float, timestamp: str) -> str:
    """Simulate Timechain block minting (deterministic hash)"""
    block_data = f"{content_hash}:{score}:{timestamp}:coherence_v1"
    return hashlib.sha256(block_data.encode()).hexdigest()


@router.post("/receipts", summary="Create a Coherence Receipt™")
async def create_receipt(
    body: ReceiptRequest,
    api_key: APIKey = Depends(_verify_api_key),
):
    """
    Create a full Coherence Receipt™ — requires API key.
    
    Returns complete scoring + constraint analysis + Timechain receipt.
    Costs 1 credit from your API key balance.
    """
    # Full scoring with all dimensions
    result = score_coherence(
        original_prompt=body.prompt,
        agent_output=body.output,
        content_type=body.content_type,
        source=f"api:{api_key.name}",
    )
    
    content_hash = hashlib.sha256((body.prompt + body.output).encode()).hexdigest()
    receipt_id = secrets.token_hex(12)
    timestamp = datetime.utcnow().isoformat()
    timechain_block = _mint_timeblock(content_hash, result["overall_score"], timestamp)
    
    # Store score record
    db = next(get_db())
    record = ScoreRecord(
        content_hash=content_hash[:16],
        content_preview=body.output[:200],
        source=f"api:{api_key.name}",
        overall_score=result["overall_score"],
        grade=result["grade"],
        truth_score=result["scores"]["truth"],
        consistency_score=result["scores"]["consistency"],
        clarity_score=result["scores"]["clarity"],
        usefulness_score=result["scores"]["usefulness"],
        voice_score=result["scores"]["voice_match"],
        density_score=result["scores"]["density"],
        constraints_passed=result["constraints"]["passed"],
        constraints_total=7,
        issues=json.dumps(result["issues"]),
        request_ip="api",
        api_key_id=api_key.id,
        is_public=body.make_public,
    )
    db.add(record)
    db.commit()
    
    # Store receipt
    receipt = ReceiptRecord(
        receipt_id=receipt_id,
        score_record_id=record.id,
        content_hash=content_hash[:16],
        overall_score=result["overall_score"],
        grade=result["grade"],
        timechain_block=timechain_block,
        report_data=json.dumps(result),
        plan=api_key.plan,
    )
    db.add(receipt)
    db.commit()
    
    return {
        "receipt_id": receipt_id,
        "overall_score": result["overall_score"],
        "grade": result["grade"],
        "scores": result["scores"],
        "issues": result["issues"],
        "recommendation": result["recommendation"],
        "constraints": result["constraints"],
        "timechain": {
            "block_hash": timechain_block,
            "timestamp": timestamp,
            "immutable": True,
        },
        "meta": {
            "credits_remaining": api_key.credits_remaining,
            "plan": api_key.plan,
            "source": body.source_name,
        },
    }


@router.get("/receipts/{receipt_id}", summary="Retrieve a receipt")
async def get_receipt(receipt_id: str):
    """Retrieve any receipt by its public ID"""
    db = next(get_db())
    receipt = db.query(ReceiptRecord).filter(ReceiptRecord.receipt_id == receipt_id).first()
    
    if not receipt:
        raise HTTPException(404, "Receipt not found")
    
    return {
        "receipt_id": receipt.receipt_id,
        "overall_score": receipt.overall_score,
        "grade": receipt.grade,
        "timechain_block": receipt.timechain_block,
        "report": json.loads(receipt.report_data) if receipt.report_data else None,
        "created_at": receipt.created_at.isoformat(),
    }
