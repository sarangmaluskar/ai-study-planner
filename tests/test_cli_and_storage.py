import json

import pytest

from study_planner.cli import main
from study_planner.models import PlannerError
from study_planner.storage import load_input


def test_load_sample(tmp_path):
    path = tmp_path / "s.json"
    assert main(["init", str(path)]) == 0
    subjects, availability = load_input(path)
    assert len(subjects) == 3
    assert availability.hours_by_weekday[5] == 3


def test_init_refuses_overwrite(tmp_path, capsys):
    path = tmp_path / "s.json"
    path.write_text("{}")
    assert main(["init", str(path)]) == 2


def test_bad_input(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"subjects": [{"name": "X"}]}))
    with pytest.raises(PlannerError):
        load_input(path)


@pytest.mark.parametrize("fmt,marker", [("markdown", "# Study Plan"), ("json", '"sessions"'), ("ics", "BEGIN:VCALENDAR")])
def test_plan_formats(tmp_path, capsys, fmt, marker):
    path = tmp_path / "s.json"
    main(["init", str(path)])
    assert main(["plan", str(path), "--start", "2027-01-04", "--format", fmt]) == 0
    assert marker in capsys.readouterr().out


def test_advise_offline(tmp_path, capsys):
    path = tmp_path / "s.json"
    main(["init", str(path)])
    assert main(["advise", str(path), "--start", "2027-01-04", "--offline"]) == 0
    assert "Coaching advice" in capsys.readouterr().out
