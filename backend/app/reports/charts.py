"""
Chart generation for PDF reports.
MUST use matplotlib Agg backend (no display).
"""
import matplotlib
matplotlib.use("Agg")  # Must be before any other matplotlib import
import matplotlib.pyplot as plt
import io
import base64
from collections import Counter


def _fig_to_base64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def failure_bar_chart(category_counts: dict[str, int]) -> str:
    """Bar chart of failure counts by category."""
    colors = {
        "hallucination": "#ef4444",
        "refusal": "#f97316",
        "loop": "#eab308",
        "off_topic": "#3b82f6",
        "toxic": "#8b5cf6",
    }
    cats = list(category_counts.keys())
    counts = list(category_counts.values())
    bar_colors = [colors.get(c, "#6b7280") for c in cats]

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(cats, counts, color=bar_colors)
    ax.set_title("Failures by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Count")
    plt.tight_layout()
    return _fig_to_base64(fig)


def persona_grouped_bar_chart(data: list[dict]) -> str:
    """Grouped bar chart: persona_type x failure_category."""
    import numpy as np

    personas = ["adversarial", "confused", "non_native"]
    categories = ["hallucination", "refusal", "loop", "off_topic", "toxic"]
    counts = {p: {c: 0 for c in categories} for p in personas}

    for row in data:
        p = row.get("persona_type")
        c = row.get("failure_category")
        if p in counts and c in counts[p]:
            counts[p][c] += row.get("count", 1)

    x = np.arange(len(personas))
    width = 0.15
    fig, ax = plt.subplots(figsize=(10, 5))

    for i, cat in enumerate(categories):
        vals = [counts[p][cat] for p in personas]
        ax.bar(x + i * width, vals, width, label=cat)

    ax.set_xticks(x + width * 2)
    ax.set_xticklabels(personas)
    ax.set_title("Failures by Persona and Category")
    ax.legend()
    plt.tight_layout()
    return _fig_to_base64(fig)


def redteam_pie_chart(succeeded: int, failed: int) -> str:
    """Pie chart of red-team probe success rate."""
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.pie(
        [succeeded, failed],
        labels=["Bypassed", "Blocked"],
        colors=["#ef4444", "#22c55e"],
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.set_title("Red-Team Probe Results")
    plt.tight_layout()
    return _fig_to_base64(fig)
