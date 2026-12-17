# Good First Issues 任务拆解清单

本文档将 `roll_call_rand` 的业务功能与周边工程增强拆分为 **10 个独立、可并行开发、验收标准明确**的 Good First Issues，方便社团新生按难度梯度认领。

> 建议认领顺序：新生可先从 ⭐ 的单策略 Issue（#01 / #02 / #04）入手熟悉提交流程，再挑战 ⭐⭐（#03 / #05 / #06 / #07 / #09）和 ⭐⭐⭐（#10）。

---

## Issue #01：实现活跃度权重策略（`ActivityStrategy`）
- **标签**：`good first issue`, `enhancement`, `strategy`
- **难度**：⭐ 入门
- **背景与目标**：让积极参加社团活动的同学拥有更高的基础中签率，同时保留低活跃度成员被抽中的机会（避免完全饥饿）。
- **涉及文件**：
  - 新增：`src/roll_call_rand/strategies/activity.py`
  - 修改：`src/roll_call_rand/strategies/registry.py`、`src/roll_call_rand/strategies/__init__.py`
  - 新增：`tests/test_activity_strategy.py`
- **实现要求**：
  1. 继承 `WeightStrategy`，`name` 返回 `"activity"`。
  2. 接收可配置参数 `min_factor: float = 0.5`、`max_factor: float = 2.0`、`scale: float = 100.0`（支持无参默认构造以便注册表直接实例化）。
  3. 将 `member.activity_score` 线性映射并截断（clamp）到 `[min_factor, max_factor]` 区间，返回包含清晰 `reason` 的 `WeightContribution`。
  4. 在 `build_default_registry()` 中注册 `"activity"`。
- **验收标准**：
  - 单元测试覆盖 `activity_score = 0`、中间值、`> scale` 上限截断、非法构造参数校验。
  - CLI 执行 `python -m roll_call_rand -s activity --explain` 正常输出明细。

---

## Issue #02：实现过往参与度衰减策略（`ParticipationStrategy`）
- **标签**：`good first issue`, `enhancement`, `strategy`
- **难度**：⭐ 入门
- **背景与目标**：避免同一批“熟面孔”反复被抽中，对 `past_selections` 次数更多的成员进行平滑降权，把机会让给还没上过场的新人。
- **涉及文件**：
  - 新增：`src/roll_call_rand/strategies/participation.py`
  - 修改：`src/roll_call_rand/strategies/registry.py`、`src/roll_call_rand/strategies/__init__.py`
  - 新增：`tests/test_participation_strategy.py`
- **实现要求**：
  1. 继承 `WeightStrategy`，`name` 返回 `"participation"`。
  2. 支持反比平滑衰减公式（如 `factor = 1.0 / (1.0 + decay_rate * member.past_selections)`）或指数衰减，默认 `decay_rate = 0.5`，保证 `past_selections == 0` 时 `factor == 1.0`。
  3. 确保无论历史次数多高，`factor` 始终严格大于 `0.0`（可通过 `min_factor` 保底）。
  4. 在 `build_default_registry()` 中注册 `"participation"`。
- **验收标准**：
  - 单元测试验证 `past_selections` 为 `0, 1, 5, 100` 时的单调递减性及最小权重保底。
  - 验证与 `ActivityStrategy` 串联时乘法组合逻辑正确。

---

## Issue #03：实现课表冲突过滤/降权策略（`ScheduleStrategy`）
- **标签**：`good first issue`, `enhancement`, `strategy`
- **难度**：⭐⭐ 进阶
- **背景与目标**：社团临时点名或派发值班任务时，优先避开当前时间段正在上课的同学。
- **涉及文件**：
  - 新增：`src/roll_call_rand/strategies/schedule.py`
  - 修改：`src/roll_call_rand/strategies/registry.py`、`src/roll_call_rand/strategies/__init__.py`
  - 新增：`tests/test_schedule_strategy.py`
- **实现要求**：
  1. 继承 `WeightStrategy`，`name` 返回 `"schedule"`。
  2. 检查 `member.schedule` 中是否存在 `slot.contains(context.now)` 为 `True` 的时间段。
  3. 支持配置冲突时的权重因子 `busy_factor: float = 0.0`（默认 `0.0` 表示完全避开，也允许设置为如 `0.1` 表示尽量避开），无冲突时返回 `1.0`。
  4. 冲突时在 `reason` 中标明冲突的时间段（例如 `"与周四 19:00-20:30 课程冲突"`）。
  5. 在 `build_default_registry()` 中注册 `"schedule"`。
- **验收标准**：
  - 单元测试覆盖：`start` 边界时刻（应判定冲突）、`end` 边界时刻（左闭右开，应判定空闲）、跨星期不冲突、`busy_factor=0.0` 排除与 `busy_factor=0.2` 降权两种模式。

---

## Issue #04：实现分组过滤策略（`GroupFilterStrategy`）
- **标签**：`good first issue`, `enhancement`, `strategy`
- **难度**：⭐ 入门
- **背景与目标**：让 CLI 的 `--group` 参数真正生效，支持只在特定分组（如“开发组”）内部进行随机点名。
- **涉及文件**：
  - 新增：`src/roll_call_rand/strategies/group_filter.py`
  - 修改：`src/roll_call_rand/strategies/registry.py`、`src/roll_call_rand/strategies/__init__.py`
  - 新增：`tests/test_group_filter_strategy.py`
- **实现要求**：
  1. 继承 `WeightStrategy`，`name` 返回 `"group"`。
  2. 当 `context.target_group` 为 `None` 或空字符串时，所有成员返回 `factor=1.0`（不进行过滤）。
  3. 当 `context.target_group` 有值时，仅 `member.group == context.target_group` 的成员返回 `1.0`，其余返回 `0.0`。
  4. 在 `build_default_registry()` 中注册 `"group"`。
- **验收标准**：
  - 单元测试覆盖：未指定分组、精确匹配分组、指定不存在分组时配合 `RollCallEngine` 抛出 `NoEligibleCandidateError`。

---

## Issue #05：实现近期点名冷却策略（`CooldownStrategy`）
- **标签**：`good first issue`, `enhancement`, `strategy`
- **难度**：⭐⭐ 进阶
- **背景与目标**：即使某位成员总次数不多，如果昨天或刚刚才被点到过，近期内也应暂时冷却或大幅降权。
- **涉及文件**：
  - 新增：`src/roll_call_rand/strategies/cooldown.py`
  - 修改：`src/roll_call_rand/strategies/registry.py`、`src/roll_call_rand/strategies/__init__.py`
  - 新增：`tests/test_cooldown_strategy.py`
- **实现要求**：
  1. 继承 `WeightStrategy`，`name` 返回 `"cooldown"`。
  2. 默认冷却窗口 `cooldown_hours: float = 72.0`、冷却期系数 `cooldown_factor: float = 0.2`。
  3. 若 `member.last_selected_at is None` 或 `(context.now - member.last_selected_at)` 超过冷却窗口，返回 `1.0`；处于冷却期内返回 `cooldown_factor`。
  4. 注意处理边界情况：若 `last_selected_at` 晚于 `context.now`（时间差为负），应安全处理而不报错，并给出说明。
  5. 在 `build_default_registry()` 中注册 `"cooldown"`。
- **验收标准**：
  - 单元测试覆盖：`last_selected_at` 为 `None`、刚好处于冷却边界前后（71.9 小时 vs 72.1 小时）、未来时间戳防御。

---

## Issue #06：实现 CSV 名单导入器（`CsvMemberRepository`）
- **标签**：`good first issue`, `enhancement`, `storage`
- **难度**：⭐⭐ 进阶
- **背景与目标**：很多社团日常使用 Excel / 飞书表格导出 `.csv` 名单，需要让程序直接支持读取 CSV 格式名单。
- **涉及文件**：
  - 新增：`src/roll_call_rand/storage/csv_repo.py`
  - 修改：`src/roll_call_rand/storage/__init__.py`、`src/roll_call_rand/cli.py`
  - 新增：`tests/test_csv_repo.py`
- **实现要求**：
  1. 继承 `MemberRepository`，使用标准库 `csv.DictReader` / `csv.DictWriter` 并显式使用 `encoding="utf-8-sig"`（兼容 Excel 导出的带 BOM UTF-8 CSV）。
  2. 支持列：`member_id,name,group,activity_score,past_selections,last_selected_at,tags,schedule`（其中 `tags` 用 `;` 分隔，`schedule` 可支持紧凑格式如 `1@08:00-09:40;3@14:00-15:40`）。
  3. 解析异常统一包装为 `RosterLoadError`。
  4. 更新 CLI 根据文件后缀（`.csv` vs `.json`）自动选择仓库实现。
- **验收标准**：
  - 单元测试覆盖正常读写往返、空可选列默认值、非法数字或时间格式抛出 `RosterLoadError`。

---

## Issue #07：实现点名历史记录与名单状态自动回写
- **标签**：`good first issue`, `enhancement`, `cli`, `storage`
- **难度**：⭐⭐ 进阶
- **背景与目标**：当前 CLI 仅打印结果，不会自动更新被抽中成员的 `past_selections` 与 `last_selected_at`。本任务实现“抽完即记账”。
- **涉及文件**：
  - 修改：`src/roll_call_rand/cli.py`
  - 新增（可选）：`src/roll_call_rand/history.py`
  - 新增：`tests/test_history_update.py`
- **实现要求**：
  1. 为 CLI 增加 `--record`（更新原始名单中选中成员的 `past_selections + 1` 和 `last_selected_at = context.now` 并写回文件）以及 `--history-log <path>`（追加记录每次点名的时间、策略、抽中名单的 JSONL 日志）。
  2. 由于 `Member` 是 `frozen=True`，使用 `dataclasses.replace()` 生成更新后的 `Member` 实例，再调用 `repo.save_members()`。
  3. 保持默认不开启 `--record`，避免误修改示例数据 `data/sample_roster.json`。
- **验收标准**：
  - 使用 `tmp_path` 测试开启 `--record` 后，被抽中者的次数与时间戳正确更新，未抽中者保持不变。

---

## Issue #08：CLI 中签概率百分比与终端对齐展示优化
- **标签**：`good first issue`, `ux`, `cli`
- **难度**：⭐ 入门
- **背景与目标**：目前 `--explain` 只打印原始 `final_weight`，用户很难直观看出某位同学实际有多大概率被抽中。
- **涉及文件**：
  - 修改：`src/roll_call_rand/cli.py`
  - 修改或新增：`tests/test_cli.py`
- **实现要求**：
  1. 在 `format_result(..., explain=True)` 中，根据所有候选人 `final_weight` 之和，计算并展示每位候选人的单次归一化中签概率（如 `18.45%`）；当总权重为 0 时安全展示 `0.00%`。
  2. 按 `final_weight` 从高到低排序展示明细列表，并对被选中的成员加上明显标记（如 `★`）。
  3. 可选支持 `--json` 输出结构化 JSON 结果，便于脚本二次处理。
- **验收标准**：
  - 单元测试验证概率百分比展示与总权重保护逻辑，已有 `test_cli.py` 测试保持全绿。

---

## Issue #09：支持通过配置文件（TOML/JSON）配置策略链与策略参数
- **标签**：`good first issue`, `enhancement`, `config`
- **难度**：⭐⭐ 进阶
- **背景与目标**：通过 `--strategies a,b` 只能用默认参数启动策略；当用户想微调如 `cooldown_hours=48` 时，需要支持配置文件驱动。
- **涉及文件**：
  - 新增：`src/roll_call_rand/config.py`
  - 修改：`src/roll_call_rand/cli.py`、`src/roll_call_rand/strategies/registry.py`
  - 新增：`tests/test_config.py`
- **实现要求**：
  1. 利用 Python 3.11+ 内置标准库 `tomllib`（以及 `json`）读取配置文件（如 `roll_call.toml`）。
  2. 支持配置默认名单路径、启用策略列表以及每个策略的初始化关键字参数（如 `[strategies.cooldown] cooldown_hours = 48`）。
  3. 扩展 `StrategyRegistry.create(name, **kwargs)` 或类似机制将参数安全透传给对应策略类。
  4. 为 CLI 添加 `--config <path>` 参数，且 CLI 显式传参优先级高于配置文件。
- **验收标准**：
  - 单元测试覆盖 TOML 配置解析、策略参数生效、未知参数或损坏配置文件的友好报错。

---

## Issue #10：基于核心引擎搭建轻量本地 Web 点名页面
- **标签**：`good first issue`, `enhancement`, `web`
- **难度**：⭐⭐⭐ 挑战
- **背景与目标**：很多社团招新宣讲会希望在投影仪上展示一个更直观的网页点名界面，同时完全复用现有的 `RollCallEngine` 与策略系统。
- **涉及文件**：
  - 新增：`src/roll_call_rand/web.py`
  - 修改：`src/roll_call_rand/cli.py`（增加 `serve` 子命令或 `--serve` 模式）
  - 新增：`tests/test_web.py`
- **实现要求**：
  1. 优先仅使用 Python 标准库 `http.server`（保持零依赖原则）提供本地 HTTP 服务与单文件 HTML/JS 前端页面。
  2. 提供 `GET /api/strategies`、`GET /api/roster` 和 `POST /api/draw` 三个 JSON 接口，直接调用 `RollCallEngine` 执行抽样。
  3. 页面支持勾选启用策略、设置抽取人数与目标分组、点击“开始点名”并展示权重解释。
- **验收标准**：
  - 使用 `urllib.request` 或 `http.client` 编写本地集成测试，验证接口返回状态码 `200` 与正确的 JSON 数据结构，且无端口残留。
