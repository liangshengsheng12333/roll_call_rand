"""核心点名引擎与加权无放回抽样算法测试。"""

from collections import Counter

import pytest

from roll_call_rand.engine import RollCallEngine
from roll_call_rand.exceptions import InsufficientCandidatesError, NoEligibleCandidateError
from roll_call_rand.models import Member, RollCallContext, WeightContribution
from roll_call_rand.strategies import WeightStrategy


class _ScoreFactorStrategy(WeightStrategy):
    """仅用于引擎测试的内联策略：直接把 activity_score 作为权重系数。"""

    @property
    def name(self) -> str:
        return "score_factor"

    def evaluate(self, member: Member, context: RollCallContext) -> WeightContribution:
        return WeightContribution(
            strategy_name=self.name,
            factor=member.activity_score,
            reason=f"score={member.activity_score}",
        )


class _HalfEvenIdStrategy(WeightStrategy):
    """仅用于引擎测试的第二个策略：对偶数结尾 ID 的成员减半权重。"""

    @property
    def name(self) -> str:
        return "half_even"

    def evaluate(self, member: Member, context: RollCallContext) -> WeightContribution:
        is_even = int(member.member_id) % 2 == 0
        factor = 0.5 if is_even else 1.0
        return WeightContribution(strategy_name=self.name, factor=factor)


def _make_members() -> list[Member]:
    return [
        Member(member_id="1", name="甲", activity_score=9.0),
        Member(member_id="2", name="乙", activity_score=1.0),
        Member(member_id="3", name="丙", activity_score=0.0),
    ]


def test_engine_reproducible_with_seed() -> None:
    members = [Member(member_id=str(i), name=f"成员{i}") for i in range(1, 6)]
    engine = RollCallEngine()

    res_a = engine.draw(members, RollCallContext(count=3, seed=2026))
    res_b = engine.draw(members, RollCallContext(count=3, seed=2026))

    ids_a = [item.member.member_id for item in res_a.selected]
    ids_b = [item.member.member_id for item in res_b.selected]
    assert ids_a == ids_b
    assert len(set(ids_a)) == 3  # 无放回抽样不能重复


def test_engine_respects_weights_and_zero_exclusion() -> None:
    members = _make_members()
    engine = RollCallEngine(strategies=[_ScoreFactorStrategy()])

    counts: Counter[str] = Counter()
    for seed in range(1000):
        result = engine.draw(members, RollCallContext(count=1, seed=seed))
        counts[result.selected[0].member.member_id] += 1

    # 丙权重为 0，绝不能被抽中
    assert counts["3"] == 0
    # 甲:乙 权重为 9:1，1000 次抽样甲应明显多于乙
    assert counts["1"] > 800
    assert counts["2"] < 200


def test_engine_multiplicative_composition_and_breakdown() -> None:
    members = [
        Member(member_id="1", name="甲", activity_score=4.0),
        Member(member_id="2", name="乙", activity_score=4.0),
    ]
    engine = RollCallEngine(strategies=[_ScoreFactorStrategy(), _HalfEvenIdStrategy()])
    result = engine.draw(members, RollCallContext(count=1, seed=7))

    by_id = {c.member.member_id: c for c in result.candidates}
    assert by_id["1"].final_weight == pytest.approx(4.0)
    assert by_id["2"].final_weight == pytest.approx(2.0)
    assert [b.strategy_name for b in by_id["2"].breakdown] == ["score_factor", "half_even"]


def test_engine_raises_when_no_or_insufficient_candidates() -> None:
    engine = RollCallEngine(strategies=[_ScoreFactorStrategy()])

    with pytest.raises(NoEligibleCandidateError):
        engine.draw([Member(member_id="1", name="零权重", activity_score=0.0)])

    with pytest.raises(InsufficientCandidatesError):
        engine.draw(_make_members(), RollCallContext(count=3))
