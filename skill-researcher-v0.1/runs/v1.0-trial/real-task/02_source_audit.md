# 源码审查记录

- 审查方式：浅克隆 → `scripts/audit_repo.py` 生成 facts → 只读源码 → 主张台账
- 源代码快照：`evidence/source/<owner>__<repo>/`（仅保存被引用文件，行号与 commit 一致）
- 审查范围：3 个短名单仓库；未对所有 22 个候选做源码审查（轻量模式）

## 1. PyCQA/pyflakes

- commit：`5324946c5d8602697f5df6d98ad162920b3e5d61`
- 规模：35 个文件 / 10,300 行；15 个测试文件；MIT
- 读过的文件：`pyflakes/api.py`、`pyflakes/checker.py`、`pyflakes/__main__.py`、`setup.py`、`pyflakes/test/test_imports.py`、`raw/sample_unused.py`

| 主张 | 判定 | 证据 |
|---|---|---|
| 未使用 import 由 `Importation`/`UnusedImport` 报告 | Confirmed | `pyflakes/checker.py:876-885` |
| 未定义名称由 `UndefinedName` 报告 | Confirmed | `pyflakes/checker.py:1110-1114` |
| 控制台入口为 `pyflakes = pyflakes.api:main` | Confirmed | `setup.py:14-17` |
| CLI 支持多个路径并递归检查 | Confirmed | `pyflakes/api.py:115-135` |
| 测试覆盖未使用 import 场景 | Confirmed（测试存在） | `pyflakes/test/test_imports.py:109-124` |
| 许可证为 MIT | Confirmed | `LICENSE:1-5` |

真实执行（E3）：

```text
cd D:\Temp\sr_v1_task\clones\PyCQA__pyflakes
python -m pyflakes D:\Temp\sr_publish\diaoyan\skill-researcher-v0.1\runs\v1.0-trial\real-task\evidence\source\PyCQA__pyflakes\raw\sample_unused.py
exit=1
sample_unused.py:1:1: 'os' imported but unused
sample_unused.py:2:1: 'sys' imported but unused
sample_unused.py:5:12: undefined name 'undefined_name'
```

原始输出：`evidence/source/PyCQA__pyflakes/raw/pyflakes_e3.txt`  
命令记录：`evidence/source/PyCQA__pyflakes/raw/pyflakes_e3_command.txt`  
退出码：`evidence/source/PyCQA__pyflakes/raw/pyflakes_e3_exit.txt`

说明：退出码 1 是“发现告警”，不是测试失败；这只验证了最小样例，不代表完整测试套件通过。

## 2. PyCQA/flake8

- commit：`1a50f8923b5aec2bef0f3e5ee84cf78ffc821fd5`
- 规模：218 个文件 / 10,443 行；39 个测试文件；MIT
- 读过的文件：`src/flake8/main/cli.py`、`src/flake8/plugins/pyflakes.py`、`src/flake8/checker.py`、`src/flake8/discover_files.py`、`setup.cfg`、`tests/integration/plugins/test_pyflakes.py`

| 主张 | 判定 | 证据 |
|---|---|---|
| 通过 `FlakesChecker` 复用 pyflakes | Confirmed | `src/flake8/plugins/pyflakes.py:70-90` |
| 插件通过 `F = flake8.plugins.pyflakes:FlakesChecker` 注册 | Confirmed | `setup.cfg:40-43` |
| 控制台入口为 `flake8 = flake8.main.cli:main` | Confirmed | `setup.cfg:41-42` |
| CLI 入口创建 Application 并返回退出码 | Confirmed | `src/flake8/main/cli.py:10-24` |
| 目录通过 `os.walk` 递归展开 | Confirmed | `src/flake8/discover_files.py:30-50` |
| 集成测试含 F821 未定义名称断言 | Confirmed（测试存在） | `tests/integration/plugins/test_pyflakes.py:6-19` |
| 许可证为 MIT | Confirmed | `LICENSE:1-5` |

未执行：本轮没有安装 flake8 依赖，也没有运行 CLI 或测试。测试源码只证明测试存在，不等于测试通过；D5 保持 E2。

## 3. PyCQA/autoflake

- commit：`8b019503c6fdb4e59df8293ec7d3115b4ebaec0b`
- 规模：17 个文件 / 6,062 行；2 个测试文件；MIT
- 读过的文件：`autoflake.py`、`pyproject.toml`、`test_autoflake.py`

| 主张 | 判定 | 证据 |
|---|---|---|
| `filter_code` 基于 pyflakes 消息移除未使用 import | Confirmed | `autoflake.py:563-610` |
| CLI 提供 `--check` / `--check-diff` | Confirmed | `autoflake.py:1358-1390` |
| 入口为 `autoflake = autoflake:main` | Confirmed | `pyproject.toml:21-30` |
| 支持递归和 in-place | Confirmed | `autoflake.py:1177-1186` |
| 测试覆盖 `fix_code` 移除未使用 import | Confirmed（测试存在） | `test_autoflake.py:50-60` |
| 许可证为 MIT | Confirmed | `LICENSE:1-5` |

未执行：没有安装依赖、没有运行 autoflake，也没有验证 `--check` 的实际退出码；D5 保持 E2。

## 4. 未进入深审

- `astral-sh/ruff`：facts 显示 9,742 个文件、约 1,537,409 行、2,610 个测试文件；轻量模式明确不把这种规模放进 3–5 个深审对象。没有为它写 review 或 score。
- `PyCQA/flake8-bugbear`、`wemake-services/wemake-python-styleguide`：扩展型检查器，范围大于本任务，留作后续需求扩展。
- `Apakottur/unref`：查未使用代码，不查未使用 import；不进入本轮短名单。

## 5. 结论边界

- 本轮只有 `pyflakes` 有 E3 运行记录。
- `flake8`、`autoflake` 的结论是静态源码审查，不能写成“已运行”或“测试通过”。
- 没有对任何仓库执行完整测试套件。
- 没有检查 CVE、issue 响应时间、PyPI 下载量或长期维护承诺。
