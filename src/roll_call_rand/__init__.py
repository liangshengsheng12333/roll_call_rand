"""roll_call_rand：面向社团新生的轻量级、可扩展加权随机点名库。"""

from roll_call_rand.engine import RollCallEngine, weighted_sample_without_replacement
from roll_call_rand.exceptions import (
    InsufficientCandidatesError,
    NoEligibleCandidateError,
    RollCallError,
    RosterLoadError,
    UnknownStrategyError,
)
from roll_call_rand.models import (
    Member,
    RollCallContext,
    RollCallResult,
    TimeSlot,
    WeightContribution,
    WeightedCandidate,
)
from roll_call_rand.storage import JsonMemberRepository, MemberRepository
from roll_call_rand.strategies import (
    StrategyRegistry,
    UniformStrategy,
    WeightStrategy,
    build_default_registry,
)

__version__ = "0.1.0"

__all__ = [
    "InsufficientCandidatesError",
    "JsonMemberRepository",
    "Member",
    "MemberRepository",
    "NoEligibleCandidateError",
    "RollCallContext",
    "RollCallEngine",
    "RollCallError",
    "RollCallResult",
    "RosterLoadError",
    "StrategyRegistry",
    "TimeSlot",
    "UniformStrategy",
    "UnknownStrategyError",
    "WeightContribution",
    "WeightStrategy",
    "WeightedCandidate",
    "__version__",
    "build_default_registry",
    "weighted_sample_without_replacement",
]
