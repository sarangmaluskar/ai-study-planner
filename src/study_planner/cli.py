"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path
from typing import List, Optional

from . import __version__
from .ai import advise
from .exporters import to_ics, to_json, to_markdown
from .models import PlannerError
from .scheduler import build_plan
from .storage import load_input


SAMPLE_JSON = """{
  "subjects": [
    {"name": "Mathematics", "exam_date": "2027-01-12", "difficulty": 5, "hours_needed": 20, "priority": 5},
    {"name": "Physics", "exam_date": "2027-01-15", "difficulty": 4, "hours_needed": 16, "priority": 4},
    {"name": "History", "exam_date": "2027-01-20", "difficulty": 2, "hours_needed": 8, "priority": 2}
  ],
  "availability": {"mon": 2, "tue": 2, "wed": 2, "thu": 2, "fri": 1.5, "sat": 3, "sun": 3},
  "max_session_hours": 1.5
}
"""


def _parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid date '{value}', use YYYY-MM-DD.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="study-planner", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="write a sample input file")
    init.add_argument("path", type=Path, nargs="?", default=Path("study.json"))

    plan = sub.add_parser("plan", help="generate a study plan")
    plan.add_argument("input", type=Path)
    plan.add_argument("--start", type=_parse_date, default=None)
    plan.add_argument("--format", choices=["markdown", "json", "ics"], default="markdown")
    plan.add_argument("-o", "--output", type=Path, default=None)

    adv = sub.add_parser("advise", help="plan plus AI coaching tips")
    adv.add_argument("input", type=Path)
    adv.add_argument("--start", type=_parse_date, default=None)
    adv.add_argument("--offline", action="store_true", help="skip the AI model")
    return parser


def _run(args: argparse.Namespace) -> int:
    if args.command == "init":
        if args.path.exists():
            raise PlannerError(f"{args.path} already exists; refusing to overwrite.")
        args.path.write_text(SAMPLE_JSON, encoding="utf-8")
        print(f"Wrote {args.path}")
        return 0

    subjects, availability = load_input(args.input)
    start = args.start or date.today()
    plan = build_plan(subjects, availability, start)

    if args.command == "plan":
        render = {"markdown": to_markdown, "json": to_json, "ics": to_ics}[args.format]
        text = render(plan)
        if args.output:
            args.output.write_text(text, encoding="utf-8", newline="")
            print(f"Wrote {args.output}")
        else:
            sys.stdout.write(text)
    else:
        sys.stdout.write(to_markdown(plan))
        print("## Coaching advice")
        print(advise(plan, subjects, start, offline=args.offline))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return _run(args)
    except PlannerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
