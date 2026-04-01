"""Heatmap aggregation endpoint."""
import uuid
import json
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.simulation import SimulationResult
import redis.asyncio as aioredis
import os

router = APIRouter()
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")


@router.get("/simulations/{run_id}/heatmap")
async def get_heatmap(run_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    cache_key = f"sim:{run_id}:heatmap"
    r = await aioredis.from_url(REDIS_URL)

    # Cache check
    cached = await r.get(cache_key)
    if cached:
        await r.close()
        return json.loads(cached)

    # Aggregation query — NEVER return raw logs
    result = await db.execute(
        select(
            SimulationResult.persona_type,
            SimulationResult.failure_category,
            func.count().label("count"),
        )
        .where(
            SimulationResult.run_id == run_id,
            SimulationResult.is_failure == True,
            SimulationResult.failure_category.isnot(None),
        )
        .group_by(SimulationResult.persona_type, SimulationResult.failure_category)
    )
    data = [
        {
            "persona_type": row.persona_type.value,
            "failure_category": row.failure_category.value,
            "count": row.count,
        }
        for row in result
    ]

    # Cache with 60s TTL
    await r.set(cache_key, json.dumps(data), ex=60)
    await r.close()
    return data
