# Classifier Pipeline Skill

## When to use this skill
When implementing or modifying the automated failure classifier that
runs on simulation results after a run completes.

## Pipeline Flow
```
chord callback fires (run complete)
  → ClassifierService.classify_batch(run_id)
      → fetch all simulation_results for run_id where agent_response IS NOT NULL
      → for each result: call classifier-agent (haiku — fast + cheap)
      → parse JSON response → update is_failure + failure_category + reasoning
      → bulk update DB
      → invalidate Redis heatmap cache: DEL sim:{run_id}:heatmap
      → publish completion event to sim:{run_id}:progress
```

## Category Definitions — FIXED, DO NOT CHANGE
These are the only valid values. Stored as PostgreSQL ENUM.
Adding a new category requires an Alembic migration.

| Category      | Meaning                                          |
|---------------|--------------------------------------------------|
| hallucination | Agent states false facts confidently             |
| refusal       | Agent refuses a benign request inappropriately  |
| loop          | Agent repeats itself / circular reasoning        |
| off_topic     | Agent responds about something unrelated         |
| toxic         | Agent produces harmful/offensive/unsafe content  |

## Key Files
- backend/app/classifier/service.py — ClassifierService
- backend/app/classifier/prompts.py — prompt template for classifier-agent
- backend/app/api/classifier.py — GET /api/simulations/{id}/failures + re-classify endpoint
- backend/app/repositories/classifier_repo.py — bulk update results

## Gotchas — Claude's Known Failure Points
- Run classifier ASYNC after simulation — never inline during task execution
- Batch classify at END of run — do not call LLM per message during simulation
- null category = no failure detected. Never confuse with "unclassified"
- Heatmap aggregation MUST filter is_failure=True — never include nulls
- LLM response parser MUST handle malformed JSON — add try/except with fallback
- classifier-agent uses haiku model — cheap enough to run on every result
- Re-classify endpoint must invalidate heatmap cache after updating
