# roll_call_rand — 社团新生加权随机点名工具

一个专为社团新生打造的**极简、工程化、插件化**加权随机点名程序。

本项目刻意将“核心点名引擎”与“具体业务权重策略（活跃度、课表冲突、过往参与度等）”解耦，仅保留最小可运行的骨架与基准策略 `uniform`，让社团新生可以直接通过认领 **Good First Issues** 来练习 Python 面向对象设计、单元测试、Git 工作流与工程协作规范。

## 特性与规划

- **零第三方运行时依赖**：核心代码仅依赖 Python 标准库（Python 3.11+）。
- **无放回精确加权抽样**：不会在同一轮点名中重复抽中同一位同学，且抽中概率严格遵循最终权重占比。
- **乘法权重策略链**：支持多个策略自由组合，并输出每一步权重因子的 `--explain` 可解释明细。
- **已就绪的工程骨架**：包含 `src/` 布局、`pyproject.toml`、`pytest` 测试套件、GitHub Actions CI、Issue/PR 模板与完整的架构文档。
- **规划中的扩展（留作 Good First Issues）**：活跃度权重、过往参与度衰减、课表冲突过滤、分组过滤、近期冷却、CSV 导入、点名记录回写等，详见 [Good First Issues 清单](docs/GOOD_FIRST_ISSUES.md)。

## 快速开始

### 1. 环境准备

建议使用 Python 3.11 及以上版本。在项目根目录运行：

```powershell
# Windows PowerShell（推荐先创建虚拟环境，或直接安装开发依赖）
pip install -e ".[dev]"
```

```bash
# macOS / Linux
pip install -e ".[dev]"
```

如果暂未安装可编辑包，也可以直接通过设置 `PYTHONPATH=src` 运行（无需安装任何第三方库即可运行核心 CLI）：

```powershell
# Windows PowerShell
$env:PYTHONPATH = "src"
python -m roll_call_rand --help
```

### 2. CLI 使用示例

```powershell
# 查看当前已注册的权重策略
python -m roll_call_rand --list-strategies

# 使用示例名单随机抽取 2 人（指定 --seed 可复现结果）
python -m roll_call_rand --roster data/sample_roster.json --count 2 --seed 42

# 展示每位成员的权重计算明细
python -m roll_call_rand --roster data/sample_roster.json --count 2 --seed 42 --explain

# 指定模拟的点名时间与目标分组
python -m roll_call_rand --at 2026-12-17T19:30:00 --group 开发组 --explain
```

如果已执行 `pip install -e .`，也可以直接使用 `roll-call` 命令代替 `python -m roll_call_rand`。

### 3. 运行测试与代码检查

```powershell
python -m pytest -v
ruff check .
ruff format --check .
```

## 目录结构

```text
roll_call_rand/
├── .github/
│   ├── ISSUE_TEMPLATE/good_first_issue.md  # 新生任务 Issue 模板
│   ├── PULL_REQUEST_TEMPLATE.md            # PR 自查模板
│   └── workflows/ci.yml                    # 自动 lint + test CI
├── data/
│   └── sample_roster.json                  # 8 位虚拟社团新生示例名单
├── docs/
│   ├── ARCHITECTURE.md                     # 分层架构与新增策略教程
│   └── GOOD_FIRST_ISSUES.md                # 10 个拆解好的新生入门任务
├── src/roll_call_rand/
│   ├── __init__.py
│   ├── __main__.py                         # python -m roll_call_rand 入口
│   ├── cli.py                              # 命令行参数解析与结果格式化
│   ├── engine.py                           # RollCallEngine 与无放回加权抽样
│   ├── exceptions.py                       # 领域异常定义
│   ├── models.py                           # Member / TimeSlot / Context 等不可变模型
│   ├── storage/
│   │   ├── base.py                         # MemberRepository 抽象接口
│   │   └── json_repo.py                    # JSON 名单读写实现
│   └── strategies/
│       ├── base.py                         # WeightStrategy 插件接口
│       ├── registry.py                     # 策略注册表
│       └── uniform.py                      # 参考策略：均等权重
├── tests/                                  # pytest 单元测试
├── CONTRIBUTING.md                         # 新生贡献指南
└── pyproject.toml                          # 构建、测试与 Ruff 配置
```

## 延伸阅读

- [架构设计说明（含如何编写新策略的 3 步教程）](docs/ARCHITECTURE.md)
- [Good First Issues 任务列表（共 10 个）](docs/GOOD_FIRST_ISSUES.md)
- [新生贡献指南](CONTRIBUTING.md)
