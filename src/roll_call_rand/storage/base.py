"""成员名单存储抽象基类定义。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence

from roll_call_rand.models import Member


class MemberRepository(ABC):
    """成员名单持久化仓库接口（解耦数据来源与核心点名引擎）。"""

    @abstractmethod
    def load_members(self) -> list[Member]:
        """从存储介质读取并返回所有成员列表。"""

    @abstractmethod
    def save_members(self, members: Sequence[Member]) -> None:
        """将成员列表持久化回存储介质。"""
