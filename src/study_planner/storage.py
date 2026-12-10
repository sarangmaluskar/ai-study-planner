"""Load and validate planner input from JSON."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import List, Tuple

from .models import Availability, PlannerError, Subject

WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def parse_input(data: dict) -> Tuple[List[Subject], Availability]:
    try:
        subjects = [
            Subject(
                name=str(item["name"]),
                exam_date=date.fromisoformat(item["exam_date"]),
                difficulty=int(item.get("difficulty", 3)),
                hours_needed=float(item.get("hours_needed", 10)),
                priority=int(item.get("priority", 3)),
            )
            for item in data["subjects"]
        ]
        raw = data.get("availability", {})
        unknown = set(raw) - set(WEEKDAYS)
        if unknown:
            raise PlannerError(f"Unknown weekday keys: {sorted(unknown)}")
        hours = {i: float(raw.get(name, 0)) for i, name in enumerate(WEEKDAYS)}
        availability = Availability(
            hours_by_weekday=hours,
            max_session_hours=float(data.get("max_session_hours", 1.5)),
        )
    except KeyError as exc:
        raise PlannerError(f"Missing required field: {exc}") from exc
    except (TypeError, ValueError) as exc:
        if isinstance(exc, PlannerError):
            raise
        raise PlannerError(f"Invalid input: {exc}") from exc
    return subjects, availability


def load_input(path: Path) -> Tuple[List[Subject], Availability]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise PlannerError(f"File not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise PlannerError(f"Invalid JSON in {path}: {exc}") from exc
    return parse_input(data)
