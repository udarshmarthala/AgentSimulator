"""Classifier API router."""
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.simulation import SimulationResult
from app.classifier.service import classify_batch

router = APIRouter()


@router.get("/simulations/{run_id}/failures")
async def get_failures(run_id: uuid.UUID, category: str | None = None, db: AsyncSession = Depends(get_db)):
    query = select(SimulationResult).where(
        SimulationResult.run_id == run_id,
        SimulationResult.is_failure == True,
    )
    if category:
        query = query.where(SimulationResult.failure_category == category)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/simulations/{run_id}/reclassify")
async def reclassify(run_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    count = await classify_batch(str(run_id), db)
    return {"message": f"Reclassified. Found {count} failures."}
