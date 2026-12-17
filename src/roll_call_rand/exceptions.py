"""点名系统的领域异常定义。"""


class RollCallError(Exception):
    """点名系统所有业务异常的基类。"""


class NoEligibleCandidateError(RollCallError):
    """没有任何权重为正的候选成员时抛出。"""


class InsufficientCandidatesError(RollCallError):
    """有效候选成员数量少于本次需要抽取的人数时抛出。"""


class UnknownStrategyError(RollCallError):
    """请求的权重策略未在注册表中找到时抛出。"""


class RosterLoadError(RollCallError):
    """读取或解析成员名单失败时抛出。"""
