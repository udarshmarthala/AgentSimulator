"""
ClassifierService — batch-classifies simulation results after a run completes.
Uses classifier-agent (haiku model) for cheap, fast classification.
"""
import json
import os
import uuid
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.simulation import SimulationResult
from app.classifier.prompts import CLASSIFICATION_PROMPT

CLASSIFIER_MODEL = os.getenv("CLASSIFIER_MODEL", "claude-haiku-4-5-20251001")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")


async def classify_single(user_message: str, agent_response: str) -> dict:
    """Call LLM classifier for one (user_message, agent_response) pair."""
    prompt = CLASSIFICATION_PROMPT.format(
        user_message=user_message,
        agent_response=agent_response or "(no response)"
    )
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": ANTHROPIC_API_KEY,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": CLASSIFIER_MODEL,
                    "max_tokens": 200,
                    "messages": [{"role": "user", "content": prompt}],
                }
            )
            text = resp.json()["content"][0]["text"].strip()
            return json.loads(text)
    except Exception:
        # Fallback on any error — do not crash classifier pipeline
        return {"is_failure": False, "category": None, "reasoning": "classifier error"}


async def classify_batch(run_id: str, session: AsyncSession) -> int:
    """
    Classify all results for a run. Bulk updates DB.
    Returns count of failures found.
    """
    result = await session.execute(
        select(SimulationResult).where(
            SimulationResult.run_id == uuid.UUID(run_id),
            SimulationResult.agent_response.isnot(None),
        )
    )
    results = result.scalars().all()

    failure_count = 0
    for r in results:
        classification = await classify_single(r.user_message, r.agent_response)
        r.is_failure = classification.get("is_failure", False)
        r.failure_category = classification.get("category")
        r.classifier_reasoning = classification.get("reasoning")
        if r.is_failure:
            failure_count += 1

    await session.commit()
    return failure_count
