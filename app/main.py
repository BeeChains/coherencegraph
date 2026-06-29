"""
CoherenceGraph — Main Application
"""
import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.database import init_db
from app.routers import score, receipts, graph, auth, embed

app = FastAPI(
    title="CoherenceGraph",
    description="The Public Graph of AI Coherence — Check if your AI is aware of itself",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(score.router, prefix="/v1", tags=["scoring"])
app.include_router(receipts.router, prefix="/v1", tags=["receipts"])
app.include_router(graph.router, prefix="/v1/graph", tags=["graph"])
app.include_router(auth.router, prefix="/v1", tags=["auth"])
app.include_router(embed.router, tags=["embed"])


@app.on_event("startup")
async def startup():
    init_db()


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home(request: Request):
    templates = Jinja2Templates(directory="app/templates")
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health():
    return {"status": "ok", "service": "coherencegraph", "version": "1.0.0"}
