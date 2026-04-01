"""Reports API router — PDF export."""
import uuid
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.database import get_db
from app.reports.generator import generate_report

router = APIRouter()


class ExportRequest(BaseModel):
    run_id: str
    include_heatmap: bool = True
    include_redteam: bool = True


@router.post("/reports/export")
async def export_report(req: ExportRequest, db: AsyncSession = Depends(get_db)):
    pdf_bytes = await generate_report(
        req.run_id, db,
        include_heatmap=req.include_heatmap,
        include_redteam=req.include_redteam,
    )
    return StreamingResponse(
        iter([pdf_bytes]),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=agentsim-report-{req.run_id}.pdf"
        },
    )
