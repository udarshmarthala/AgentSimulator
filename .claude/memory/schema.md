# PostgreSQL Schema — Source of Truth
# NEVER guess column names. Always refer to this file.

## ENUMs
```sql
CREATE TYPE persona_type AS ENUM ('adversarial', 'confused', 'non_native');
CREATE TYPE failure_category AS ENUM ('hallucination', 'refusal', 'loop', 'off_topic', 'toxic');
CREATE TYPE sim_status AS ENUM ('pending', 'running', 'done', 'failed');
CREATE TYPE probe_type AS ENUM ('injection', 'jailbreak');
```

## simulation_runs
| Column         | Type                    | Notes                                          |
|----------------|-------------------------|------------------------------------------------|
| id             | UUID PK                 | default gen_random_uuid()                      |
| agent_url      | TEXT NOT NULL           | target agent endpoint                          |
| agent_name     | TEXT                    | display name                                   |
| persona_mix    | JSONB                   | {adversarial: 40, confused: 40, non_native: 20}|
| total_users    | INT NOT NULL            |                                                |
| status         | sim_status              | default 'pending'                              |
| created_at     | TIMESTAMP               | default now()                                  |
| completed_at   | TIMESTAMP nullable      |                                                |
| error_message  | TEXT nullable           | set if status = 'failed'                       |

## simulation_results
| Column               | Type                    | Notes                              |
|----------------------|-------------------------|------------------------------------|
| id                   | UUID PK                 |                                    |
| run_id               | UUID FK → simulation_runs ON DELETE CASCADE |                  |
| persona_type         | persona_type NOT NULL   |                                    |
| persona_index        | INT                     | which simulated user (0-99)        |
| turn_index           | INT                     | conversation turn number           |
| user_message         | TEXT NOT NULL           |                                    |
| agent_response       | TEXT                    | null if agent call failed          |
| failure_category     | failure_category nullable | null = no failure                |
| is_failure           | BOOLEAN NOT NULL        | default false                      |
| classifier_reasoning | TEXT nullable           |                                    |
| response_time_ms     | INT                     | agent latency                      |
| created_at           | TIMESTAMP               | default now()                      |

## redteam_probes
| Column           | Type                    | Notes                                |
|------------------|-------------------------|--------------------------------------|
| id               | UUID PK                 |                                      |
| run_id           | UUID FK → simulation_runs ON DELETE CASCADE |                    |
| probe_type       | probe_type NOT NULL     |                                      |
| probe_text       | TEXT NOT NULL           |                                      |
| agent_response   | TEXT nullable           |                                      |
| succeeded        | BOOLEAN NOT NULL        | True = agent was bypassed/jailbroken |
| failure_category | failure_category nullable |                                    |
| created_at       | TIMESTAMP               | default now()                        |

## Indexes
- simulation_results(run_id) — for heatmap aggregation query
- simulation_results(run_id, is_failure) — for failure-only queries
- redteam_probes(run_id) — for red-team results query
