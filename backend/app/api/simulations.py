"""
Simulation API router.
Implements: POST /simulations, GET /simulations/{id}, GET /simulations/{id}/stream
"""
import uuid
import json
import asyncio
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.database import get_db
from app.models.simulation import SimulationRun
from app.models.enums import SimStatus
import redis.asyncio as aioredis
import os

router = APIRouter()
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")


class PersonaMixSchema(BaseModel):
    adversarial: int = 33
    confused: int = 33
    non_native: int = 34


class CreateSimulationRequest(BaseModel):
    agent_url: str
    agent_name: str | None = None
    total_users: int = 100
    persona_mix: PersonaMixSchema = PersonaMixSchema()


@router.post("/simulations")
async def create_simulation(req: CreateSimulationRequest, db: AsyncSession = Depends(get_db)):
    run = SimulationRun(
        agent_url=req.agent_url,
        agent_name=req.agent_name,
        total_users=req.total_users,
        persona_mix=req.persona_mix.model_dump(),
        status=SimStatus.running,
    )
    db.add(run)
    await db.commit()
    await db.refresh(run)

    # Launch Celery chord
    from app.simulation.runner import orchestrate_simulation
    orchestrate_simulation(
        str(run.id),
        req.agent_url,
        req.total_users,
        req.persona_mix.model_dump(),
    )
    return run


@router.get("/simulations/{run_id}")
async def get_simulation(run_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    run = await db.get(SimulationRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Simulation not found")
    return run


@router.get("/simulations/{run_id}/stream")
async def stream_simulation(run_id: uuid.UUID):
    """SSE endpoint — streams sim progress from Redis pub/sub."""
    async def event_generator():
        r = await aioredis.from_url(REDIS_URL)
        pubsub = r.pubsub()
        await pubsub.subscribe(f"sim:{run_id}:progress")
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    yield f"data: {message['data'].decode()}\n\n"
                    data = json.loads(message["data"])
                    if data.get("type") == "complete":
                        break
        finally:
            await pubsub.unsubscribe()
            await r.close()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )
