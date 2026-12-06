# Changelog

## 1.0.0-trial — 2026-12-06

V1.0 Trial：把 V0.1 调研系统整理为可安装、可复用的 Skill 包。本版本不重写调研系统，不修改 D1–D8 权重和 E0–E3 定义，不引入大型框架。

### 变更

- **默认轻量模式**：普通选型默认 4–6 组搜索、候选池 ≤ 30、深审 3–5 个、一跳扩展额外 ≤ 10 个；只有用户明确要求全面调研时才扩大到 15–60 候选、4–8 深审。
- **SKILL.md 总控化**：补齐“何时启动 / 需求理解 / 搜索 / 扩展 / 源码审查 / 证据核验 / 评分分档 / A/B/C/D / 反馈迭代”的执行顺序和阶段门。
- **文档一致性**：新增 `README.md`，修正搜索能力、证据校验、测试数量、已知限制和安装方式；新增 `CHANGELOG.md` 与本文件。
- **WorkBuddy 兼容说明**：安装根目录改为实际的 `~/.workbuddy/skills/`；保留 README/CHANGELOG 作为 V1.0 产品文档，但不让它们参与触发。
- **证据机制保持不变**：路径存在性、行号范围/反向、路径穿越、空引用、README/E3、测试源码/E3、静态源码/E3、E3 `scope/exit` 继续由 `scripts/score.py` 硬校验。

### 未变

- Skill 名称：`skill-researcher`。
- 目录结构与核心脚本。
- D1–D8 权重、E0–E3 定义、A/B/C/D 门槛。
- Benchmark-01 至 Benchmark-04 的全部历史记录（不在 Skill 安装包内）。

### 验证状态

- 包自检：`python scripts/validate_package.py .`，18/18 passed，exit 0（2026-12-06）。
- 单元测试：`python -m unittest discover -s tests -v`，23 tests OK，exit 0（2026-12-06）。
- 安装：完整目录复制到 `C:\Users\yan27\.workbuddy\skills\skill-researcher`，28/28 文件 SHA-256 一致；`workbuddy.db` 的 `local_skills` 表已索引 `skill-researcher`。
- 未验证：WorkBuddy UI 内实际对话触发；`flake8` / `autoflake` 的真实安装与运行；完整测试套件。
- 真实轻量任务的搜索、审查、评分和 A/B/C/D 记录见仓库 `runs/v1.0-trial/real-task/`，不随 Skill 安装包分发。
