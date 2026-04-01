# AgentSim — AI Agent Testing Platform

## What This Project Does
Full-stack platform: simulate 100+ parallel users (adversarial, confused,
non-native personas) against AI agents. Auto-classify failures across 5
categories. Red-team module for prompt injections. Visual heatmap + PDF export.

## Stack
- Frontend: React 18, TypeScript, Recharts, Vite, TailwindCSS
- Backend: FastAPI (Python 3.11+), Celery workers
- Queue: Redis (job queue + pub/sub for real-time sim updates)
- DB: PostgreSQL (via SQLAlchemy async + Alembic migrations)
- PDF: WeasyPrint (backend-generated, served as blob)

## Repo Layout
- /frontend — React app, all UI components, Recharts visualizations
- /backend/app/api — FastAPI routers
- /backend/app/simulation — persona engine, parallel runner
- /backend/app/classifier — 5-category failure classifier
- /backend/app/redteam — prompt injection + jailbreak probes
- /backend/app/reports — PDF generation
- /backend/app/models — SQLAlchemy ORM models
- /tests — pytest (backend) + vitest (frontend)

## Hard Rules
- Never run DB migrations without showing the SQL diff first
- Never commit .env files — use .env.example
- Never use sync SQLAlchemy in async FastAPI routes — always await
- Redis keys must follow namespace pattern: sim:{sim_id}:*
- All classifier categories are FIXED: hallucination, refusal, loop,
  off-topic, toxic — never rename or add without updating schema
- PDF export is backend-only — never do it client-side

## Code Conventions
- Frontend: functional components only, no class components
- Frontend: all API calls through /frontend/src/api/ layer, never inline fetch
- Backend: Pydantic v2 models for all request/response schemas
- Backend: repository pattern for all DB access — no raw queries in routes
- Python: black + ruff formatting, type hints required everywhere

## Verification Commands
- Backend tests: `cd backend && pytest tests/ -v --tb=short`
- Frontend tests: `cd frontend && npm run test`
- Type check frontend: `cd frontend && npm run typecheck`
- Start full stack: `docker-compose up`
- DB migration: `alembic upgrade head`

## Architecture Decisions
See .claude/memory/decisions.md BEFORE touching simulation, classifier, or DB.

## DB Schema
See .claude/memory/schema.md for current table definitions. NEVER guess columns.

## Recurring Errors
See .claude/memory/errors.md BEFORE debugging async/Redis/Celery issues.

## When Compacting
Preserve: active simulation run state, current failing tests, classifier
category definitions, Redis key schema, list of modified files.
