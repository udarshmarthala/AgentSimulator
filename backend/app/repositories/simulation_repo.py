import uuid
import os
from typing import Optional
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import selectinload

from app.models.simulation import SimulationRun, SimulationResult
from app.models.enums import SimStatus

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://agentsim:agentsim@postgres:5432/agentsim")
engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session


class SimulationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_run(self, agent_url: str, agent_name: Optional[str],
                         total_users: int, persona_mix: dict) -> SimulationRun:
        run = SimulationRun(
            agent_url=agent_url,
            agent_name=agent_name,
            total_users=total_users,
            persona_mix=persona_mix,
            status=SimStatus.pending,
        )
        self.session.add(run)
        await self.session.commit()
        await self.session.refresh(run)
        return run

    async def get_run(self, run_id: uuid.UUID) -> Optional[SimulationRun]:
        result = await self.session.execute(
            select(SimulationRun)
            .options(selectinload(SimulationRun.results))
            .where(SimulationRun.id == run_id)
        )
        return result.scalar_one_or_none()

    async def update_status(self, run_id: uuid.UUID, status: SimStatus,
                            error_message: Optional[str] = None) -> None:
        await self.session.execute(
            update(SimulationRun)
            .where(SimulationRun.id == run_id)
            .values(status=status, error_message=error_message)
        )
        await self.session.commit()

    async def bulk_insert_results(self, results: list[dict]) -> None:
        """Bulk insert simulation results — never use a loop of session.add()."""
        if not results:
            return
        await self.session.execute(SimulationResult.__table__.insert(), results)
        await self.session.commit()


# Sync versions for Celery workers (cannot use async in worker context easily)
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

SYNC_DB_URL = DATABASE_URL.replace("postgresql+asyncpg", "postgresql+psycopg2")
sync_engine = create_engine(SYNC_DB_URL)
SyncSession = sessionmaker(sync_engine)


def sync_bulk_insert_results(results: list[dict]) -> None:
    with SyncSession() as session:
        if results:
            session.execute(SimulationResult.__table__.insert(), results)
            session.commit()


def sync_update_status(run_id: str, status: SimStatus) -> None:
    with SyncSession() as session:
        session.execute(
            update(SimulationRun)
            .where(SimulationRun.id == uuid.UUID(run_id))
            .values(status=status)
        )
        session.commit()
