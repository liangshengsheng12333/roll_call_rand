"""JsonMemberRepository 读写与异常测试。"""

from datetime import datetime, time
from pathlib import Path

import pytest

from roll_call_rand.exceptions import RosterLoadError
from roll_call_rand.models import Member, TimeSlot
from roll_call_rand.storage import JsonMemberRepository


def test_json_repo_save_and_load_roundtrip(tmp_path: Path) -> None:
    roster_file = tmp_path / "roster.json"
    repo = JsonMemberRepository(roster_file)
    original = [
        Member(
            member_id="2026001",
            name="林小满",
            group="开发组",
            activity_score=92.5,
            schedule=(TimeSlot(weekday=1, start=time(8, 0), end=time(9, 40)),),
            past_selections=2,
            last_selected_at=datetime(2026, 12, 1, 19, 30, 0),
            tags=("Python", "后端"),
        ),
        Member(member_id="2026002", name="周雨桐"),
    ]

    repo.save_members(original)
    loaded = repo.load_members()

    assert loaded == original


def test_load_sample_roster() -> None:
    sample_path = Path(__file__).resolve().parents[1] / "data" / "sample_roster.json"
    repo = JsonMemberRepository(sample_path)
    members = repo.load_members()

    assert len(members) == 8
    assert members[0].name == "林小满"
    assert len(members[0].schedule) == 2


def test_json_repo_error_handling(tmp_path: Path) -> None:
    missing = JsonMemberRepository(tmp_path / "not_found.json")
    with pytest.raises(RosterLoadError):
        missing.load_members()

    broken_file = tmp_path / "broken.json"
    broken_file.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(RosterLoadError):
        JsonMemberRepository(broken_file).load_members()
