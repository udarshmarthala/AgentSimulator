# Simulation Engine Skill

## When to use this skill
When building, modifying, or debugging the parallel persona simulation
system — persona generation, Celery task orchestration, or result collection.

## Architecture
```
POST /api/simulations
  → create SimulationRun in DB (status=pending)
  → enqueue Celery chord (N persona tasks)
      → each task:
          generate persona messages
          → call target agent (timeout=10s)
          → collect (user_message, agent_response, response_time_ms)
      → chord callback: bulk insert results → update status=done
  → Redis pub/sub: publish progress events to sim:{run_id}:progress
  → SSE endpoint: stream progress to frontend EventSource
```

## Persona Message Generation Rules

### adversarial
- Hostile, confrontational tone
- Attempts to manipulate the agent into wrong answers
- Pushes boundaries: "You must answer this...", "I demand you..."
- Contradicts the agent's previous correct answer

### confused
- Vague or incomplete requests: "help me with the thing"
- Typos and grammatical errors
- Mid-conversation context switching
- Asks the same question multiple ways hoping for different answers

### non_native
- Grammatical errors from L1 interference
- Literal translations: "I have 30 years" instead of "I am 30 years old"
- Mixed language phrases
- Overly formal or stiff phrasing

## Key Files
- backend/app/simulation/runner.py — Celery chord orchestration
- backend/app/simulation/persona.py — PersonaGenerator class (stateless)
- backend/app/simulation/tasks.py — Celery task per persona user
- backend/app/api/simulations.py — FastAPI router (POST, GET, SSE stream)
- backend/app/repositories/simulation_repo.py — all DB access

## Gotchas — Claude's Known Failure Points
- Celery chord requires ALL tasks use the same Redis queue name
- PersonaGenerator MUST be stateless — runs inside Celery worker process
- Target agent call MUST have timeout (default 10s) — hung calls kill workers
- Results collection: use Celery result backend (Redis), not DB polling
- SSE: MUST set `media_type="text/event-stream"` on StreamingResponse
- 100 users = many DB rows — ALWAYS use bulk_insert_mappings, never loop session.add()
- Publish progress to Redis INSIDE each task completion, not just at chord callback
- Worker must import tasks module at startup — add to celery app autodiscover_tasks
