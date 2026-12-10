# AI Study Planner

A deadline-aware study scheduler with optional AI coaching. Give it your exams,
how hard each subject is and how many hours you can study per weekday; it builds
a day-by-day plan, flags any shortfall, and exports to Markdown, JSON or a
calendar file (`.ics`).

## Features

- **Deterministic scheduling engine** weighting urgency, difficulty and priority
- **Shortfall detection**: tells you which subjects don't fit in your available time
- **Exports**: Markdown, JSON, iCalendar
- **AI coaching** via the Anthropic API (optional); falls back to local heuristics offline
- Zero runtime dependencies, typed, tested

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"      # add ",ai" for AI coaching: pip install -e ".[dev,ai]"
```

## Usage

```bash
study-planner init study.json                       # write a sample input file
study-planner plan study.json                       # Markdown plan from today
study-planner plan study.json --format ics -o plan.ics
study-planner advise study.json                     # plan + coaching tips
study-planner advise study.json --offline           # no API call
```

For AI tips set `ANTHROPIC_API_KEY` (optionally `STUDY_PLANNER_MODEL`).

## Input format

```json
{
  "subjects": [
    {"name": "Mathematics", "exam_date": "2027-01-12",
     "difficulty": 5, "hours_needed": 20, "priority": 5}
  ],
  "availability": {"mon": 2, "tue": 2, "sat": 3},
  "max_session_hours": 1.5
}
```

## How scheduling works

For each day, available hours are filled in blocks (up to `max_session_hours`).
Each block goes to the subject with the highest

`score = (hours_remaining / days_until_exam) × (1 + 0.1·difficulty + 0.1·priority)`

with a penalty for repeating the same subject back-to-back. Nothing is scheduled
on or after a subject's exam day.

## Project layout

```
src/study_planner/
  models.py      domain dataclasses + validation
  scheduler.py   scheduling engine
  storage.py     JSON loading and validation
  exporters.py   markdown / json / ics output
  ai.py          AI advice with offline fallback
  cli.py         argparse CLI
tests/           pytest suite
examples/        sample input
```

## Development

```bash
pytest
```
