# PDF Export Skill

## When to use this skill
When building or fixing the one-click PDF report export feature.

## How It Works
```
Frontend: POST /api/reports/export
          Body: {run_id, include_heatmap: bool, include_redteam: bool}

Backend:
  1. Query aggregated stats for run_id from PostgreSQL
  2. Generate matplotlib charts (bar, grouped bar, pie) as base64 PNG
  3. Render Jinja2 HTML template with stats + base64 images
  4. WeasyPrint converts HTML → PDF bytes in memory
  5. Return StreamingResponse(pdf_bytes, media_type="application/pdf")
     with header: Content-Disposition: attachment; filename=agentsim-report-{run_id}.pdf

Frontend:
  6. Receive response → create Blob → create object URL → trigger <a> download
  7. MUST call URL.revokeObjectURL() after download trigger
```

## Chart Types for PDF (matplotlib, NOT Recharts)
| Chart                  | Type         | Data Source                              |
|------------------------|--------------|------------------------------------------|
| Failures by Category   | Bar chart    | COUNT grouped by failure_category        |
| Failures by Persona    | Grouped bar  | COUNT grouped by persona_type + category |
| Red-team Success Rate  | Pie chart    | succeeded=true vs false from redteam_probes |

Match color scheme to frontend heatmap (use same hex codes from TailwindCSS config).

## Key Files
- backend/app/api/reports.py — POST /api/reports/export endpoint
- backend/app/reports/generator.py — ReportGenerator class
- backend/app/reports/charts.py — matplotlib chart generation → base64
- backend/app/reports/templates/report.html — Jinja2 HTML template
- frontend/src/components/ReportExport.tsx — export button + blob download

## Gotchas — Claude's Known Failure Points
- WeasyPrint REQUIRES system packages in Docker — see errors.md for exact packages
- Content-Disposition header MUST be set or browser opens PDF inline instead of downloading
- Frontend blob URL MUST be revoked: `URL.revokeObjectURL(url)` — memory leak otherwise
- PDF generation is slow (3-5s) — show loading spinner in ReportExport.tsx during export
- NEVER include raw agent_response text in PDF if failure_category = toxic — sanitize first
- Recharts cannot run server-side — always use matplotlib for PDF charts
- matplotlib must use 'Agg' backend in Docker: `matplotlib.use('Agg')` before any import
