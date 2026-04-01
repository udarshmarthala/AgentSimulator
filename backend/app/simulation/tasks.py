"""
Celery tasks for parallel persona simulation.
Each task simulates one user persona against the target agent.
"""
import asyncio
import json
import time
import httpx
import redis as sync_redis
import os
from celery import shared_task
from app.models.enums import PersonaType

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
AGENT_TIMEOUT = 10  # seconds


@shared_task(bind=True, max_retries=2)
def simulate_persona_task(self, run_id: str, persona_index: int, persona_type_str: str, agent_url: str, n_turns: int = 3):
    """
    Simulate one persona user against the target agent.
    Publishes progress to Redis after completion.
    Returns list of result dicts for chord callback.
    """
    from app.simulation.persona import PersonaGenerator

    persona_type = PersonaType(persona_type_str)
    messages = PersonaGenerator.generate_messages(persona_type, n_turns)
    results = []

    for turn_index, user_message in enumerate(messages):
        agent_response = None
        response_time_ms = None
        try:
            start = time.time()
            with httpx.Client(timeout=AGENT_TIMEOUT) as client:
                resp = client.post(agent_url, json={"message": user_message})
                agent_response = resp.json().get("response", resp.text)
            response_time_ms = int((time.time() - start) * 1000)
        except Exception as e:
            agent_response = f"ERROR: {str(e)}"

        results.append({
            "run_id": run_id,
            "persona_type": persona_type_str,
            "persona_index": persona_index,
            "turn_index": turn_index,
            "user_message": user_message,
            "agent_response": agent_response,
            "is_failure": False,
            "response_time_ms": response_time_ms,
        })

    # Publish progress event to Redis pub/sub
    try:
        r = sync_redis.from_url(REDIS_URL)
        r.publish(
            f"sim:{run_id}:progress",
            json.dumps({"type": "progress", "persona_index": persona_index})
        )
    except Exception:
        pass  # don't fail task if redis publish fails

    return results


@shared_task
def aggregate_results_callback(all_results: list, run_id: str):
    """
    Chord callback — runs after all persona tasks complete.
    Bulk inserts results, updates run status, triggers classifier.
    """
    import asyncio
    from app.database import AsyncSessionLocal
    from app.models.simulation import SimulationResult, SimulationRun
    from app.models.enums import SimStatus
    from sqlalchemy import update
    import uuid
    import redis as sync_redis

    flat_results = [r for sublist in all_results for r in sublist]

    async def _save():
        async with AsyncSessionLocal() as session:
            # Bulk insert all results
            mappings = [
                {**r, "id": uuid.uuid4(), "run_id": uuid.UUID(r["run_id"])}
                for r in flat_results
            ]
            await session.execute(SimulationResult.__table__.insert(), mappings)
            # Update run status to done
            await session.execute(
                update(SimulationRun)
                .where(SimulationRun.id == uuid.UUID(run_id))
                .values(status=SimStatus.done)
            )
            await session.commit()

    asyncio.run(_save())

    # Trigger classifier as separate task
    classify_run.delay(run_id)

    # Publish completion event
    try:
        r = sync_redis.from_url(REDIS_URL)
        r.publish(f"sim:{run_id}:progress", json.dumps({"type": "complete"}))
    except Exception:
        pass


@shared_task
def classify_run(run_id: str):
    """Trigger batch classification after simulation completes."""
    # Implemented in Phase 3 — classifier pipeline
    pass
