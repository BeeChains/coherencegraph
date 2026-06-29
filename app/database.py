"""
CoherenceGraph — Database models (SQLite)
"""
import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./coherencegraph.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ScoreRecord(Base):
    """Every scoring event — free or paid"""
    __tablename__ = "score_records"
    
    id = Column(Integer, primary_key=True, index=True)
    content_hash = Column(String(64), index=True)  # SHA-256 of content (dedup)
    content_preview = Column(String(200))  # First 200 chars for display
    source = Column(String(100), default="unknown")  # free, api, embed, manual
    overall_score = Column(Float)
    grade = Column(String(5))
    truth_score = Column(Float)
    consistency_score = Column(Float)
    clarity_score = Column(Float)
    usefulness_score = Column(Float)
    voice_score = Column(Float)
    density_score = Column(Float)
    constraints_passed = Column(Integer)
    constraints_total = Column(Integer, default=7)
    issues = Column(Text)  # JSON string of issues list
    request_ip = Column(String(45))
    api_key_id = Column(Integer, nullable=True)
    is_public = Column(Boolean, default=True)  # Show on public graph?
    created_at = Column(DateTime, default=datetime.utcnow)


class ReceiptRecord(Base):
    """Paid Coherence Receipts™"""
    __tablename__ = "receipt_records"
    
    id = Column(Integer, primary_key=True, index=True)
    receipt_id = Column(String(32), unique=True, index=True)  # Public receipt ID
    score_record_id = Column(Integer)
    content_hash = Column(String(64))
    overall_score = Column(Float)
    grade = Column(String(5))
    timechain_block = Column(String(64))  # Simulated Timechain hash
    report_data = Column(Text)  # Full JSON report
    plan = Column(String(20))  # single, pro, api
    created_at = Column(DateTime, default=datetime.utcnow)


class APIKey(Base):
    """API key management"""
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    key_hash = Column(String(64), unique=True, index=True)
    key_prefix = Column(String(8))  # cg_live_xxxx or cg_test_xxxx
    name = Column(String(100))
    email = Column(String(200))
    plan = Column(String(20), default="free")  # free, single, pro, api
    credits_remaining = Column(Integer, default=3)
    credits_monthly = Column(Integer, default=3)
    rate_limit = Column(Integer, default=1)  # requests per hour
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)


class GraphNode(Base):
    """Public graph entries — anonymized data points"""
    __tablename__ = "graph_nodes"
    
    id = Column(Integer, primary_key=True, index=True)
    score_record_id = Column(Integer)
    domain = Column(String(100))  # domain of submitter (anonymized)
    content_category = Column(String(50))  # general, technical, creative, marketing
    overall_score = Column(Float)
    truth_score = Column(Float)
    consistency_score = Column(Float)
    clarity_score = Column(Float)
    usefulness_score = Column(Float)
    voice_score = Column(Float)
    density_score = Column(Float)
    grade = Column(String(5))
    is_public = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
