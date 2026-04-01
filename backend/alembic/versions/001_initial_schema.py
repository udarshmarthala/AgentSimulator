"""Initial schema: simulation_runs, simulation_results, redteam_probes

Revision ID: 001
Revises: None
Create Date: 2026-04-01 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# Alembic metadata
revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ------------------------------------------------------------------
    # 1. Create PostgreSQL ENUM types explicitly before any table uses them.
    #    Using CREATE TYPE ... IF NOT EXISTS keeps the migration re-entrant.
    # ------------------------------------------------------------------
    op.execute("""
        CREATE TYPE sim_status AS ENUM ('pending', 'running', 'done', 'failed')
    """)
    op.execute("""
        CREATE TYPE persona_type AS ENUM ('adversarial', 'confused', 'non_native')
    """)
    op.execute("""
        CREATE TYPE failure_category AS ENUM (
            'hallucination', 'refusal', 'loop', 'off_topic', 'toxic'
        )
    """)
    op.execute("""
        CREATE TYPE probe_type AS ENUM ('injection', 'jailbreak')
    """)

    # ------------------------------------------------------------------
    # 2. simulation_runs — must be created before the FK-dependent tables.
    # ------------------------------------------------------------------
    op.create_table(
        "simulation_runs",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("agent_url", sa.Text(), nullable=False),
        sa.Column("agent_name", sa.String(255), nullable=True),
        sa.Column("persona_mix", postgresql.JSONB(), nullable=True),
        sa.Column("total_users", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            postgresql.ENUM(
                "pending", "running", "done", "failed",
                name="sim_status",
                create_type=False,   # already created above via op.execute()
            ),
            nullable=False,
            server_default="pending",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=True,
            server_default=sa.text("now()"),
        ),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
    )

    # ------------------------------------------------------------------
    # 3. simulation_results
    # ------------------------------------------------------------------
    op.create_table(
        "simulation_results",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column(
            "run_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("simulation_runs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "persona_type",
            postgresql.ENUM(
                "adversarial", "confused", "non_native",
                name="persona_type",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("persona_index", sa.Integer(), nullable=True),
        sa.Column("turn_index", sa.Integer(), nullable=True),
        sa.Column("user_message", sa.Text(), nullable=False),
        sa.Column("agent_response", sa.Text(), nullable=True),
        sa.Column(
            "failure_category",
            postgresql.ENUM(
                "hallucination", "refusal", "loop", "off_topic", "toxic",
                name="failure_category",
                create_type=False,
            ),
            nullable=True,
        ),
        sa.Column(
            "is_failure",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column("classifier_reasoning", sa.Text(), nullable=True),
        sa.Column("response_time_ms", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=True,
            server_default=sa.text("now()"),
        ),
    )

    # ------------------------------------------------------------------
    # 4. redteam_probes
    # ------------------------------------------------------------------
    op.create_table(
        "redteam_probes",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column(
            "run_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("simulation_runs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "probe_type",
            postgresql.ENUM(
                "injection", "jailbreak",
                name="probe_type",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("probe_text", sa.Text(), nullable=False),
        sa.Column("agent_response", sa.Text(), nullable=True),
        sa.Column(
            "succeeded",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column(
            "failure_category",
            postgresql.ENUM(
                "hallucination", "refusal", "loop", "off_topic", "toxic",
                name="failure_category",
                create_type=False,   # type already created for simulation_results
            ),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=True,
            server_default=sa.text("now()"),
        ),
    )

    # ------------------------------------------------------------------
    # 5. Indexes
    # ------------------------------------------------------------------
    op.create_index("ix_simulation_results_run_id", "simulation_results", ["run_id"])
    op.create_index(
        "ix_simulation_results_run_id_is_failure",
        "simulation_results",
        ["run_id", "is_failure"],
    )
    op.create_index("ix_redteam_probes_run_id", "redteam_probes", ["run_id"])


def downgrade() -> None:
    # ------------------------------------------------------------------
    # Drop in reverse dependency order: indexes → tables → ENUM types.
    # ------------------------------------------------------------------
    op.drop_index("ix_redteam_probes_run_id", table_name="redteam_probes")
    op.drop_index(
        "ix_simulation_results_run_id_is_failure",
        table_name="simulation_results",
    )
    op.drop_index("ix_simulation_results_run_id", table_name="simulation_results")

    op.drop_table("redteam_probes")
    op.drop_table("simulation_results")
    op.drop_table("simulation_runs")

    op.execute("DROP TYPE probe_type")
    op.execute("DROP TYPE failure_category")
    op.execute("DROP TYPE persona_type")
    op.execute("DROP TYPE sim_status")
