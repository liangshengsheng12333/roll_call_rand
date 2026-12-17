"""UniformStrategy 与 StrategyRegistry 单元测试。"""

import pytest

from roll_call_rand.exceptions import UnknownStrategyError
from roll_call_rand.models import Member, RollCallContext
from roll_call_rand.strategies import (
    StrategyRegistry,
    UniformStrategy,
    build_default_registry,
)


def test_uniform_strategy_returns_factor_one() -> None:
    strategy = UniformStrategy()
    member = Member(member_id="001", name="测试成员", activity_score=99.0, past_selections=10)
    context = RollCallContext()

    contribution = strategy.evaluate(member, context)

    assert strategy.name == "uniform"
    assert contribution.strategy_name == "uniform"
    assert contribution.factor == 1.0
    assert contribution.reason


def test_registry_registration_and_lookup() -> None:
    registry = build_default_registry()
    strategies = registry.list_strategies()
    assert any(name == "uniform" for name, _ in strategies)

    created = registry.create("uniform")
    assert isinstance(created, UniformStrategy)

    many = registry.create_many(["uniform"])
    assert len(many) == 1


def test_registry_duplicate_and_unknown_errors() -> None:
    registry = StrategyRegistry()
    registry.register("uniform", UniformStrategy)

    with pytest.raises(ValueError):
        registry.register("uniform", UniformStrategy)

    with pytest.raises(UnknownStrategyError):
        registry.create("missing_strategy")
