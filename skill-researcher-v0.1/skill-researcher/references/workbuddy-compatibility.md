# WorkBuddy 适配性参考

本文记录**实测**得到的平台约束，以及本 Skill 为此做的取舍。数据采集时间：2026-12-05，环境：Windows 本机。

## 一、Skill 文件规范（来源：本机已安装的 `skill-creator-for-work/SKILL.md`）

| 规范 | 要求 | 实测佐证 |
|---|---|---|
| 必需文件 | 每个 Skill 目录必须有 `SKILL.md` | 137 个已安装 Skill 目录 = 137 个 `SKILL.md`，全部命中 |
| frontmatter | 只写 `name` + `description`；`description` 同时承担"做什么"和"何时触发" | 该文档第 335–345 行明确要求"不要包含其他字段"；少数已安装 Skill 额外带 `license`/`metadata`，属历史遗留，不效仿 |
| 正文长度 | < 500 行；接近上限就拆到子文件 | 同上第 149 行 |
| 渐进披露 | 元数据 → SKILL.md → 资源文件，三级加载；资源文件从 SKILL.md 一级链出 | 同上第 139–151 行 |
| 资源目录 | 官方解剖为 `scripts/` `references/` `assets/`；**实测非标准目录同样可用** | 已安装 Skill 的顶层目录统计：references 84、scripts 41、assets 27、agents 22、tests 11、templates 1、scenes 4、sub-skills 2 |
| 不该有 | README.md / CHANGELOG.md / INSTALLATION_GUIDE.md 等过程性文档 | 同上第 127–137 行（实测仍有 3 个 Skill 带 README.md，属个别情况） |
| 安装位置 | `<环境>/workspace/.user_skills/<skill-name>/` | 本机 `…\agent_mode\workspace\.user_skills` 存在且为空；内置 Skill 在 `…\workspace\.skills` |

**本 Skill 的取舍**：保留 `modules/` 与 `templates/` 两个非标准目录（有 20+ 已安装 Skill 使用非标准目录，实测可用），因为它们承担的是"方法论分册"和"产物模板"，混进 `references/` 会让渐进披露失效。不建 `README.md`、`CHANGELOG.md`。

## 二、运行时能力（实测）

| 能力 | 状态 | 对调研的影响 |
|---|---|---|
| Shell | PowerShell 7.6（`Bash` 工具在 Windows 主机直接拒绝执行） | 脚本必须用 `python` 调用；流程说明里不要写 bash 片段给用户照抄 |
| Python | 3.13.18（`python`）/ 3.14.6（`py`） | 只用标准库，避免版本差异 |
| git | 2.56.1.windows.1 | 可用浅克隆，源码审查走本地，不吃 API 配额 |
| `gh` CLI | **未安装、未登录** | 不能依赖 `gh api`；网络访问一律走标准库 `urllib` + 可选 token |
| GitHub MCP | `github-remote` 提供 `search_repositories` / `get_file_contents` / `list_commits` 等 | 作为备选路径；其工具需先 `tool_search` 发现，多一步开销，故列为次选 |
| 未认证 API 配额 | 核心 60 次/小时，搜索 10 次/分钟 | 搜索必须合并查询；元数据尽量由克隆结果推导而非逐个请求 |
| 编码 | Windows 控制台默认非 UTF-8，中文输出易乱码 | 脚本启动即 `sys.stdout.reconfigure(encoding="utf-8")`；读文件一律 `encoding="utf-8", errors="replace"` |
| 路径 | 深目录 + 长仓库名易触 Windows 260 字符限制 | 克隆到短路径（如 `%TEMP%\sr\<序号>`），不克隆到项目深层目录 |

## 三、对候选项目的适配性判据（D7 打分依据）

1. **入口**：有没有 `SKILL.md`？没有的话，有没有可被 agent 直接调用的 CLI/HTTP 入口？只有网页 UI 的，适配性下调。
2. **依赖**：能否在"Windows + 无 Docker + Python 标准库（或极少数纯 Python 包）"下跑？需要 CUDA、Paddle、Playwright 浏览器、Postgres 的，成本要如实计入。
3. **外部服务**：是否强制 API Key / 私有端点 / 付费额度？强制则默认不能"直接使用"。
4. **许可证**：无 License = 默认保留所有权利，**不能复制代码**，只能借鉴设计并自行实现；GPL/AGPL 在分发场景需评估传染性；MIT/Apache-2.0 最省心（Apache-2.0 需保留 NOTICE）。
5. **安装方式**：`pip install <pkg>` / 单文件脚本 / 需要编译 三者成本差异极大，要在报告里写明。

## 四、已知的平台边界

- Skill 目录安装后按只读对待：运行期产生的数据必须写到用户项目目录，不能写回 Skill 包内（否则升级即丢失，且可能无写权限）。
- Skill 之间不共享内存；跨轮次记忆只能落盘（本 Skill 用 `Skill-Research/db/*.jsonl`）。
- 子 agent / 长任务的进度不会自动继承，因此每个阶段都必须把结论写进文件，而不是只留在对话里。
- 中文正文在报告里是默认语言；代码标识符、路径、命令保持原样，不要翻译。
