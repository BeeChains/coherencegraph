# 🚀 CoherenceGraph — Deployment Guide

## What You Have

A complete production-ready FastAPI application in `C:\Users\myspi\coherencegraph\`

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI entry point |
| `app/scoring.py` | Coherence scoring engine (ported from your local tools) |
| `app/database.py` | SQLite database + models |
| `app/routers/score.py` | Free scoring endpoint |
| `app/routers/receipts.py` | Paid receipt endpoint |
| `app/routers/graph.py` | Public graph data |
| `app/routers/auth.py` | API key management |
| `app/routers/embed.js` | Embeddable widget |
| `app/templates/index.html` | Landing page + scoring UI |
| `scripts/setup.sh` | One-shot server provisioning |
| `scripts/deploy.sh` | Update code after initial setup |

## What You Need To Do

### Step 1: Transfer Code to Droplet

Run this from YOUR laptop (Git Bash or PowerShell):

```bash
# Clone or create the repo
cd C:\Users\myspi\coherencegraph

# Option A: Push to GitHub first (recommended)
git init
git add .
git commit -m "CoherenceGraph v1.0 production ready"
git remote add origin git@github.com:YOUR_USERNAME/coherencegraph.git
git push -u origin main

# Then on the droplet:
# ssh root@167.71.25.2
# cd /opt && git clone git@github.com:YOUR_USERNAME/coherencegraph.git
# cd coherencegraph && bash scripts/setup.sh

# Option B: SCP the files directly
scp -r C:\Users\myspi\coherencegraph\* root@167.71.25.2:/opt/coherencegraph/
ssh root@167.71.25.2 "cd /opt/coherencegraph && bash scripts/setup.sh"
```

### Step 2: Configure DNS

Point this A record in your WordPress.com DNS management:
```
coherence.innerinetcompany.com  →  167.71.25.2
```

WordPress.com DNS steps:
1. Go to https://wordpress.com/domains → innerinetcompany.com → DNS
2. Add A record:
   - Host: coherence
   - Points to: 167.71.25.2
   - TTL: 300s
3. Wait 5-10min for DNS propagation

### Step 3: After Setup Completes

Verify everything works:

```bash
# On the droplet
ssh root@167.71.25.2

# Check service status
systemctl status coherencegraph

# Check it responds
curl http://localhost:8000/health

# Test scoring
curl -X POST http://localhost:8000/v1/score \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"Write about AI","output":"AI agents in 2026 require observer layers for coherence governance."}'

# Check logs
journalctl -u coherencegraph -f
```

### Step 4: Verify Online

```bash
# From your laptop
curl https://coherence.innerinetcompany.com/health
curl https://coherence.innerinetcompany.com/v1/graph/stats
```

Visit https://coherence.innerinetcompany.com in a browser.

## API Endpoints (Live)

| Endpoint | Auth | Description |
|----------|------|-------------|
| `GET /` | None | Landing page + scoring UI |
| `GET /health` | None | Service health |
| `POST /v1/score` | None | Free coherence score (3/hour/IP) |
| `POST /v1/receipts` | API Key | Full Coherence Receipt™ (costs 1 credit) |
| `GET /v1/receipts/:id` | None | Retrieve any receipt |
| `GET /v1/graph/nodes` | None | Public graph node data |
| `GET /v1/graph/stats` | None | Aggregate statistics |
| `POST /v1/api-keys` | None | Create API key |
| `GET /v1/usage?api_key=KEY` | None | Check credits/usage |
| `GET /embed.js` | None | Embeddable widget |

## Post-Launch Checklist

- [ ] DNS resolves correctly
- [ ] SSL cert installed (Let's Encrypt auto-setup)
- [ ] Health endpoint returns `{"status": "ok"}`
- [ ] Free scoring works from browser
- [ ] API key creation works
- [ ] Graph stats page shows data
- [ ] embed.js works (test on innerinetcompany.com)
- [ ] Turn on firewall (ufw)

## Next Features (After Launch)

1. **Webhook notifications** for Pro users
2. **Slack/Discord bot** for scoring
3. **Leaderboard** of highest-scoring submissions
4. **AI agency bundle** — monthly coherence monitoring
5. **WordPress MCP integration** — auto-publish audit posts
