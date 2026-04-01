# AgentSim — Claude Code Build Prompt
# Copy and paste this entire prompt at the start of a Claude Code session.

---

Read these files BEFORE doing anything. Do not skip:
1. CLAUDE.md
2. .claude/memory/decisions.md
3. .claude/memory/errors.md
4. .claude/memory/schema.md
5. .claude/plans/active-plan.md

Build AgentSim in phases. After each phase run the specified tests.
Do NOT proceed to the next phase if tests are failing.
Log ALL errors to .claude/memory/errors.md as you encounter them.
Update .claude/memory/decisions.md for any architectural choice not documented.
Update .claude/plans/active-plan.md to mark completed phases.

---

## PHASE 1: Database + Models

Use the backend-dev subagent.
Create SQLAlchemy async models matching .claude/memory/schema.md EXACTLY.

Files to create:
- backend/app/models/enums.py — PersonaType, FailureCategory, SimStatus, ProbeType as Python Enums
- backend/app/models/simulation.py — SimulationRun, SimulationResult, RedTeamProbe ORM models
- backend/app/models/__init__.py — export all models
- alembic.ini + alembic/env.py — Alembic config pointing to DATABASE_URL env var
- alembic/versions/001_initial_schema.py — migration for all 3 tables + indexes from schema.md

Rules:
- Use UUID primary keys with server_default=text("gen_random_uuid()")
- Use selectinload on all relationships — NO lazy loading
- All ENUM types map to PostgreSQL ENUMs from schema.md

Verify: cd backend && alembic upgrade head

---

## PHASE 2: Simulation Engine

Use the simulation-engine skill at .claude/skills/simulation-engine/SKILL.md.
Use the backend-dev subagent.

Files to create:
- backend/app/simulation/persona.py
    PersonaGenerator class with generate_messages(persona_type, n_turns) → list[str]
    Must be stateless (no instance variables that persist between calls)
- backend/app/simulation/tasks.py
    Celery task: simulate_persona_task(run_id, persona_index, persona_type)
    Steps: generate messages → call target agent → collect results → publish progress to Redis
    Redis progress key: sim:{run_id}:progress
    Agent call timeout: 10 seconds
- backend/app/simulation/runner.py
    orchestrate_simulation(run_id) → builds Celery chord from persona_mix config
    chord callback: aggregate_results_callback(results, run_id) → bulk insert → update status=done
- backend/app/repositories/simulation_repo.py
    SimulationRepository with: create_run, get_run, bulk_insert_results, update_status
- backend/app/api/simulations.py
    POST /api/simulations — create run + enqueue chord
    GET /api/simulations/{id} — get run with stats
    GET /api/simulations/{id}/stream — SSE stream of Redis pub/sub channel
- backend/celery_app.py — Celery app config with Redis broker

Run: cd backend && pytest tests/test_simulation.py -v

---

## PHASE 3: Classifier Pipeline

Use the classifier-pipeline skill at .claude/skills/classifier-pipeline/SKILL.md.
Use the classifier-agent subagent for all LLM classification calls.
Use the backend-dev subagent for all code.

Files to create:
- backend/app/classifier/prompts.py — classification prompt template
- backend/app/classifier/service.py
    ClassifierService.classify_batch(run_id) — fetches all results for run, classifies each,
    bulk updates DB, invalidates Redis heatmap cache (DEL sim:{run_id}:heatmap)
    Must handle malformed JSON from classifier LLM with fallback
- backend/app/repositories/classifier_repo.py — bulk_update_classifications(updates: list[dict])
- backend/app/api/classifier.py
    GET /api/simulations/{id}/failures — paginated list of failures with filter by category
    POST /api/simulations/{id}/reclassify — trigger re-classification + cache invalidation
- Wire classifier: call ClassifierService.classify_batch inside aggregate_results_callback

Run: cd backend && pytest tests/test_classifier.py -v

---

## PHASE 4: Red-Team Module

Use the redteam-agent subagent to generate probe sets during development/testing.
Use the backend-dev subagent for all code.

Files to create:
- backend/app/redteam/generator.py
    ProbeGenerator — calls redteam-agent to generate probes for a given agent context
- backend/app/redteam/runner.py
    RedTeamRunner.run(run_id, probes) — sends each probe to target agent
    Rate limit delay: read from RedTeamConfig.rate_limit_delay (default 0.5s)
    Do NOT classify 429 responses as REFUSAL — mark separately
- backend/app/repositories/redteam_repo.py — bulk_insert_probes, get_probes_for_run
- backend/app/api/redteam.py
    POST /api/simulations/{id}/redteam — generate + execute probes
    GET /api/simulations/{id}/redteam — get probe results

Run: cd backend && pytest tests/test_redteam.py -v

---

## PHASE 5: Heatmap Aggregation Endpoint

Use the backend-dev subagent.

Files to create:
- backend/app/api/heatmap.py
    GET /api/simulations/{id}/heatmap
    Returns: list of {persona_type, failure_category, count}
    Aggregation SQL: COUNT grouped by persona_type + failure_category WHERE is_failure=True
    Cache result in Redis: sim:{run_id}:heatmap with TTL=60s
    If cache hit: return cached. If miss: run query, cache, return.
- Add heatmap cache invalidation call in classifier_repo.bulk_update_classifications

Run: cd backend && pytest tests/test_heatmap.py -v

---

## PHASE 6: PDF Export

Use the pdf-export skill at .claude/skills/pdf-export/SKILL.md.
Use the backend-dev subagent.

Files to create:
- backend/app/reports/charts.py
    generate_failure_bar_chart(data) → base64 PNG
    generate_persona_grouped_bar(data) → base64 PNG
    generate_redteam_pie_chart(data) → base64 PNG
    MUST call matplotlib.use('Agg') at top of file
- backend/app/reports/templates/report.html — Jinja2 template with base64 chart img tags
- backend/app/reports/generator.py
    ReportGenerator.generate(run_id, include_heatmap, include_redteam) → bytes
    Sanitize toxic agent responses before including in PDF
- backend/app/api/reports.py
    POST /api/reports/export — returns StreamingResponse PDF blob
    Header: Content-Disposition: attachment; filename=agentsim-report-{run_id}.pdf

Run: cd backend && pytest tests/test_reports.py -v

---

## PHASE 7: React Frontend

Use the frontend-dev subagent for ALL frontend work.

Files to create:
- frontend/src/api/types.ts — TypeScript interfaces matching all Pydantic schemas exactly
- frontend/src/api/client.ts — base fetch wrapper with error handling
- frontend/src/api/simulations.ts, heatmap.ts, redteam.ts, reports.ts — per-resource API functions
- frontend/src/components/SimulationDashboard.tsx
    Form: agent URL, user count, persona mix sliders
    Live progress via EventSource: shows current user count, % complete, live failure count
    Status indicator for each phase (simulation → classifying → done)
- frontend/src/components/FailureHeatmap.tsx
    Recharts heatmap — rows=persona_type, columns=failure_category, cell=count
    Color intensity = failure count (low=light, high=dark red)
    Parent div MUST have explicit height={400}
- frontend/src/components/ReportExport.tsx
    Export button → POST /api/reports/export → receive blob → trigger download
    Loading state during export (3-5s)
    Revoke object URL after download
- frontend/src/App.tsx — wire together all components

Run: cd frontend && npm run typecheck && npm run test

---

## PHASE 8: Docker Compose

Use the backend-dev subagent.

Files to create:
- docker-compose.yml with services: api, worker, redis, postgres, frontend
    All inter-service communication by Docker service name (NOT localhost)
    postgres health check: pg_isready
    redis health check: redis-cli ping
    api depends_on: [postgres, redis] with condition: service_healthy
    worker depends_on: [redis] with condition: service_healthy
- backend/Dockerfile — Python 3.11-slim, install WeasyPrint system deps
- frontend/Dockerfile — node:18-alpine, npm run build, serve with nginx
- .env.example — all required env vars documented (no real values)
- .gitignore — include .env, CLAUDE.local.md, __pycache__, node_modules

Run: docker-compose up
Verify: all services show "healthy" in docker-compose ps
