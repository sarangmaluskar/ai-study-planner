"""AI Study Planner: deadline-aware scheduling with optional AI coaching."""

from .models import Availability, Plan, PlannerError, Session, Subject
from .scheduler import build_plan

__all__ = ["Availability", "Plan", "PlannerError", "Session", "Subject", "build_plan"]
__version__ = "0.1.0"
