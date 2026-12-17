# 新生贡献指南（Contributing Guide）

欢迎来到社团工程实践项目 `roll_call_rand`！这份指南将带你从零完成第一个 Pull Request（PR）。

## 1. 认领任务流程

1. 前往 [Good First Issues 清单](docs/GOOD_FIRST_ISSUES.md) 或仓库的 Issues 页面，挑选一个标有 `good first issue` 的任务。
2. 在对应 Issue 下留言认领（例如：“我想认领这个 Issue”），等待维护者分配给你，避免多人重复开发。
3. Fork 或克隆仓库到本地，并从最新的 `main` 分支拉出自己的功能分支：
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feat/issue-01-activity-strategy
   ```

## 2. 本地开发环境配置

```powershell
# 创建并激活虚拟环境（Windows PowerShell）
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 安装项目及开发依赖（pytest, ruff）
pip install -e ".[dev]"
```

确认初始测试全部通过：

```powershell
python -m pytest -v
```

## 3. 代码规范与工程约定

- **保持零第三方运行时依赖**：核心代码（`src/`）尽量只用 Python 标准库，确保任何同学克隆仓库后都能直接跑起来。
- **文件读写编码**：在 Windows 下默认编码不是 UTF-8，所有文件读写务必显式传入 `encoding="utf-8"`。
- **不可变数据模型**：`models.py` 中的 dataclass 均为 `frozen=True`，策略只做纯计算，不要试图原地修改 `Member` 属性。
- **类型注解与文档字符串**：新写的函数与类请补充完整的类型注解与简洁的中文 docstring。
- **测试驱动**：每个新功能或新策略都必须附带对应的 `pytest` 单元测试，覆盖正常路径和边界情况（如 0 值、负数、临界时间）。

## 4. 提交前的自查命令

在推送代码和发起 PR 前，请确保以下命令全部通过：

```powershell
ruff check .
ruff format --check .
python -m pytest -v
```

如果 `ruff format --check .` 提示格式差异，可以运行 `ruff format .` 自动格式化。

## 5. 发起 Pull Request

1. 使用规范的提交信息（例如 `feat: add ActivityStrategy (#1)`、`test: add edge cases for ScheduleStrategy`）。
2. 在 GitHub 上发起 PR 到 `main` 分支，并认真填写 `.github/PULL_REQUEST_TEMPLATE.md` 中的检查项。
3. 等待 CI（`ruff` + `pytest`）全部变绿，并根据 Review 意见调整代码。
