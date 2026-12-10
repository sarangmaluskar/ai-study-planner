from datetime import date

import pytest

from study_planner import Availability, PlannerError, Subject, build_plan

START = date(2027, 1, 4)  # Monday
AVAIL = Availability({i: 2.0 for i in range(7)}, max_session_hours=1.0)


def subj(name, exam, hours=6, difficulty=3, priority=3):
    return Subject(name, exam, difficulty, hours, priority)


def test_never_schedules_on_or_after_exam_day():
    exam = date(2027, 1, 8)
    plan = build_plan([subj("A", exam)], AVAIL, START)
    assert plan.sessions and all(s.day < exam for s in plan.sessions)


def test_respects_daily_capacity():
    plan = build_plan([subj("A", date(2027, 1, 20), 30)], AVAIL, START)
    for day, sessions in plan.by_day().items():
        assert sum(s.hours for s in sessions) <= 2.0 + 1e-9


def test_completes_when_time_is_sufficient():
    plan = build_plan([subj("A", date(2027, 1, 20), 6)], AVAIL, START)
    assert plan.unscheduled == {}
    assert plan.hours_by_subject()["A"] == pytest.approx(6)


def test_reports_shortfall():
    plan = build_plan([subj("A", date(2027, 1, 6), 10)], AVAIL, START)
    assert plan.unscheduled["A"] == pytest.approx(6)  # 2 days * 2 h = 4 h done


def test_is_deterministic():
    subjects = [subj("A", date(2027, 1, 15)), subj("B", date(2027, 1, 15))]
    assert build_plan(subjects, AVAIL, START).sessions == build_plan(subjects, AVAIL, START).sessions


def test_sooner_harder_exam_gets_early_attention():
    subjects = [
        subj("Soon", date(2027, 1, 9), 8, difficulty=5, priority=5),
        subj("Later", date(2027, 1, 30), 8, difficulty=1, priority=1),
    ]
    plan = build_plan(subjects, AVAIL, START)
    assert plan.by_day()[START][0].subject == "Soon"


def test_validation():
    with pytest.raises(PlannerError):
        build_plan([], AVAIL, START)
    with pytest.raises(PlannerError):
        build_plan([subj("A", date(2027, 2, 1)), subj("A", date(2027, 2, 2))], AVAIL, START)
    with pytest.raises(PlannerError):
        Subject("A", date(2027, 2, 1), difficulty=9)
