"""
CoherenceGraph — Scoring Router (Free tier)
POST /v1/score — Free coherence scoring (no auth, rate-limited by IP)
"""
import hashlib
import json
from datetime import datetime
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel, Field
from app.scoring import score_coherence
from app.database import get_db, ScoreRecord, GraphNode

router = APIRouter()


class ScoreRequest(BaseModel):
    prompt: str = Field(..., min_length=10, max_length=10000, description="The original prompt given to the AI")
    output: str = Field(..., min_length=20, max_length=50000, description="The AI-generated output to score")
    content_type: str = Field(default="general", description="general, technical, creative, marketing")
    source: str = Field(default="free", description="Source of the request")
    make_public: bool = Field(default=True, description="Show on public graph?")


class ScoreResponse(BaseModel):
    overall_score: float
    grade: str
    scores: dict
    issues: list
    recommendation: str
    content_hash: str


# Simple in-memory rate limiting
_rate_limits = {}


def _check_rate_limit(ip: str, max_requests: int = 3, window_seconds: int = 3600):
    """Simple sliding window rate limit"""
    now = datetime.utcnow().timestamp()
    if ip not in _rate_limits:
        _rate_limits[ip] = []
    # Clean old entries
    _rate_limits[ip] = [t for t in _rate_limits[ip] if now - t < window_seconds]
    if len(_rate_limits[ip]) >= max_requests:
        return False
    _rate_limits[ip].append(now)
    return True


@router.post("/score", response_model=ScoreResponse, summary="Free coherence score")
async def score_endpoint(request: Request, body: ScoreRequest):
    """
    Score any AI-generated content for coherence.
    
    - **Free tier**: 3 requests/hour/IP
    - Returns 6-dimension scores + issues + recommendation
    - No authentication required
    - Results may appear on the public graph (set make_public=false to opt out)
    """
    client_ip = request.client.host
    
    if not _check_rate_limit(client_ip, max_requests=3, window_seconds=3600):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Free tier: 3 requests/hour. Get an API key at /v1/api-keys for higher limits."
        )
    
    result = score_coherence(
        original_prompt=body.prompt,
        agent_output=body.output,
        content_type=body.content_type,
        source=body.source,
    )
    
    content_hash = hashlib.sha256((body.prompt + body.output).encode()).hexdigest()[:16]
    
    # Store in database
    db = next(get_db())
    record = ScoreRecord(
        content_hash=content_hash,
        content_preview=body.output[:200],
        source=body.source,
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
        request_ip=client_ip,
        is_public=body.make_public,
    )
    db.add(record)
    db.commit()
    
    # Add to public graph if enabled
    if body.make_public:
        graph_node = GraphNode(
            score_record_id=record.id,
            domain="anonymous",
            content_category=body.content_type,
            overall_score=result["overall_score"],
            truth_score=result["scores"]["truth"],
            consistency_score=result["scores"]["consistency"],
            clarity_score=result["scores"]["clarity"],
            usefulness_score=result["scores"]["usefulness"],
            voice_score=result["scores"]["voice_match"],
            density_score=result["scores"]["density"],
            grade=result["grade"],
            is_public=True,
        )
        db.add(graph_node)
        db.commit()
    
    return ScoreResponse(
        overall_score=result["overall_score"],
        grade=result["grade"],
        scores=result["scores"],
        issues=result["issues"],
        recommendation=result["recommendation"],
        content_hash=content_hash,
    )


@router.get("/score/health", summary="Scoring engine health")
async def score_health():
    db = next(get_db())
    count = db.query(ScoreRecord).count()
    return {"status": "ok", "total_scores": count, "engine": "coherencegraph-v1"}
