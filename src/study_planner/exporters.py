"""Render a Plan as Markdown, JSON or iCalendar."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from .models import Plan


def to_markdown(plan: Plan) -> str:
    lines = ["# Study Plan", "", f"Total scheduled: **{plan.total_hours} h**", ""]
    for day, sessions in plan.by_day().items():
        lines.append(f"## {day:%a %d %b %Y}")
        lines.extend(f"- {s.subject}: {s.hours:g} h" for s in sessions)
        lines.append("")
    if plan.unscheduled:
        lines.append("## Not enough time for")
        lines.extend(f"- {name}: {h:g} h short" for name, h in plan.unscheduled.items())
        lines.append("")
    lines.append("## Totals by subject")
    lines.extend(f"- {n}: {h:g} h" for n, h in sorted(plan.hours_by_subject().items()))
    return "\n".join(lines) + "\n"


def to_json(plan: Plan) -> str:
    return json.dumps(
        {
            "total_hours": plan.total_hours,
            "sessions": [
                {"date": s.day.isoformat(), "subject": s.subject, "hours": s.hours}
                for s in plan.sessions
            ],
            "unscheduled": plan.unscheduled,
        },
        indent=2,
    )


def to_ics(plan: Plan, daily_start_hour: int = 18) -> str:
    """Lay each day's sessions back-to-back starting at ``daily_start_hour``."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AI Study Planner//EN"]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for day, sessions in plan.by_day().items():
        cursor = datetime(day.year, day.month, day.day, daily_start_hour)
        for i, s in enumerate(sessions):
            end = cursor + timedelta(hours=s.hours)
            lines += [
                "BEGIN:VEVENT",
                f"UID:{day.isoformat()}-{i}-{s.subject.replace(' ', '_')}@study-planner",
                f"DTSTAMP:{stamp}",
                f"DTSTART:{cursor:%Y%m%dT%H%M%S}",
                f"DTEND:{end:%Y%m%dT%H%M%S}",
                f"SUMMARY:Study: {s.subject}",
                "END:VEVENT",
            ]
            cursor = end
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
