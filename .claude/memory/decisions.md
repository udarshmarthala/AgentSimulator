# Architecture Decisions Log

## ADR-001: Parallel Simulation via Celery + Redis
**Decision**: Use Celery workers with Redis broker for 100+ parallel personas.
**Reason**: asyncio alone hits GIL limits for CPU-bound persona logic at scale.
**Impact**: Each simulation run = one Celery chord; results aggregated via callback.
**Warning**: Do NOT use threading.Thread for personas — use Celery tasks only.

## ADR-002: 5-Category Classifier — Fixed Enum
**Decision**: Failure categories are a fixed Python Enum:
             HALLUCINATION, REFUSAL, LOOP, OFF_TOPIC, TOXIC. Not a string field.
**Reason**: Prevents classifier drift and schema inconsistency across sessions.
**Impact**: DB column type = ENUM in PostgreSQL. Alembic migration required to add.

## ADR-003: Real-Time Updates via Redis Pub/Sub → SSE
**Decision**: Backend publishes sim progress to Redis channel, FastAPI reads and
              streams to frontend via Server-Sent Events (SSE), not WebSocket.
**Reason**: SSE is simpler for one-way server→client updates; no WS overhead.
**Impact**: Frontend uses EventSource API, not socket.io.

## ADR-004: PDF Export = Backend Only (WeasyPrint)
**Decision**: PDF generation happens in FastAPI endpoint, returned as blob.
**Reason**: Client-side PDF (jsPDF) cannot replicate Recharts SVG accurately.
**Impact**: Frontend POSTs report config, receives PDF blob, triggers download.

## ADR-005: Persona Types — Three Fixed Classes
**Decision**: adversarial, confused, non_native — stored as PostgreSQL ENUM.
**Reason**: Red-team module probes are persona-type-specific. Needs to be stable.
**Impact**: Classifier and heatmap both filter/group by persona_type.

## ADR-006: Heatmap Data = Aggregated Query, Not Raw Logs
**Decision**: Heatmap endpoint runs aggregation SQL, never returns raw sim logs.
**Reason**: Raw logs at 100+ users x N turns = too large for frontend.
**Impact**: /api/heatmap returns pre-aggregated {persona_type, category, count}.

## ADR-007: Bulk Insert for Simulation Results
**Decision**: Use bulk_insert_mappings() for all simulation result writes.
**Reason**: 100 users x N turns = potentially thousands of rows per run.
            Loop of session.add() is too slow and causes timeouts.
**Impact**: backend/app/simulation/tasks.py must batch collect then bulk insert.
