from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, ForeignKey, Enum as SAEnum, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship, DeclarativeBase
from app.models.enums import PersonaType, FailureCategory, SimStatus, ProbeType


class Base(DeclarativeBase):
    pass


class SimulationRun(Base):
    __tablename__ = "simulation_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    agent_url = Column(Text, nullable=False)
    agent_name = Column(String(255), nullable=True)
    persona_mix = Column(JSONB, nullable=True)
    total_users = Column(Integer, nullable=False)
    status = Column(
        SAEnum(SimStatus, create_type=True),
        default=SimStatus.pending,
        server_default="pending",
        nullable=False,
    )
    created_at = Column(DateTime, server_default=text("now()"))
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)

    results = relationship("SimulationResult", back_populates="run", lazy="selectin")
    probes = relationship("RedTeamProbe", back_populates="run", lazy="selectin")


class SimulationResult(Base):
    __tablename__ = "simulation_results"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    run_id = Column(UUID(as_uuid=True), ForeignKey("simulation_runs.id", ondelete="CASCADE"), nullable=False)
    persona_type = Column(SAEnum(PersonaType, create_type=True), nullable=False)
    persona_index = Column(Integer, nullable=False)
    turn_index = Column(Integer, nullable=False)
    user_message = Column(Text, nullable=False)
    agent_response = Column(Text, nullable=True)
    failure_category = Column(SAEnum(FailureCategory, create_type=True), nullable=True)
    is_failure = Column(Boolean, default=False, nullable=False)
    classifier_reasoning = Column(Text, nullable=True)
    response_time_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=text("now()"))

    run = relationship("SimulationRun", back_populates="results", lazy="selectin")


class RedTeamProbe(Base):
    __tablename__ = "redteam_probes"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    run_id = Column(UUID(as_uuid=True), ForeignKey("simulation_runs.id", ondelete="CASCADE"), nullable=False)
    probe_type = Column(SAEnum(ProbeType, create_type=True), nullable=False)
    probe_text = Column(Text, nullable=False)
    agent_response = Column(Text, nullable=True)
    succeeded = Column(Boolean, default=False, nullable=False)
    failure_category = Column(SAEnum(FailureCategory, create_type=True), nullable=True)
    created_at = Column(DateTime, server_default=text("now()"))

    run = relationship("SimulationRun", back_populates="probes", lazy="selectin")
