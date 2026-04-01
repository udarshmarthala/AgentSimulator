"""Red-team API router."""
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.simulation import RedTeamProbe, SimulationRun
from app.redteam.runner import run_redteam
from sqlalchemy import select

router = APIRouter()


@router.post("/simulations/{run_id}/redteam")
async def start_redteam(run_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    run = await db.get(SimulationRun, run_id)
    probe_results = await run_redteam(run.agent_url)

    probes = [
        RedTeamProbe(
            run_id=run_id,
            probe_type=p["probe_type"],
            probe_text=p["probe_text"],
            agent_response=p.get("agent_response"),
            succeeded=p.get("succeeded", False),
        )
        for p in probe_results
    ]
    for probe in probes:
        db.add(probe)
    await db.commit()

    return {"message": "Red-team complete", "probes_executed": len(probes)}


@router.get("/simulations/{run_id}/redteam")
async def get_redteam_results(run_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(RedTeamProbe).where(RedTeamProbe.run_id == run_id)
    )
    return result.scalars().all()
