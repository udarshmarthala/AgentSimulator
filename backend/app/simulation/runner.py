"""
Orchestrates parallel simulation using Celery chord.
"""
from celery import chord
from app.simulation.tasks import simulate_persona_task, aggregate_results_callback
from app.models.enums import PersonaType


def build_persona_list(total_users: int, persona_mix: dict) -> list[tuple[int, str]]:
    """Build list of (index, persona_type) based on mix percentages."""
    personas = []
    counts = {
        PersonaType.adversarial: int(total_users * persona_mix.get("adversarial", 33) / 100),
        PersonaType.confused: int(total_users * persona_mix.get("confused", 33) / 100),
        PersonaType.non_native: int(total_users * persona_mix.get("non_native", 34) / 100),
    }
    # Adjust for rounding
    total_assigned = sum(counts.values())
    if total_assigned < total_users:
        counts[PersonaType.adversarial] += total_users - total_assigned

    idx = 0
    for persona_type, count in counts.items():
        for _ in range(count):
            personas.append((idx, persona_type.value))
            idx += 1
    return personas


def orchestrate_simulation(run_id: str, agent_url: str, total_users: int, persona_mix: dict):
    """Launch Celery chord of parallel persona tasks."""
    personas = build_persona_list(total_users, persona_mix)
    tasks = [
        simulate_persona_task.s(run_id, idx, persona_type, agent_url)
        for idx, persona_type in personas
    ]
    chord(tasks)(aggregate_results_callback.s(run_id))
