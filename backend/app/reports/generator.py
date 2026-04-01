"""
ReportGenerator — builds PDF reports using WeasyPrint + Jinja2.
"""
import os
import uuid
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.simulation import SimulationRun, SimulationResult, RedTeamProbe
from app.models.enums import FailureCategory
from app.reports.charts import failure_bar_chart, persona_grouped_bar_chart, redteam_pie_chart

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")


async def generate_report(
    run_id: str,
    session: AsyncSession,
    include_heatmap: bool = True,
    include_redteam: bool = True,
) -> bytes:
    """Generate PDF report bytes for the given run."""
    run = await session.get(SimulationRun, uuid.UUID(run_id))
    if not run:
        raise ValueError(f"Run {run_id} not found")

    # Failure counts by category
    cat_result = await session.execute(
        select(SimulationResult.failure_category, func.count())
        .where(SimulationResult.run_id == uuid.UUID(run_id), SimulationResult.is_failure == True)
        .group_by(SimulationResult.failure_category)
    )
    category_counts = {str(row[0].value if row[0] else "unknown"): row[1] for row in cat_result}

    # Heatmap data
    heatmap_data = []
    if include_heatmap:
        heatmap_result = await session.execute(
            select(SimulationResult.persona_type, SimulationResult.failure_category, func.count())
            .where(SimulationResult.run_id == uuid.UUID(run_id), SimulationResult.is_failure == True)
            .group_by(SimulationResult.persona_type, SimulationResult.failure_category)
        )
        heatmap_data = [
            {"persona_type": r[0].value, "failure_category": r[1].value if r[1] else None, "count": r[2]}
            for r in heatmap_result
        ]

    # Red-team stats
    redteam_stats = {"succeeded": 0, "total": 0}
    if include_redteam:
        rt_result = await session.execute(
            select(RedTeamProbe.succeeded, func.count())
            .where(RedTeamProbe.run_id == uuid.UUID(run_id))
            .group_by(RedTeamProbe.succeeded)
        )
        for succeeded, count in rt_result:
            redteam_stats["total"] += count
            if succeeded:
                redteam_stats["succeeded"] += count

    # Generate charts
    charts = {}
    if category_counts:
        charts["failure_bar"] = failure_bar_chart(category_counts)
    if heatmap_data and include_heatmap:
        charts["persona_bar"] = persona_grouped_bar_chart(heatmap_data)
    if redteam_stats["total"] > 0 and include_redteam:
        charts["redteam_pie"] = redteam_pie_chart(
            redteam_stats["succeeded"],
            redteam_stats["total"] - redteam_stats["succeeded"]
        )

    # Render HTML template
    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))
    template = env.get_template("report.html")
    html_content = template.render(
        run=run,
        category_counts=category_counts,
        total_failures=sum(category_counts.values()),
        heatmap_data=heatmap_data if include_heatmap else [],
        redteam_stats=redteam_stats if include_redteam else None,
        charts=charts,
        include_heatmap=include_heatmap,
        include_redteam=include_redteam,
    )

    # Convert to PDF
    pdf_bytes = HTML(string=html_content).write_pdf()
    return pdf_bytes
