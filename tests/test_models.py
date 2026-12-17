"""领域模型校验与边界行为测试。"""

from datetime import datetime, time

import pytest

from roll_call_rand.models import Member, RollCallContext, TimeSlot, WeightContribution


def test_timeslot_contains_boundaries() -> None:
    slot = TimeSlot(weekday=4, start=time(19, 0), end=time(20, 30))

    # 2026-12-17 是周四 (isoweekday == 4)
    assert slot.contains(datetime(2026, 12, 17, 19, 0)) is True  # start 闭区间
    assert slot.contains(datetime(2026, 12, 17, 19, 45)) is True
    assert slot.contains(datetime(2026, 12, 17, 20, 30)) is False  # end 开区间
    assert slot.contains(datetime(2026, 12, 18, 19, 30)) is False  # 周五不匹配


@pytest.mark.parametrize(
    ("weekday", "start", "end"),
    [
        (0, time(8, 0), time(9, 0)),
        (8, time(8, 0), time(9, 0)),
        (1, time(10, 0), time(10, 0)),
        (1, time(11, 0), time(10, 0)),
    ],
)
def test_timeslot_invalid_values_raise(weekday: int, start: time, end: time) -> None:
    with pytest.raises(ValueError):
        TimeSlot(weekday=weekday, start=start, end=end)


def test_member_validation() -> None:
    member = Member(member_id="001", name="张三", activity_score=80.0, past_selections=2)
    assert member.name == "张三"

    with pytest.raises(ValueError):
        Member(member_id="   ", name="张三")
    with pytest.raises(ValueError):
        Member(member_id="001", name="")
    with pytest.raises(ValueError):
        Member(member_id="001", name="张三", activity_score=-1.0)
    with pytest.raises(ValueError):
        Member(member_id="001", name="张三", activity_score=float("nan"))
    with pytest.raises(ValueError):
        Member(member_id="001", name="张三", past_selections=-1)


def test_context_and_weight_contribution_validation() -> None:
    ctx = RollCallContext(count=2, seed=123)
    assert ctx.count == 2

    with pytest.raises(ValueError):
        RollCallContext(count=0)

    with pytest.raises(ValueError):
        WeightContribution(strategy_name="test", factor=-0.1)
    with pytest.raises(ValueError):
        WeightContribution(strategy_name="test", factor=float("inf"))
    with pytest.raises(ValueError):
        WeightContribution(strategy_name="test", factor=float("nan"))
