# 架构设计说明（Architecture）

`roll_call_rand` 采用清晰的**四层解耦架构**，确保“数据从哪来”“权重怎么算”“如何随机抽取”“如何交互展示”各自独立演进，互不干扰。

## 1. 分层架构图

```mermaid
flowchart TD
    CLI["CLI 表现层 (cli.py / __main__.py)"] --> Engine["核心引擎层 (engine.py: RollCallEngine)"]
    CLI --> Repo["存储层 (storage/: MemberRepository)"]
    CLI --> Registry["策略注册表 (strategies/registry.py)"]
    Engine --> Strategy["权重策略接口 (strategies/base.py: WeightStrategy)"]
    Strategy --> Uniform["UniformStrategy (参考实现)"]
    Strategy --> Future["GFI 扩展策略 (activity / schedule / participation / ...)"]
    Repo --> JsonRepo["JsonMemberRepository"]
    Engine --> Models["领域模型层 (models.py / exceptions.py)"]
    Strategy --> Models
    Repo --> Models
```

## 2. 核心数据流

一次完整点名请求在系统中的流转步骤如下：

1. **参数解析（CLI 层）**：`cli.py` 解析 `--roster`、`--count`、`--strategies`、`--seed`、`--at`、`--group` 等参数，构造 `RollCallContext`，并从 `StrategyRegistry` 实例化请求的策略列表。
2. **名单加载（存储层）**：`JsonMemberRepository.load_members()` 从 JSON 文件读取并校验数据，返回不可变的 `list[Member]`。
3. **权重评估（核心引擎 + 策略层）**：`RollCallEngine.evaluate_weights()` 遍历每位 `Member`，依次调用所有启用的 `WeightStrategy.evaluate(member, context)`，将返回的 `factor` **连乘**得到 `final_weight`，同时保留每步的 `WeightContribution` 形成 `breakdown`。
4. **无放回抽样（核心引擎）**：`weighted_sample_without_replacement()` 过滤掉 `final_weight <= 0` 的成员，使用传入 `seed` 初始化的 `random.Random` 执行逐轮无放回加权抽样，确保同一轮不会重复抽中同一人。
5. **结果展示（CLI 层）**：`format_result()` 将 `RollCallResult` 渲染为终端输出；开启 `--explain` 时展示每个候选人的权重明细。

## 3. 为什么采用“乘法权重组合”？

相比“把多个分数相加”，乘法因子模型更适合多维约束的社团点名场景：

- **天然支持一票否决**：只要任意策略返回 `factor = 0.0`（例如“正在上课”或“不属于目标分组”），最终权重立即变为 `0.0`，该成员绝不会被抽中。
- **策略之间职责单一、互不耦合**：活跃度策略只关心 `activity_score`，冷却策略只关心 `last_selected_at`，彼此不需要知道对方用了什么量纲。
- **可解释性强**：最终结果中的 `breakdown` 会记录每一个策略给出的乘数与原因（如 `schedule=0.000(当前时段有课)`），方便排查和调试。

## 4. 3 步新增一个权重策略（新生实战教程）

假设你要认领 `#01` 号 Issue 实现 `ActivityStrategy`，只需完成以下 3 步：

### 第一步：继承 `WeightStrategy` 编写策略类

在 `src/roll_call_rand/strategies/` 下新建 `activity.py`：

```python
from roll_call_rand.models import Member, RollCallContext, WeightContribution
from roll_call_rand.strategies.base import WeightStrategy


class ActivityStrategy(WeightStrategy):
    @property
    def name(self) -> str:
        return "activity"

    @property
    def description(self) -> str:
        return "根据成员活跃度评分分配权重"

    def evaluate(self, member: Member, context: RollCallContext) -> WeightContribution:
        factor = 0.5 + (member.activity_score / 100.0)
        return WeightContribution(
            strategy_name=self.name,
            factor=factor,
            reason=f"活跃度={member.activity_score:.1f}",
        )
```

### 第二步：在注册表中注册策略

打开 [registry.py](file:///d:/pr_g/roll_call_rand/src/roll_call_rand/strategies/registry.py)，在 `build_default_registry()` 中补充一行：

```python
registry.register("activity", ActivityStrategy)
```

### 第三步：编写单元测试并验证

在 `tests/` 下新建 `test_activity_strategy.py`，测试边界值（如 `activity_score = 0`、`100`），并配合 `RollCallEngine` 验证高活跃度成员确实更容易被抽中。运行 `python -m pytest -v` 全部通过后即可提交 PR！
