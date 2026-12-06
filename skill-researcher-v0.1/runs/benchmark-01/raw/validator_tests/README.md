# Validator tests：路径修复与实测记录

## 一、实际 score.py 路径

审查意见里写的默认路径是：

```text
skill-researcher-v0.1/scripts/score.py
```

但仓库实际结构是：

```text
skill-researcher-v0.1/
└── skill-researcher/
    └── scripts/
        └── score.py
```

`run_tests.py` 先核对目录，再按以下顺序动态查找，不猜测、不写死盘符：

1. `<repo-root>/skill-researcher-v0.1/skill-researcher/scripts/score.py`（当前实际位置）
2. `<repo-root>/skill-researcher-v0.1/scripts/score.py`（审查文字里的旧假设；仅作后备）
3. `--score-py PATH` 显式指定

`<repo-root>` 从脚本所在位置向上查找，遇到 `skill-researcher-v0.1` 或 `.git` 为止。找不到时错误信息会列出所有实际查找路径，以及缺少的文件。

## 二、运行方式

```powershell
cd skill-researcher-v0.1/runs/benchmark-01

# 默认：自动定位仓库内的 score.py，输出到 raw/validator_tests/results.json
python raw/validator_tests/run_tests.py

# 显式指定 score.py 和输出
python raw/validator_tests/run_tests.py `
  --score-py skill-researcher-v0.1/skill-researcher/scripts/score.py `
  --out raw/validator_tests/results.json `
  --label current_environment
```

脚本不依赖 `D:\Temp`；`--score-py`、`--out` 都支持任意绝对或相对路径。测试过程只读 `score.py`，不修改它。

## 三、本次实际运行

### 1. 当前机器（Windows，D 盘仓库）

- 命令：`python raw/validator_tests/run_tests.py --out raw/validator_tests/results_current_final.json --label current_environment_final`
- 退出码：`0`
- score.py：`D:\Temp\sr_publish\diaoyan\skill-researcher-v0.1\skill-researcher\scripts\score.py`
- score.py SHA-256：`84151c92190b0c5827bcf72c4d636762c576e2304e8629eb2c595dc7ec3d7a25`
- 结果：**12/12 缺陷复现，0 个未能复现**

### 2. 跨路径模拟（本机 C 盘临时目录）

为了验证“不依赖原 D 盘目录”，把 `run_tests.py` 和 `score.py` 按同样的相对目录结构复制到：

```text
C:\Temp\bench01_crosspath\
└── skill-researcher-v0.1\
    ├── skill-researcher\scripts\score.py
    └── runs\benchmark-01\raw\validator_tests\run_tests.py
```

从副本目录直接运行默认发现（不传 `--score-py`）：

- 退出码：`0`
- 实际解析到的 score.py：`C:\Temp\bench01_crosspath\skill-researcher-v0.1\skill-researcher\scripts\score.py`
- score.py SHA-256：与当前机器相同 `84151c...d7a25`
- 结果：**12/12 缺陷复现，0 个未能复现**

### 3. 第三方机器

**尚未在第三方机器运行。** 上面的 C 盘目录只是本机的跨路径模拟，不是第三方机器测试；不能把它写成“跨机器复现”。`results.json` 中的 `verification_scope.third_party_machine_tested` 为 `false`。

## 四、12 个测试用例

| ID | 测试名称 | 输入条件 | 预期 | 实际 | 退出码 |
|---|---|---|---|---|---:|
| T1 | 行号越界 | `src/foo.py:9999`（文件 3 行） | 拒绝 | `check_ref=True`，放行 | 0 |
| T2 | 行号范围越界 | `src/foo.py:9999-10000` | 拒绝 | `check_ref=True`，放行 | 0 |
| T3 | 0 行 | `src/foo.py:0` | 拒绝 | `check_ref=True`，放行 | 0 |
| T4 | basename 回退 | `docs/README.md:1` | 拒绝 | 按 basename 命中 `README.md`，放行 | 0 |
| T5 | 裸文件名 | `README.md` | 拒绝 | 接受无行号引用 | 0 |
| T6 | 非文件引用 | `facts.entry_points` | 拒绝或单独标注 | 直接放行 | 0 |
| T7 | local_path 缺失 | `Checker(None).check_ref("ghost.py:1")` | 报错/拒绝 | 返回 `True`，fail-open | 0 |
| T8 | AGPL 门槛 | AGPL-3.0、D1=12、D7=8、norm=80 | 不判 A | 返回 `A` | 0 |
| T9 | B 档 | D1=10、D7=8、norm=60、MIT | 能返回 B | 不返回 B | 0 |
| T10 | README-only claim + 无 evidence_level + commit 不一致 | 合成 run：README 自述、无 evidence_level、a/b/c 三个 commit | 拒绝 | `score.py` 退出 0，通过 | 0 |
| T11 | 路径缺失 + ghost 文件 + criteria 不全 + 扣分证据不存在 | 合成 run：`Z:\definitely-missing-bench01`、仅 M1、ghost 文件 | 报错 | `score.py` 退出 0，通过 | 0 |
| T12 | verdict/evidence_level 枚举 | `MadeUpVerdict` / `E9` | 拒绝 | `score.py` 退出 0，通过 | 0 |

完整逐用例字段（`test_name`、`input_condition`、`expected`、`actual`、`exit_code`、`defect_reproduced`、`command`）在 `results.json` 的 `current_environment.cases` 与 `cross_path_simulation.cases` 中。

## 五、results.json 结构

```text
{
  "schema": "benchmark-01-validator-tests/merged-v3",
  "score_py_sha256": "...",
  "current_environment": {
    "environment": { os, platform, python_version, python_executable,
                     is_windows, cwd, script_path, repo_root,
                     score_py_path, score_py_sha256,
                     default_lookup_candidates },
    "cases": [ 12 条，含 test_name/input_condition/expected/actual/exit_code ],
    "summary": { total, defects_reproduced, failed_to_reproduce }
  },
  "cross_path_simulation": { 同上，score_py_path 为 C:\Temp 副本 },
  "verification_scope": {
    "current_machine_test_passed": true,
    "cross_path_simulation_passed": true,
    "third_party_machine_tested": false
  }
}
```

## 六、边界声明

- `score.py` 未被修改；测试前后 SHA-256 相同。
- 12 个测试用例的测试意图与旧版一一对应，没有删减失败用例。
- 本 README 与 `results.json` 只证明“当前机器通过”和“本机跨路径模拟通过”，不证明第三方机器通过。
- 测试 T7/T11 中的 `Z:\definitely-missing-bench01` 是刻意构造的缺失路径输入，不是脚本依赖。
- `run_tests.py` 自身不含 `D:\Temp` 或 `C:\Temp` 常量；副本测试目录仅存在于本次运行的临时位置。
