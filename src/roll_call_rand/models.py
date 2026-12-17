"""点名系统的核心领域模型（不可变数据对象）。"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, time
from typing import Any


@dataclass(frozen=True)
class TimeSlot:
    """表示每周固定时间段的课程或忙时区间（左闭右开 [start, end)）。

    Attributes:
        weekday: ISO 星期几（1 表示周一，7 表示周日）。
        start: 开始时间。
        end: 结束时间，必须晚于 start。
    """

    weekday: int
    start: time
    end: time

    def __post_init__(self) -> None:
        if not 1 <= self.weekday <= 7:
            raise ValueError(f"weekday 必须在 1~7 之间，当前为: {self.weekday}")
        if self.start >= self.end:
            raise ValueError(f"时间段 start ({self.start}) 必须早于 end ({self.end})")

    def contains(self, dt: datetime) -> bool:
        """判断给定时刻是否落在该时间段内（含开始时刻，不含结束时刻）。"""
        return dt.isoweekday() == self.weekday and self.start <= dt.time() < self.end


@dataclass(frozen=True)
class Member:
    """表示一名可参与点名的社团成员。

    Attributes:
        member_id: 成员唯一标识。
        name: 成员姓名。
        group: 所属分组名称（如“开发组”）。
        activity_score: 活跃度评分（非负有限浮点数，例如 0~100）。
        schedule: 成员的课程/忙时时间段列表。
        past_selections: 历史已被点中的次数（非负整数）。
        last_selected_at: 最近一次被点中的时间，未曾被点中时为 None。
        tags: 自定义标签元组。
    """

    member_id: str
    name: str
    group: str = ""
    activity_score: float = 0.0
    schedule: tuple[TimeSlot, ...] = ()
    past_selections: int = 0
    last_selected_at: datetime | None = None
    tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.member_id.strip():
            raise ValueError("member_id 不能为空")
        if not self.name.strip():
            raise ValueError("name 不能为空")
        if not math.isfinite(self.activity_score) or self.activity_score < 0.0:
            raise ValueError(f"activity_score 必须为非负有限数字，当前为: {self.activity_score}")
        if self.past_selections < 0:
            raise ValueError(f"past_selections 不能为负数，当前为: {self.past_selections}")


@dataclass(frozen=True)
class RollCallContext:
    """单次点名执行时的上下文参数。

    Attributes:
        now: 本次点名发生的时间，供课表、冷却时间等策略判断。
        count: 本次需要抽取的人数（>= 1）。
        seed: 随机种子；传入固定整数可保证结果可复现。
        target_group: 可选的目标分组过滤条件。
        metadata: 预留的只读扩展参数映射。
    """

    now: datetime = field(default_factory=datetime.now)
    count: int = 1
    seed: int | None = None
    target_group: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.count < 1:
            raise ValueError(f"count 必须大于等于 1，当前为: {self.count}")


@dataclass(frozen=True)
class WeightContribution:
    """单一权重策略对某位成员产出的乘数因子及解释。

    Attributes:
        strategy_name: 策略名称。
        factor: 乘法权重系数（>= 0.0；0.0 表示排除，1.0 表示无影响）。
        reason: 面向用户的可读解释说明。
    """

    strategy_name: str
    factor: float
    reason: str = ""

    def __post_init__(self) -> None:
        if not math.isfinite(self.factor) or self.factor < 0.0:
            raise ValueError(f"factor 必须为非负有限数字，当前为: {self.factor}")


@dataclass(frozen=True)
class WeightedCandidate:
    """经过所有策略计算后的候选成员及权重明细。"""

    member: Member
    final_weight: float
    breakdown: tuple[WeightContribution, ...] = ()


@dataclass(frozen=True)
class RollCallResult:
    """一次点名任务的完整输出结果。

    Attributes:
        selected: 本次实际抽中的成员列表（含权重明细）。
        candidates: 所有参与评估的成员及其最终权重明细。
        context: 本次点名使用的上下文。
    """

    selected: tuple[WeightedCandidate, ...]
    candidates: tuple[WeightedCandidate, ...]
    context: RollCallContext
