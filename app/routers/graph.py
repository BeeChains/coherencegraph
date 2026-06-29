"""
CoherenceGraph — Graph Router
GET /v1/graph/nodes — Public graph data
GET /v1/graph/stats — Aggregate statistics
"""
import json
import hashlib
from fastapi import APIRouter, Query
from sqlalchemy import func
from app.database import get_db, GraphNode

router = APIRouter()


@router.get("/nodes", summary="Public graph data")
async def graph_nodes(
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    min_score: float = Query(0.0, ge=0.0, le=1.0),
    max_score: float = Query(1.0, ge=0.0, le=1.0),
    category: str = Query("all"),
):
    """
    Returns anonymized graph node data for public visualization.
    Each node is one coherence check that opted into the public graph.
    """
    db = next(get_db())
    query = db.query(GraphNode).filter(GraphNode.is_public == True)
    
    if category != "all":
        query = query.filter(GraphNode.content_category == category)
    
    query = query.filter(GraphNode.overall_score >= min_score)
    query = query.filter(GraphNode.overall_score <= max_score)
    
    total = query.count()
    nodes = query.order_by(GraphNode.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    result_nodes = []
    for node in nodes:
        # Deterministic position from scores
        hash_input = f"{node.id}:{node.overall_score}:{node.truth_score}"
        hash_val = int(hashlib.md5(hash_input.encode()).hexdigest()[:8], 16)
        
        x = (node.truth_score - 0.5) * 200 + (hash_val % 40 - 20)
        y = (node.clarity_score - 0.5) * 200 + ((hash_val >> 8) % 40 - 20)
        
        color_map = {
            "A+": "#00ff88", "A": "#00dd77", "B+": "#88cc44",
            "B": "#ccaa22", "C": "#dd8800", "D": "#ff4444", "F": "#ff0000",
        }
        
        result_nodes.append({
            "id": node.id,
            "x": round(x, 1),
            "y": round(y, 1),
            "size": max(4, int(node.overall_score * 15)),
            "color": color_map.get(node.grade, "#888888"),
            "grade": node.grade,
            "overall_score": node.overall_score,
            "category": node.content_category,
            "dimensions": {
                "truth": node.truth_score,
                "consistency": node.consistency_score,
                "clarity": node.clarity_score,
                "usefulness": node.usefulness_score,
                "voice": node.voice_score,
                "density": node.density_score,
            },
            "created_at": node.created_at.isoformat() if node.created_at else None,
        })
    
    return {
        "nodes": result_nodes,
        "pagination": {"page": page, "per_page": per_page, "total": total, "pages": max(1, (total + per_page - 1) // per_page)},
        "graph_meta": {"title": "CoherenceGraph — Public AI Coherence Data", "version": "1.0", "force_directed": True},
    }


@router.get("/stats", summary="Aggregate graph statistics")
async def graph_stats():
    """Public aggregate statistics — shown on free landing page"""
    db = next(get_db())
    
    total = db.query(GraphNode).filter(GraphNode.is_public == True).count()
    avg_score = db.query(func.avg(GraphNode.overall_score)).filter(GraphNode.is_public == True).scalar() or 0
    max_score = db.query(func.max(GraphNode.overall_score)).filter(GraphNode.is_public == True).scalar() or 0
    min_score = db.query(func.min(GraphNode.overall_score)).filter(GraphNode.is_public == True).scalar() or 0
    
    grades = {}
    for grade in ["A+", "A", "B+", "B", "C", "D", "F"]:
        count = db.query(GraphNode).filter(GraphNode.grade == grade, GraphNode.is_public == True).count()
        if count > 0:
            grades[grade] = count
    
    categories = {}
    for cat in ["general", "technical", "creative", "marketing"]:
        count = db.query(GraphNode).filter(GraphNode.content_category == cat, GraphNode.is_public == True).count()
        if count > 0:
            categories[cat] = count
    
    return {
        "total_audits": total,
        "average_score": round(float(avg_score), 3),
        "highest_score": round(float(max_score), 3),
        "lowest_score": round(float(min_score), 3),
        "grade_distribution": grades,
        "category_breakdown": categories,
        "graph_active": total > 0,
    }
