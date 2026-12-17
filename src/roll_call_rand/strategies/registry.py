"""权重策略注册表，用于按名称发现与实例化策略插件。"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from roll_call_rand.exceptions import UnknownStrategyError
from roll_call_rand.strategies.base import WeightStrategy
from roll_call_rand.strategies.uniform import UniformStrategy

StrategyFactory = Callable[[], WeightStrategy]


class StrategyRegistry:
    """管理可用权重策略工厂的注册表。"""

    def __init__(self) -> None:
        self._factories: dict[str, StrategyFactory] = {}
        self._descriptions: dict[str, str] = {}

    def register(
        self,
        name: str,
        factory: StrategyFactory,
        *,
        overwrite: bool = False,
        description: str | None = None,
    ) -> None:
        """注册一个新的权重策略工厂。

        Args:
            name: 策略名称（自动去除首尾空格）。
            factory: 无参构造函数或工厂函数，调用后返回 ``WeightStrategy`` 实例。
            overwrite: 是否允许覆盖同名策略。
            description: 可选策略说明；未提供时会在注册时实例化一次读取 ``description``。
        """
        key = name.strip()
        if not key:
            raise ValueError("策略名称不能为空")
        if key in self._factories and not overwrite:
            raise ValueError(f"策略 '{key}' 已存在，如需覆盖请传入 overwrite=True")
        self._factories[key] = factory
        self._descriptions[key] = (
            description if description is not None else factory().description
        )

    def create(self, name: str) -> WeightStrategy:
        """根据策略名称创建策略实例。"""
        key = name.strip()
        if key not in self._factories:
            available = ", ".join(sorted(self._factories)) or "(无)"
            raise UnknownStrategyError(f"未知策略 '{key}'，当前可用策略: {available}")
        return self._factories[key]()

    def create_many(self, names: Sequence[str]) -> list[WeightStrategy]:
        """按顺序批量创建多个策略实例。"""
        return [self.create(name) for name in names]

    def list_strategies(self) -> list[tuple[str, str]]:
        """返回按名称排序的 ``(策略名称, 策略说明)`` 列表。"""
        return [(key, self._descriptions[key]) for key in sorted(self._factories)]


def build_default_registry() -> StrategyRegistry:
    """构造包含内置默认策略的注册表。"""
    registry = StrategyRegistry()
    registry.register("uniform", UniformStrategy)
    # TODO(good-first-issue): 完成新策略（如 activity、participation、schedule、group、cooldown）后，
    # 在此处调用 registry.register("<name>", <StrategyClass>) 即可在 CLI 中使用。
    return registry
