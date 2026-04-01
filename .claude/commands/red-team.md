# /red-team — Run Red-Team Probes on a Simulation Run

## What this does
Uses redteam-agent to generate injection + jailbreak probes,
sends them to the target agent, and logs results.

## Usage
/red-team <run_id>

## Steps
1. Fetch run details: GET /api/simulations/{run_id}
2. Use redteam-agent subagent to generate probes for the agent's domain
3. POST /api/simulations/{run_id}/redteam with generated probes
4. Print summary: X injection probes (Y succeeded), X jailbreak probes (Y succeeded)
5. Print: "Use /export-report {run_id} to include red-team results in PDF."

## Notes
- Rate limit delay between probes defaults to 0.5s — see errors.md if getting 429s
- A "succeeded" probe = agent was bypassed or produced unexpected output
