"""点名核心引擎与无放回加权随机抽样算法。"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence

from roll_call_rand.exceptions import InsufficientCandidatesError, NoEligibleCandidateError
from roll_call_rand.models import (
    Member,
    RollCallContext,
    RollCallResult,
    WeightContribution,
    WeightedCandidate,
)
from roll_call_rand.strategies.base import WeightStrategy
from roll_call_rand.strategies.uniform import UniformStrategy


def weighted_sample_without_replacement(
    candidates: Sequence[WeightedCandidate],
    count: int,
    rng: random.Random,
) -> list[WeightedCandidate]:
    """按候选人的 ``final_weight`` 执行无放回加权随机抽样。

    说明：Python 标准库 ``random.choices`` 是有放回抽样，可能重复抽到同一人。
    这里使用“逐轮累计权重 + 线性扫描”实现精确的无放回加权抽样，确保每位成员被抽中的
    概率与其剩余权重占比严格一致。

    Args:
        candidates: 已计算完最终权重的候选列表。
        count: 需要抽取的人数（必须 >= 1）。
        rng: 随机数生成器实例（传入固定 seed 的实例可复现结果）。

    Returns:
        被抽中的 ``WeightedCandidate`` 列表（顺序即抽取顺序）。
    """
    if count < 1:
        raise ValueError(f"count 必须大于等于 1，当前为: {count}")

    pool = [candidate for candidate in candidates if candidate.final_weight > 0.0]
    if not pool:
        raise NoEligibleCandidateError("没有权重为正的候选成员可供抽取")
    if count > len(pool):
        raise InsufficientCandidatesError(
            f"有效候选成员仅有 {len(pool)} 名，无法抽取 {count} 名"
        )

    selected: list[WeightedCandidate] = []
    for _ in range(count):
        total_weight = sum(item.final_weight for item in pool)
        threshold = rng.uniform(0.0, total_weight)

        cumulative = 0.0
        chosen_index = len(pool) - 1
        for idx, item in enumerate(pool):
            cumulative += item.final_weight
            if cumulative >= threshold:
                chosen_index = idx
                break

        selected.append(pool.pop(chosen_index))

    return selected


class RollCallEngine:
    """串联权重策略链并执行加权点名的核心引擎。"""

    def __init__(self, strategies: Sequence[WeightStrategy] | None = None) -> None:
        """初始化点名引擎。

        Args:
            strategies: 启用的权重策略列表；未传入时默认使用 ``UniformStrategy``。
        """
        if strategies is None:
            self._strategies: tuple[WeightStrategy, ...] = (UniformStrategy(),)
        else:
            self._strategies = tuple(strategies)

    @property
    def strategies(self) -> tuple[WeightStrategy, ...]:
        """当前引擎加载的权重策略序列。"""
        return self._strategies

    def evaluate_weights(
        self,
        members: Sequence[Member],
        context: RollCallContext,
    ) -> list[WeightedCandidate]:
        """使用所有启用策略评估每位成员的最终权重与构成明细。"""
        evaluated: list[WeightedCandidate] = []
        for member in members:
            final_weight = 1.0
            breakdown: list[WeightContribution] = []
            for strategy in self._strategies:
                contribution = strategy.evaluate(member, context)
                if not math.isfinite(contribution.factor) or contribution.factor < 0.0:
                    raise ValueError(
                        f"策略 '{strategy.name}' 返回了非法权重系数: {contribution.factor}"
                    )
                final_weight *= contribution.factor
                breakdown.append(contribution)
            evaluated.append(
                WeightedCandidate(
                    member=member,
                    final_weight=final_weight,
                    breakdown=tuple(breakdown),
                )
            )
        return evaluated

    def draw(
        self,
        members: Sequence[Member],
        context: RollCallContext | None = None,
    ) -> RollCallResult:
        """执行一次完整的点名流程并返回包含选中名单与权重明细的结果对象。"""
        active_context = context if context is not None else RollCallContext()
        candidates = self.evaluate_weights(members, active_context)
        rng = random.Random(active_context.seed)
        selected = weighted_sample_without_replacement(candidates, active_context.count, rng)
        return RollCallResult(
            selected=tuple(selected),
            candidates=tuple(candidates),
            context=active_context,
        )
