# Recurring Errors & Fixes

## Error: SQLAlchemy "MissingGreenlet" in async routes
**Symptom**: greenlet_spawn error when accessing ORM relationships in async context
**Fix**: Use `selectinload()` or `joinedload()` in the query — never lazy load
        in async routes. Add `lazy="selectin"` to relationship definitions.
**File**: backend/app/models/*.py

## Error: Celery tasks not picking up Redis broker
**Symptom**: Tasks stuck in PENDING state, workers show "no tasks received"
**Fix**: Broker URL must be `redis://redis:6379/0` (Docker service name),
        NOT `localhost`. Check docker-compose service name matches.

## Error: Recharts ResponsiveContainer has zero height
**Symptom**: Charts render but show empty space / invisible
**Fix**: Parent div MUST have explicit height: `<div style={{height: 400}}>`
        ResponsiveContainer cannot infer height from auto parent.

## Error: SSE connection drops after 30 seconds
**Symptom**: Frontend EventSource stops receiving updates mid-simulation
**Fix**: Add `keepalive: True` to FastAPI StreamingResponse. Also set
        nginx proxy_read_timeout to 300s if behind nginx.

## Error: Alembic "Can't locate revision" on fresh DB
**Symptom**: `alembic upgrade head` fails on clean PostgreSQL container
**Fix**: For fresh DB: just `alembic upgrade head` with no stamp.
        For existing DB with data: `alembic stamp head` first.

## Error: WeasyPrint missing fonts in Docker
**Symptom**: PDF exports with garbled or missing text in container
**Fix**: Add to Dockerfile:
        `RUN apt-get install -y fonts-liberation libpango-1.0-0 libcairo2`

## Error: Red-team probes hitting rate limits on target agent
**Symptom**: All red-team results show HTTP 429, classified as "refusal"
**Fix**: Add `rate_limit_delay: float` config to RedTeamConfig. Default 0.5s.
        429s must be classified separately — not as REFUSAL failures.

## Error: Celery chord callback not firing
**Symptom**: Individual tasks complete but aggregate callback never runs
**Fix**: All tasks in chord must use the same result backend (Redis).
        Check CELERY_RESULT_BACKEND matches CELERY_BROKER_URL base URL.

## Error: Frontend TypeScript errors on API response types
**Symptom**: `Property X does not exist on type Y` in components
**Fix**: All API response types must be defined in frontend/src/api/types.ts.
        Never use `any` — always match exact Pydantic schema field names.
