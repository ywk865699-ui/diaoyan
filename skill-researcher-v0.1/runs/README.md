# runs/ — 本轮复核测试的原始产物

本目录只存放**重新执行**的测试证据，与历史测试记录（`../evidence/`）分开保存，不覆盖、不混用。

## 目录

```
runs/
├── README.md                        # 本文件
└── 2026-12-05-audit-01/             # 2026-12-05 21:58–22:02 (UTC+8) 的复核执行
    ├── 00_env.json                  # Python / 系统 / git 版本、6 个克隆的 HEAD commit
    ├── 01_validate_package.log      # 包结构自检（18 项）
    ├── 02_unittest.log              # 单元测试（3 条）
    ├── 03_replay/                   # 历史 evidence 的副本（改写 local_path 后可跑）
    ├── 03_score_replay.log          # 用副本回放评分
    ├── 03_diff_summary.json         # 回放产物与历史产物的逐行比对结论
    ├── 04_negative/                 # 负例副本（人为写坏一条证据路径）
    ├── 04_score_negative.log        # 负例执行：应失败，且要指出位置
    ├── 05_facts_recompute/          # 同 commit 重新采集的 facts
    ├── 05_facts_compare.json        # 与历史 facts 的字段级比对
    ├── 06_evidence_chain.json       # 证据链统计（40 claims / 58 refs / 封顶触发等）
    ├── 07_e3/                       # 历史 E3 记录的重放产物
    ├── 07_e3_compare.json           # 与历史 E3 记录的一致性比对
    ├── 07_e3_pysit_metadata_attempt1.*  # 首次重放失败（复核者误加 --out，exit 2），保留
    └── manifest.sha256[.json]       # 本目录 92 个文件的 SHA-256
```

## 每条命令的元数据

每个 `*.log` 旁边有同名 `*.exit.json`，记录：完整命令、工作目录、开始时间、结束时间、**退出码**。
日志正文保留 STDOUT 与 STDERR 两段（`unittest` 的输出走 STDERR，属正常现象）。

## 复现方式

1. 克隆 6 个仓库到本地，checkout 到 `00_env.json` 记录的 commit；
2. 把 `03_replay/audit/*.facts.json` 里的 `local_path` 改成你的克隆路径（原始 `evidence/` 里是 `<clone-dir>` 占位符，直接跑会全部报"文件不存在"，这是已记录的移植缺陷）；
3. 按 `*.exit.json` 里的 `cmd` 与 `cwd` 逐条执行。

## 校验清单

在 `runs/2026-12-05-audit-01/` 下执行 `sha256sum -c manifest.sha256`（Windows 可用 `Get-FileHash` 逐条比对）。
仓库根 `.gitattributes` 已对 `runs/` 与 `evidence/` 关闭换行转换（`-text`），保证检出后字节与清单一致；若你的 Git 配置强制转换过换行，请重新以 `-text` 方式检出后再校验。

> 清单在 2026-12-05 22:12 重算过一次：11 个 JSON/MD 文件仅把 CRLF 统一为 LF，文本内容未改（`git diff --ignore-cr-at-eol` 可验证），随后按新字节计算哈希。此前那版清单在 `-text` 检出方式下会出现 11 项不一致。

## 脱敏声明

日志中的本机绝对路径已替换为占位符（`<python>`、`<home>`、`<repo-root>`、`<clone-dir>`、`<tmp>`），**只替换路径字符串，不改命令参数、不改输出、不改退出码、不改时间戳**。`manifest.sha256` 的哈希对应脱敏后的字节，用于校验文件未被再次改动。

## 这些测试不能证明什么

通过本目录的任何命令，都不能推出"Skill Researcher 具备优秀 GitHub 调研能力"。它们只证明脚本按预期运行、评分可复现、证据路径真实存在。能力结论见 `../交付证据核验报告.md` §D。
