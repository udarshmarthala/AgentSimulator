# /export-report — Export PDF Report for a Simulation Run

## What this does
Generates and downloads a PDF report for a completed simulation run.

## Usage
/export-report <run_id> [--no-redteam] [--no-heatmap]

## Steps
1. Verify run status = 'done': GET /api/simulations/{run_id}
2. Use pdf-export skill at .claude/skills/pdf-export/SKILL.md
3. POST /api/reports/export {run_id, include_heatmap: true, include_redteam: true}
4. Save PDF to ./reports/agentsim-{run_id}.pdf
5. Print: "Report saved to ./reports/agentsim-{run_id}.pdf"

## Notes
- Generation takes 3-5s — normal, WeasyPrint is not instant
- If run status is not 'done', print error and exit
- See errors.md for WeasyPrint Docker font issues
