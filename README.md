# Tommy Trill OS

An AI-powered creator operating system for the Tommy Trill YouTube channel —
generative AI, AI video, filmmaking, workflows, tools, and creator education.

Every video follows the loop:

> **Discover → Evaluate → Package → Produce → Publish → Analyze → Learn**

The system removes decision fatigue and maximizes search traffic, thumbnail
CTR, retention, subscriber growth, and output quality. See [PRD.md](./PRD.md)
for the full product spec.

---

## Modules

| # | Module | What it does | Where |
|---|--------|--------------|-------|
| 1 | **Trend Radar** | Score topics on Search, Urgency, Authority, Interest, Competition → 0–100 Opportunity Score | `/trends` |
| 2 | **Video Idea Engine** | Turn a topic into typed ideas (test/tutorial/review/…) with angle, length, priority | `/ideas` |
| 3 | **Packaging Engine** | 10 titles (5 categories), 5 thumbnail concepts, 3 result-first hooks, SEO description, chapters, tags, pinned comment | `/ideas/[id]` → Packaging |
| 4 | **Script Framework** | Timestamped outlines with talking beats — never robotic scripts | `/ideas/[id]` → Script |
| 5 | **Production System** | Recording / editing / export checklists | `/ideas/[id]` → Production |
| 6 | **Asset Library** | Logos, LUTs, SFX, templates, face cutouts, brand colors | `/assets` |
| 7 | **Publishing Engine** | Full upload package: YouTube + Community, X, Instagram, TikTok, Threads, LinkedIn | `/ideas/[id]` → Publishing |
| 8 | **Analytics Engine** | Snapshots (views, CTR, retention, AVD, subs, traffic) + cross-video pattern detection | `/analytics` |
| 9 | **Knowledge Database** | Every published video with metadata and lessons learned | `/analytics` |
| 10 | **Learning Engine** | Creator Notes: what worked / failed / repeat / avoid — closing the feedback loop | `/analytics` |

Plus a node-based **Workflow Canvas** (`/canvas`) showing topics and ideas
flowing through the operating loop, and a **Mission Control** dashboard (`/`).

### Opportunity score

```
base  = (Search × .35) + (Urgency × .25) + (Authority × .25) + (Interest × .15)   # 1–10 inputs
score = base × 10 − Competition × 1.25                                            # 0–100
```

This reproduces the PRD's worked example: Search 10, Urgency 10, Authority 10,
Interest 8, Competition 4 → **92/100**.

---

## Stack

- **Frontend** — Next.js 15 (App Router), TypeScript, Tailwind CSS 4, React Flow. Dark-mode glassmorphism UI.
- **Backend** — FastAPI, SQLAlchemy 2, Pydantic 2. SQLite by default, PostgreSQL via `DATABASE_URL`.
- **AI** — Claude API (`claude-opus-4-8`, adaptive thinking, structured outputs). Without an API key the system falls back to deterministic templates, so everything works offline.

## Quick start

### Backend

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env          # add ANTHROPIC_API_KEY to enable Claude
.venv/bin/python -m app.seed  # optional: demo data
.venv/bin/uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:3000 (expects the API at `http://localhost:8000`; override
with `NEXT_PUBLIC_API_URL`).

### Docker

```bash
docker compose up --build
```

Brings up PostgreSQL, the API (seeded), and the frontend.

### Tests

```bash
cd backend && .venv/bin/python -m pytest tests/ -q
```

Covers the PRD scoring example and the full Module 1→10 pipeline end to end.

---

## Roadmap (toward the autonomous growth partner)

- Live trend ingestion (YouTube/X/Reddit/Product Hunt via Tavily/Exa/Serper)
- YouTube Analytics API sync instead of manual snapshots
- Thumbnail generation (GPT Image / Midjourney / Flux) from concepts
- n8n / LangGraph automations for the Discover → Learn loop
- Redis + Celery for scheduled radar sweeps and snapshot capture
- Recommendation memory: feed Creator Notes back into packaging prompts
