"""Greedy, deterministic scheduling engine.

Each day's capacity is filled in blocks. For every block we pick the subject
with the highest score:

    score = (hours_remaining / days_until_exam) * (1 + 0.1*difficulty + 0.1*priority)

i.e. subjects needing the most hours per remaining day, weighted by difficulty
and importance. A small penalty discourages back-to-back blocks of the same
subject so days stay varied. Studying never happens on or after exam day.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Dict, List, Sequence

from .models import Availability, Plan, PlannerError, Session, Subject

EPS = 1e-9
MIN_BLOCK_HOURS = 0.25
REPEAT_PENALTY = 0.7


def _score(subject: Subject, day: date, remaining: float, repeated: bool) -> float:
    days_left = max((subject.exam_date - day).days, 1)
    weight = 1 + 0.1 * subject.difficulty + 0.1 * subject.priority
    score = (remaining / days_left) * weight
    return score * REPEAT_PENALTY if repeated else score


def build_plan(
    subjects: Sequence[Subject],
    availability: Availability,
    start: date,
) -> Plan:
    """Build a study plan starting on ``start`` (inclusive)."""
    if not subjects:
        raise PlannerError("At least one subject is required.")
    names = [s.name for s in subjects]
    if len(set(names)) != len(names):
        raise PlannerError("Subject names must be unique.")

    ordered = sorted(subjects, key=lambda s: s.name)  # deterministic tie-breaks
    remaining: Dict[str, float] = {s.name: float(s.hours_needed) for s in ordered}
    sessions: List[Session] = []

    day = start
    last_exam = max(s.exam_date for s in ordered)
    while day < last_exam:
        capacity = availability.hours_on(day)
        previous = None
        while capacity >= MIN_BLOCK_HOURS - EPS:
            candidates = [
                s for s in ordered if remaining[s.name] > EPS and day < s.exam_date
            ]
            if not candidates:
                break
            best = max(
                candidates,
                key=lambda s: _score(s, day, remaining[s.name], previous == s.name),
            )
            block = min(availability.max_session_hours, remaining[best.name], capacity)
            remaining[best.name] -= block
            capacity -= block
            previous = best.name

            if sessions and sessions[-1].day == day and sessions[-1].subject == best.name:
                last = sessions.pop()
                sessions.append(Session(day, best.name, round(last.hours + block, 2)))
            else:
                sessions.append(Session(day, best.name, round(block, 2)))
        day += timedelta(days=1)

    unscheduled = {k: round(v, 2) for k, v in remaining.items() if v > 0.01}
    return Plan(sessions=sessions, unscheduled=unscheduled)
