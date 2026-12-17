"""均等权重基准策略实现（参考实现）。"""

from __future__ import annotations

from roll_call_rand.models import Member, RollCallContext, WeightContribution
from roll_call_rand.strategies.base import WeightStrategy


class UniformStrategy(WeightStrategy):
    """均等权重基准策略，为所有成员分配相同的 1.0 权重系数。"""

    @property
    def name(self) -> str:
        return "uniform"

    @property
    def description(self) -> str:
        return "均等权重基准策略（所有成员权重系数为 1.0）"

    def evaluate(self, member: Member, context: RollCallContext) -> WeightContribution:
        """对任意成员固定返回 factor=1.0 的贡献。"""
        return WeightContribution(
            strategy_name=self.name,
            factor=1.0,
            reason="基础均等权重",
        )
