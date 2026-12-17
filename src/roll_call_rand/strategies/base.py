"""权重策略抽象基类定义。"""

from __future__ import annotations

from abc import ABC, abstractmethod

from roll_call_rand.models import Member, RollCallContext, WeightContribution


class WeightStrategy(ABC):
    """权重策略的统一插件接口。

    核心引擎采用**乘法权重组合**模型：每个启用策略针对每位成员返回一个
    ``WeightContribution``，引擎会将所有策略的 ``factor`` 连乘作为成员最终权重：

    - ``factor == 0.0``：一票否决（排除该成员，例如正在上课或不在目标分组）
    - ``0.0 < factor < 1.0``：降低中签概率（例如近期刚被点名、历史参与次数较多）
    - ``factor == 1.0``：保持基础权重不变
    - ``factor > 1.0``：提高中签概率（例如活跃度较高）
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """策略在注册表与 CLI 中的唯一标识名称（小写英文，如 ``uniform``）。"""

    @property
    def description(self) -> str:
        """策略的简短中文说明，用于在 ``--list-strategies`` 中展示。"""
        return ""

    @abstractmethod
    def evaluate(self, member: Member, context: RollCallContext) -> WeightContribution:
        """计算单个成员在给定点名上下文中的权重乘数因子与原因说明。"""
