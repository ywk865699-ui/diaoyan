# 决策建议

- 任务：本机 Python 静态检查 CLI
- 评分：`03_evaluation.md` / `03_ranking.md`（`score.py` exit 0）
- 证据边界：只有 `pyflakes` 有 E3 实跑；`flake8`、`autoflake` 未执行，不能把静态结论写成运行结论。

## A · 直接采用

### PyCQA/pyflakes — A（已验证核心链路）

- 归一化 **84.5**，D1 **15/15**，D7 **9/10**，MIT。
- 真实执行 `python -m pyflakes`，样例输出正确报出：
  - `os` 未使用（第 1 行第 1 列）
  - `sys` 未使用（第 2 行第 1 列）
  - `undefined_name` 未定义（第 5 行第 12 列）
- 适用：只要“未使用 import + 未定义名称”的轻量检查，且希望依赖少、行为容易解释。
- 最小落地：

```powershell
python -m pip install pyflakes
python -m pyflakes path\to\file.py
```

注意：本轮只验证最小样例，不等于完整测试套件通过，也不等于覆盖所有边界。

### PyCQA/flake8 — A（结构上可直接用，待本机安装验证）

- 归一化 **79.0**，D1 **15/15**，D7 **8/10**，MIT。
- 它通过 `FlakesChecker` 复用 pyflakes，并额外提供 pycodestyle 风格检查和插件机制；适合需要“检查 + 风格 + 可扩展插件”的场景。
- **限制**：本轮没有安装依赖、没有执行 CLI，也没有运行测试。A 是评分脚本对“需求匹配 + 适配性”的单仓建议，不是“已在本机验证”的结论。
- 采用前至少执行一次：

```powershell
python -m pip install flake8
python -m flake8 path\to\file.py
```

## B · 组合使用

### flake8 + autoflake — B（检查 + 自动修复）

- `flake8` 负责报告未使用 import、未定义名称和风格问题；`autoflake` 负责删除未使用 import。
- 适合“先检查，再批量清理”的工作流。`autoflake` 单仓评分只有 **70.4 / C**，因为：
  - 它主要处理未使用 import，不独立覆盖未定义名称；
  - 自动改写文件有风险，应先 `--check` 再 `--in-place`。
- 组合命令示例：

```powershell
python -m flake8 path\to\project
python -m autoflake --check --recursive path\to\project
# 确认 diff 后再：
python -m autoflake --in-place --recursive path\to\project
```

## C · 改造使用

### PyCQA/autoflake — C

- 归一化 **70.4**，D1 **10.91/15**，MIT。
- 适合作为“修复器”而不是唯一检查器：与 pyflakes/flake8 组合，或只对标准库 import 做保守清理。
- 需要补的验证：真实执行 `--check`、`--in-place`，确认退出码和 diff 行为。

## D · 淘汰

- 本轮 3 个深审对象没有 D；D 级淘汰发生在筛选阶段：
  - 15 个候选因编辑器插件、模板、清单、文档站、notebook 专用、无许可证被淘汰（见 `01_candidates.md`）。
- `astral-sh/ruff` 不是 D：能力足够，但 9,742 个文件 / 约 153 万行，按轻量模式不进入本轮深审；如用户要求全面调研，再单独投入预算。

## 最终建议

1. **只想马上查未使用 import / 未定义名称**：用 `pyflakes`；这是本轮唯一有 E3 的选项。
2. **需要风格检查和插件生态**：用 `flake8`，但先做一次本机安装与运行验证。
3. **需要自动清理 + 检查**：用 `flake8 + autoflake` 组合；autoflake 先 `--check`，不要直接批量改文件。
4. **不要把本轮 A 当成“生产可用”背书**：`flake8` 没有运行记录，`autoflake` 没有运行记录，`pyflakes` 也只验证了一个最小样例。
