"""Study coaching advice.

Uses the Anthropic API when the optional ``anthropic`` package and an
``ANTHROPIC_API_KEY`` are available; otherwise falls back to local heuristics,
so the tool always works offline.
"""

from __future__ import annotations

import os
from datetime import date
from typing import List, Sequence

from .models import Plan, Subject

DEFAULT_MODEL = "claude-sonnet-5-5"


def heuristic_advice(plan: Plan, subjects: Sequence[Subject], today: date) -> str:
    tips: List[str] = []
    if plan.unscheduled:
        short = ", ".join(f"{n} ({h:g} h)" for n, h in plan.unscheduled.items())
        tips.append(
            f"You are short on time for: {short}. Add study hours, move an exam "
            "buffer, or lower the target hours for lower-priority subjects."
        )
    hardest = max(subjects, key=lambda s: (s.difficulty, s.priority))
    tips.append(
        f"Start your sessions with {hardest.name} while your focus is highest."
    )
    nearest = min(subjects, key=lambda s: s.exam_date)
    tips.append(
        f"{nearest.name} is your nearest exam ({(nearest.exam_date - today).days} "
        "days away): finish new material early and reserve the last days for "
        "past papers."
    )
    tips.append(
        "Use active recall (self-quizzing) and spaced review rather than rereading."
    )
    return "\n".join(f"- {t}" for t in tips)


def _prompt(plan: Plan, subjects: Sequence[Subject], today: date) -> str:
    subject_lines = "\n".join(
        f"- {s.name}: exam {s.exam_date}, difficulty {s.difficulty}/5, "
        f"priority {s.priority}/5, {s.hours_needed:g} h needed"
        for s in subjects
    )
    return (
        f"Today is {today}. A student has this study plan.\n\n"
        f"Subjects:\n{subject_lines}\n\n"
        f"Scheduled hours: {plan.hours_by_subject()}\n"
        f"Unscheduled (shortfall) hours: {plan.unscheduled or 'none'}\n\n"
        "Give 4-6 concise, specific coaching tips: risks in this plan, how to "
        "study each subject effectively, and how to use the final days. "
        "Use a short bullet list."
    )


def advise(
    plan: Plan,
    subjects: Sequence[Subject],
    today: date,
    offline: bool = False,
) -> str:
    """Return coaching advice, preferring the AI model when available."""
    if offline or not os.environ.get("ANTHROPIC_API_KEY"):
        return heuristic_advice(plan, subjects, today)
    try:
        import anthropic

        client = anthropic.Anthropic()
        response = client.messages.create(
            model=os.environ.get("STUDY_PLANNER_MODEL", DEFAULT_MODEL),
            max_tokens=600,
            messages=[{"role": "user", "content": _prompt(plan, subjects, today)}],
        )
        text = "".join(b.text for b in response.content if b.type == "text").strip()
        return text or heuristic_advice(plan, subjects, today)
    except Exception:  # network, auth, missing package: never break the planner
        return heuristic_advice(plan, subjects, today)
