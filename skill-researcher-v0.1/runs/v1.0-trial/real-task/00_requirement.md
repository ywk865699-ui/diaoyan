# 需求书：本机 Python 静态检查 CLI（V1.0 Trial 真实小任务）

- 调研编号：`r-20261206-01`
- 记录时间：2026-12-06 20:03（Asia/Tokyo）
- 提出人：燕文康（本地验证任务）

## 1. 真实问题

在 Windows 本机做 Python 小脚本和课程代码检查时，希望有一个能快速发现“未使用 import”和“未定义名称”的开源命令行工具；不想为一次检查启动 Docker、云服务或大型 IDE。现在的问题是：候选很多，但 README 都声称自己能查，缺少可复核的源码证据和真实运行记录，无法判断哪个适合直接装、哪个只适合参考。

## 2. 必要能力（MUST，≤5）

| 编号 | 条目 | 权重 | 怎么证明满足 |
|---|---|---|---|
| M1 | 能检查 Python 文件中的未使用 import | 3 | 源码中找到对应检查逻辑，并用一个最小样例实际运行 |
| M2 | 能报告未定义名称 | 3 | 源码中找到 `UndefinedName` 类检查逻辑，并看到真实输出中的文件名、行号、列号 |
| M3 | 可在 Windows + Python 3.13 本机以 CLI 运行，不依赖 Docker | 3 | 入口脚本/控制台入口存在，且在 clone 目录用 `python -m ...` 或等价命令真实执行 |
| M4 | 可对单个文件或目录批量检查 | 1 | CLI 参数或主循环支持路径/递归 |
| M5 | 许可证允许本地和商业项目使用 | 1 | 仓库 `LICENSE` 或元数据明确为 MIT/BSD/Apache-2.0 等 |

## 3. 可选能力（SHOULD）

| 编号 | 条目 | 权重 | 缺失的影响 |
|---|---|---|---|
| S1 | 能自动修复未使用 import，而不只是报告 | 1 | 仍然可用，但需要手工删除；不影响“检查”主目标 |
| S2 | 有测试或 CI 可作为维护信号 | 1 | 需要更谨慎地锁定版本；不阻断试用 |

## 4. 排除项（MUST-NOT）

| 编号 | 条件 | 原因 |
|---|---|---|
| X1 | 必须依赖 Docker、数据库或云端服务才能做基本检查 | 本机轻量使用，不引入额外服务 |
| X2 | 只支持 notebook / 只服务某个编辑器插件 | 目标是对普通 `.py` 文件做 CLI 检查 |
| X3 | 无许可证或明确禁止商业使用 | 不能安全复用代码 |

## 5. 运行环境（实测，不写“应该可以”）

| 项 | 值 | 探测方式 |
|---|---|---|
| OS / Shell | Windows，PowerShell 7.6.4 | 当前执行环境 |
| Python / Git | Python 3.13.18；git 2.56.1.windows.1 | `python --version` / `git --version` |
| 能否联网 | 能访问 GitHub（搜索与浅克隆成功） | `gh_search.py` / `git clone` 实际返回 |
| 能否安装依赖 | 未安装第三方包；只使用 clone 内代码与标准库 | 直接在 clone 目录运行 |
| 有无 GPU | 不涉及 | 不适用 |
| 可用的 API Key | 无 GitHub token；代码搜索受限 | `search_log.json` 中 `has_token=false` |

## 6. 验收信号

1. 至少 3 个候选完成源码审查，每条核心结论有真实 `path:line`。
2. 至少 1 个候选产生带 `scope` 和 `exit` 的真实运行记录；未执行的项目不得写成已运行。
3. 用 `score.py` 产出 A/B/C/D 建议，并保存候选、审查、评分、决策记录。

## 7. 关键词包（供模块 2 使用）

- 能力词：unused imports、undefined names、python linter、static analysis
- 制品词：CLI、command line、linter、pre-commit hook
- 生态词：pyflakes、flake8、ruff、autoflake
- 代码级特征：`UnusedImport`、`UndefinedName`、`console_scripts`

## 8. 变更记录

| 日期 | 变更 | 原因 | 影响 |
|---|---|---|---|
| 2026-12-06 | 初稿 | V1.0 Trial 真实小任务 | 仅验证基本链路，不扩展为 Benchmark |
