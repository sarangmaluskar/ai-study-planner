"""Domain models. Pure data + validation, no I/O."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List


class PlannerError(ValueError):
    """Raised for invalid input or configuration."""


@dataclass(frozen=True)
class Subject:
    name: str
    exam_date: date
    difficulty: int = 3      # 1 (easy) .. 5 (hard)
    hours_needed: float = 10.0
    priority: int = 3        # 1 (low) .. 5 (high)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise PlannerError("Subject name must not be empty.")
        if not 1 <= self.difficulty <= 5:
            raise PlannerError(f"{self.name}: difficulty must be 1-5.")
        if not 1 <= self.priority <= 5:
            raise PlannerError(f"{self.name}: priority must be 1-5.")
        if self.hours_needed <= 0:
            raise PlannerError(f"{self.name}: hours_needed must be positive.")


@dataclass(frozen=True)
class Availability:
    """Study hours available per weekday (0 = Monday ... 6 = Sunday)."""

    hours_by_weekday: Dict[int, float]
    max_session_hours: float = 1.5

    def __post_init__(self) -> None:
        if self.max_session_hours <= 0:
            raise PlannerError("max_session_hours must be positive.")
        for day, hours in self.hours_by_weekday.items():
            if day not in range(7) or hours < 0 or hours > 16:
                raise PlannerError(f"Invalid availability entry: {day}={hours}")

    def hours_on(self, day: date) -> float:
        return self.hours_by_weekday.get(day.weekday(), 0.0)


@dataclass(frozen=True)
class Session:
    day: date
    subject: str
    hours: float


@dataclass
class Plan:
    sessions: List[Session] = field(default_factory=list)
    unscheduled: Dict[str, float] = field(default_factory=dict)

    def by_day(self) -> Dict[date, List[Session]]:
        grouped: Dict[date, List[Session]] = defaultdict(list)
        for s in self.sessions:
            grouped[s.day].append(s)
        return dict(sorted(grouped.items()))

    def hours_by_subject(self) -> Dict[str, float]:
        totals: Dict[str, float] = defaultdict(float)
        for s in self.sessions:
            totals[s.subject] += s.hours
        return {k: round(v, 2) for k, v in totals.items()}

    @property
    def total_hours(self) -> float:
        return round(sum(s.hours for s in self.sessions), 2)
