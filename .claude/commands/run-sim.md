# /run-sim — Start a Simulation Run

## What this does
Validates config, starts a simulation run against a target agent,
and streams live progress to terminal.

## Usage
/run-sim --agent-url <url> --users <count> --persona-mix <json>

## Steps
1. Use backend-dev subagent to verify the agent URL is reachable (HEAD request)
2. POST /api/simulations with config
3. Poll GET /api/simulations/{id}/stream and print progress
4. On completion: print summary — total users, failure count, top failure category
5. Print: "Run complete. Use /red-team {id} to probe or /export-report {id} to export."

## Example
/run-sim --agent-url http://localhost:8001/chat --users 50 --persona-mix '{"adversarial":40,"confused":40,"non_native":20}'
