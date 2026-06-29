# CoherenceGraph — Production Platform
# Live at: https://coherence.innerinetcompany.com
# Observer-based AI coherence scoring + public graph + paid audits

## Architecture

```
coherencegraph/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI entry point
│   ├── database.py          # SQLite setup
│   ├── models.py            # SQLAlchemy models
│   ├── scoring.py           # Coherence scoring engine (ported from local)
│   ├── observer.py          # Observer Core analysis (LLM-powered)
│   ├── auth.py              # API key + token management
│   ├── graph_engine.py      # Public graph data generation
│   ├── schemas.py           # Pydantic request/response models
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── score.py         # POST /v1/score — free scoring
│   │   ├── receipts.py      # POST /v1/receipts — paid receipts
│   │   ├── graph.py         # GET /v1/graph — public graph data
│   │   ├── auth.py          # POST /v1/api-keys — key management
│   │   └── embed.py         # GET /embed.js — embeddable widget
│   └── templates/
│       └── index.html       # Public frontend + graph UI
├── scripts/
│   ├── setup.sh             # One-shot server provisioning
│   └── deploy.sh            # Deploy latest code
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
└── .env.example
```

## What It Does

| Endpoint | Auth | Description |
|----------|------|-------------|
| `GET /` | None | Public landing page + live graph |
| `GET /graph` | None | Public graph explorer (paginated) |
| `POST /v1/score` | None | Free 6-dimension coherence score |
| `POST /v1/receipts` | API Key | Full Coherence Receipt™ + Timechain mint |
| `GET /v1/graph/nodes` | None | Public graph node data (JSON) |
| `GET /v1/graph/stats` | None | Aggregate stats (free page) |
| `POST /v1/api-keys` | Admin key | Create new API key |
| `GET /v1/usage/:key` | API Key | Usage stats for billing |

## Pricing Enforcement

| Plan | Credits/mo | Rate Limit | Endpoint Access |
|------|-----------|------------|-----------------|
| Free | 3 | 1/hour | `/v1/score` only |
| Single | 1 | 10/hour | `/v1/score` + `/v1/receipts` |
| Pro | 50 | 100/hour | All + private graph |
| API | 500 | 1000/hour | All + white-label |
