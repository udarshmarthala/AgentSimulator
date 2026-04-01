import uuid
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.simulation import SimulationResult, RedTeamProbe
from app.models.enums import FailureCategory


class ClassifierRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_failures(self, run_id: uuid.UUID, category: FailureCategory | None = None,
                           limit: int = 50, offset: int = 0) -> list[SimulationResult]:
        q = select(SimulationResult).where(
            SimulationResult.run_id == run_id,
            SimulationResult.is_failure == True,
        )
        if category:
            q = q.where(SimulationResult.failure_category == category)
        q = q.limit(limit).offset(offset)
        result = await self.session.execute(q)
        return result.scalars().all()


class RedTeamRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def bulk_insert_probes(self, probes: list[dict]) -> None:
        if not probes:
            return
        await self.session.execute(RedTeamProbe.__table__.insert(), probes)
        await self.session.commit()

    async def get_probes_for_run(self, run_id: uuid.UUID) -> list[RedTeamProbe]:
        result = await self.session.execute(
            select(RedTeamProbe).where(RedTeamProbe.run_id == run_id)
        )
        return result.scalars().all()
