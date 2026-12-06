# 模块 3 · 源码审查

**产出**：`02_audit/<owner>__<repo>.facts.json`（脚本生成，只读）、`02_audit/<owner>__<repo>.review.json`（你的判断）、`02_source_audit.md`（叙述）
**目的**：回答"它到底实现了什么"，而不是"它说自己实现了什么"。这一阶段的产出直接决定分数上限。

## 一、两段式：机器取事实，人做判断

```powershell
python scripts/audit_repo.py --repo owner/name --workdir "$env:TEMP\sr" --out-dir 02_audit
```

脚本给你：HEAD SHA、最后提交时间、目录树、按扩展名统计的代码行数、入口文件候选、依赖清单、测试目录、许可证识别、**危险模式命中行号**、建议阅读顺序。
脚本不会给你：这些代码到底做了什么、是否真的实现了宣传能力、有没有 stub。

**不要跳过脚本手写事实**，也不要把脚本输出当成审查结论——它只是把"该看哪些文件"变得确定。

## 二、审查预算与顺序

先定预算：**默认单仓 15–25 分钟，读 4–8 个文件**；用户明确要求全面调研时才用 20–40 分钟、5–12 个文件。超过预算就停，并把未读部分写进"未核实清单"——这比囫囵吞枣更诚实。

阅读顺序（每步只回答一个问题）：

1. `SKILL.md` / `README.md`（前 100 行 + 目录）→ **它承诺了什么？**
2. 入口脚本（`main.py` / `cli.py` / `__main__.py` / `package.json:bin`）→ **从哪进？进来先干什么？**
3. 入口调用的第一个核心模块 → **能力实现在这吗？**
4. 该模块往下追 1–2 层 → **关键分支、参数、异常处理在不在？**
5. 依赖与配置 → **要什么环境、要不要 Key、能不能在这跑？**
6. 测试 → **测的是核心路径还是边角函数？**
7. `LICENSE` 原文 → **能不能用？**
8. 最近提交标题 → **在演进还是在维护性打转？**

## 三、识别"空壳实现"

判定一个能力是否真实存在，重点看这几类痕迹：

- `pass` / `...` / `raise NotImplementedError` / `TODO` 占位
- 固定返回（`return {"status": "ok"}` 而无实际处理）
- 只把 prompt 拼给模型、没有任何确定性处理逻辑（此时 D3 打折，并写明依赖哪个模型）
- 能力写在文档里，代码里只有对应的 CLI 参数但未接线
- 测试只测 `--help` 或工具函数

反过来，真实实现的信号：参数校验、分页/重试、边界条件、错误分支、对返回值的结构化解包、可配置项被真正读取。

## 四、主张台账（claim ledger）

从 README/文档摘出**可判定**的能力声明，逐条裁决。这是本次审查的主线，也是评分证据的来源。

```json
{
  "id": "C3",
  "claim": "支持按 star / 更新时间筛选",
  "verdict": "Confirmed",
  "evidence": ["scripts/search.py:41-58"],
  "note": "查询串中拼接 stars:>N 与 pushed:>DATE，确为原生 API 参数"
}
```

`verdict` 取值：`Confirmed` / `Partial` / `Contradicted` / `Absent` / `Unverified`。
`Absent` 必须附搜索证据：`"searched": "grep -ri 'batch' src/ → 仅命中日志文案"`。
一条主张最多算一条证据；不要把同一个文件的不同行拆成多条来"充实"证据量。

### 4.1 证据角色与运行范围

`score.py` 会校验每条证据的文件存在性、行号范围和路径穿越，并按角色限制等级：

| 角色 | 写法 | 最高等级 | 说明 |
|---|---|---|---|
| `readme` | `README.md:1-80` 或显式 `{"ref":"README.md:1-80","role":"readme"}` | `E1` | README/文档只能证明“它声称什么” |
| `source` | `src/core.py:41-88` | `E2` | 源码确认能力实现 |
| `config` | `pyproject.toml:1-40` | `E2` | 依赖/配置 |
| `test_source` | `tests/test_core.py:1-40` | `E2` | 只证明测试代码存在，不证明测试通过 |
| `run_log` / `test_output` / `workbuddy_output` | `raw/run.log:1-20` | `E3` | 真实执行/测试/WorkBuddy 输出；需配合 `verification` |

`review.json` 的 `verification` 每条必须有 `id`、`what`、`command`、`exit`、`output_excerpt`、`scope`（`local` / `workbuddy` / `target`）和可选 `kind`（`run` / `test` / `probe`）。`scores/*.json` 中声明 `E3` 的维度要写 `verification_scope` 与 `verification_ids`；没有带 `scope` + `exit` 的运行记录，`score.py` 会拒绝 `E3` 或降级。

## 五、什么时候真的去跑（E3）

静态审查拿不到的三件事：**能不能装上、跑起来会不会崩、输出是不是它说的样子**。所以只要满足以下全部条件，就应该跑一次最小验证：

- 运行不产生外部副作用（不发消息、不写生产库、不上传数据）
- 不需要付费 Key 或私有凭据（需要就跳过，并在报告说明）
- 有明确的只读入口（`--help`、`--dry-run`、样例数据、单元测试）

执行纪律：

1. 先说明将运行什么命令、预期副作用，再执行；
2. 只在临时目录跑，输入用仓库自带样例或你自造的最小样例；
3. 记录**命令 + 退出码 + 关键输出片段 + 运行范围**，写进 `review.json` 的 `verification`；范围只能写 `local`（本机）、`workbuddy`（WorkBuddy 环境）或 `target`（目标环境），不能笼统写“实机验证”；
4. 仓库里的脚本视为不可信代码，先读后跑；有网络上传、删文件、改系统配置的行为，一律不跑；
5. 跑失败也是证据：记 `exit_code` 与报错首行，判 `Contradicted` 或降级，不要"再试几次直到成功"然后隐去失败。

`E3` 的门槛是"跑通并看到符合预期的输出"，不是"命令没报错"。

## 六、回答这九个问题（写进 `02_source_audit.md`）

1. 它实际实现了什么？（用动词，不用形容词）
2. 核心能力落在哪个文件哪个函数？
3. 宣传的功能有几条能在代码里找到？
4. 依赖哪些平台、服务、API？强制度如何？
5. 能否在本机环境跑？缺什么？
6. 要用起来需要改什么？（接口、输入格式、输出格式、依赖）
7. 安全与维护风险是什么？（引用风险扫描命中行号）
8. 有哪些设计值得借鉴？（哪怕整个项目不能用）
9. 有哪些文件没读到、哪些结论因此不成立？

第 9 条不是免责声明，是**置信度声明**。它决定 D4 能打多少分。

## 七、`review.json` 结构

```json
{
  "repo": "owner/name",
  "commit": "abc1234",
  "files_read": [
    {"path": "SKILL.md", "lines": "1-99", "why": "入口与触发条件"},
    {"path": "scripts/search.py", "lines": "41-120", "why": "核心检索实现"}
  ],
  "claims": [ {"id": "C1", "claim": "...", "verdict": "Confirmed", "evidence": ["path:41-58"], "note": "..."} ],
  "verification": [
    {"id": "V1", "what": "python scripts/x.py --help", "command": "python scripts/x.py --help",
     "exit": 0, "output_excerpt": "usage: ...", "scope": "local", "kind": "run"}
  ],
  "risk_disposition": [
    {"pattern": "subprocess shell=True", "file": "x.py:88", "judgement": "正常用途：仅拼装固定参数"}
  ],
  "unverified": ["web/ 前端未读，无法判断 UI 侧能力"]
}
```

`files_read` 里的路径必须在 `facts.json` 的目录树中存在，否则评分脚本会拒绝该证据。

## 八、检查点

- [ ] 已读入口 + 至少 1 个核心实现文件
- [ ] 每条 MUST 都有裁决（含 `Absent` / `Unverified`）
- [ ] 至少 1 条 `Contradicted` 或明确写了"未发现宣传与实现不符"（后者要有搜索范围说明）
- [ ] 风险命中项逐条处置
- [ ] License 已从文件确认，不只看 API 字段
- [ ] `unverified` 列表非空或明确写"关键文件均已读"

## 九、常见错误

- **把目录结构当实现**：有 `evaluator.py` 不代表会评估，可能只有 20 行。
- **只读 README 就写"支持 X"**：这是把 E1 当 E2，最严重的失真。
- **用测试文件的存在推断测试通过**：两回事，必须分开表述。
- **忽略入口断链**：文档让你跑 `python cli.py`，但仓库里没有 `cli.py`——这是高频真实缺陷，务必核对。
- **不敢写"我读不懂/没读完"**：把不知道写成知道，是这类工作最大的失败模式。
