# 统一评分表

> 生成时间：2026-12-06T16:56:25+08:00　口径：references/scoring-rubric.md v1
> 候选数：12　排序依据：归一化总分

## 1. 总分

| 排名 | 仓库 | 总分 | 归一化 | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | 证据覆盖率 | 最低置信维度 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [xihaian251/experiment-doctor](https://github.com/xihaian251/experiment-doctor) | 77.25/100 | 77.2 | 3.75 | 13 | 13.5 | 13 | 15 | 7 | 8 | 4 | 100% | E2（5 项：D2,D3,D4,D6,D8） |
| 2 | [Project-MONAI/MONAI](https://github.com/Project-MONAI/MONAI) | 76.75/100 | 76.8 | 8.25 | 12 | 13.5 | 12 | 12 | 9 | 7 | 3 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 3 | [xihaian251/result-doctor](https://github.com/xihaian251/result-doctor) | 72.75/100 | 72.8 | 3.75 | 12 | 13 | 13 | 13 | 6 | 8 | 4 | 100% | E2（5 项：D2,D3,D4,D6,D8） |
| 4 | [hydra-ecosystem/hydra](https://github.com/hydra-ecosystem/hydra) | 71/100 | 71 | 3 | 11 | 12 | 11 | 13 | 9 | 8 | 4 | 100% | E2（5 项：D2,D3,D4,D6,D8） |
| 5 | [MIC-DKFZ/nnUNet](https://github.com/MIC-DKFZ/nnUNet) | 68.75/100 | 68.8 | 3.75 | 12 | 13 | 10 | 11 | 9 | 7 | 3 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 6 | [xihaian251/paper-doctor](https://github.com/xihaian251/paper-doctor) | 68.5/100 | 68.5 | 1.5 | 11 | 13 | 13 | 12 | 6 | 8 | 4 | 100% | E2（5 项：D2,D3,D4,D6,D8） |
| 7 | [mlflow/mlflow](https://github.com/mlflow/mlflow) | 66.75/100 | 66.8 | 3.75 | 12 | 13 | 11 | 8 | 9 | 7 | 3 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 8 | [Future-House/paper-qa](https://github.com/Future-House/paper-qa) | 62.5/100 | 62.5 | 1.5 | 11 | 12 | 12 | 9 | 8 | 6 | 3 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 9 | [HiLab-git/PyMIC](https://github.com/HiLab-git/PyMIC) | 57.75/100 | 57.8 | 3.75 | 10 | 12 | 9 | 9 | 5 | 6 | 3 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 10 | [PrathamLearnsToCode/paper2code](https://github.com/PrathamLearnsToCode/paper2code) | 56/100 | 56 | 3 | 8 | 10 | 11 | 8 | 7 | 6 | 3 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 11 | [trapoom555/claude-paperloom](https://github.com/trapoom555/claude-paperloom) | 52/100 | 52 | 3 | 8 | 10 | 11 | 6 | 6 | 5 | 3 | 80% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 12 | [SamuelSchmidgall/AgentLaboratory](https://github.com/SamuelSchmidgall/AgentLaboratory) | 41.75/100 | 41.8 | 3.75 | 8 | 9 | 7 | 4 | 3 | 5 | 2 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |

## 2. 逐项依据

### xihaian251/experiment-doctor — 原始分 77.25 / 归一化 77.2（`3d1adc2ed5`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.75/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 13/15 | E2 | 13/15 | `src/experiment_doctor/v1/run/runner.py:168-240`<br>捕获/审计闭环清楚；未接真实训练。 | -2 捕获/审计闭环清楚；未接真实训练。 | medium |
| D3 源码审查能力 | 14/15 | E2 | 13.5/15 | `src/experiment_doctor/v1/run/runner.py:1-7`<br>`src/experiment_doctor/v1/verify/checks.py:119-180`<br>核心是实际代码与确定性检查。 | -1 核心是实际代码与确定性检查。 | medium |
| D4 证据可靠性 | 13/15 | E2 | 13/15 | `src/experiment_doctor/v1/verify/checks.py:35-180`<br>hash/路径/artifact 证据可复核。 | -2 hash/路径/artifact 证据可复核。 | medium |
| D5 实际执行与验证能力 | 15/15 | E3 | 15/15 | `README.md:1-180`<br>212 tests + 本机 demo V001–V006 全 PASS。 | — | high |
| D6 持续迭代能力 | 7/10 | E2 | 7/10 | `README.md:1-180`<br>2026-09-27 提交，仍新；版本迭代需观察。 | -3 2026-09-27 提交，仍新；版本迭代需观察。 | medium |
| D7 WorkBuddy 适配性 | 8/10 | E3 | 8/10 | `pyproject.toml:1-40`<br>Windows Python 3.13 下安装依赖并实跑成功。 | -2 Windows Python 3.13 下安装依赖并实跑成功。 | high |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `LICENSE`<br>Apache-2.0；capture wrapper 本身攻击面小。 | -1 Apache-2.0；capture wrapper 本身攻击面小。 | medium |

> 备注：实验证据层核心；与 MLflow 互补。

### Project-MONAI/MONAI — 原始分 76.75 / 归一化 76.8（`f300d3def2`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 8.25/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 12/15 | E2 | 12/15 | `monai/bundle/__init__.py:14-46`<br>Bundle/ConfigParser/网络注册形成可组合结构；未执行。 | -3 Bundle/ConfigParser/网络注册形成可组合结构；未执行。 | medium |
| D3 源码审查能力 | 14/15 | E2 | 13.5/15 | `monai/bundle/config_parser.py:14-240`<br>`monai/bundle/workflows.py:578-712`<br>配置解析和 workflow 生命周期是真实实现，不是 README。 | -1 配置解析和 workflow 生命周期是真实实现，不是 README。 | medium |
| D4 证据可靠性 | 12/15 | E2 | 12/15 | `monai/bundle/scripts.py:938-1068`<br>bundle 有配置与元数据校验入口；本轮未跑。 | -3 bundle 有配置与元数据校验入口；本轮未跑。 | medium |
| D5 实际执行与验证能力 | 12/15 | E2 | 12/15 | `monai/bundle/scripts.py:1068-1100`<br>`tests/__init__.py`<br>959 个测试文件，未执行；无本机 torch。 | -3 959 个测试文件，未执行；无本机 torch。 | medium |
| D6 持续迭代能力 | 9/10 | E2 | 9/10 | `README.md:20-104`<br>2026-12-01 仍有提交，生态活跃。 | -1 2026-12-01 仍有提交，生态活跃。 | medium |
| D7 WorkBuddy 适配性 | 7/10 | E2 | 7/10 | `pyproject.toml:16-47`<br>Windows 可用但依赖 torch>=2.12.1；本机未装。 | -3 Windows 可用但依赖 torch>=2.12.1；本机未装。 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `LICENSE`<br>Apache-2.0；大依赖与供应链需锁定版本。 | -2 Apache-2.0；大依赖与供应链需锁定版本。 | medium |

> 备注：模块运行时/配置组合的最强候选；需要 torch 环境才能落地。

### xihaian251/result-doctor — 原始分 72.75 / 归一化 72.8（`1a7bc184d0`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.75/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 12/15 | E2 | 12/15 | `src/result_doctor/rules.py:825-828`<br>规则/CLI 清楚；未接真实结果。 | -3 规则/CLI 清楚；未接真实结果。 | medium |
| D3 源码审查能力 | 13/15 | E2 | 13/15 | `src/result_doctor/manifest.py:135-247`<br>manifest→bundle→rule 是真实数据流。 | -2 manifest→bundle→rule 是真实数据流。 | medium |
| D4 证据可靠性 | 13/15 | E2 | 13/15 | `src/result_doctor/manifest.py:135-247`<br>artifact 存在性与逐规则 finding 可核。 | -2 artifact 存在性与逐规则 finding 可核。 | medium |
| D5 实际执行与验证能力 | 13/15 | E3 | 13/15 | `README.md:1-147`<br>fixture CLI exit 0；完整测试有 3 个 fixture 失败已定位。 | -2 fixture CLI exit 0；完整测试有 3 个 fixture 失败已定位。 | high |
| D6 持续迭代能力 | 6/10 | E2 | 6/10 | `README.md:1-147`<br>2026-09-28 提交，较新但项目小。 | -4 2026-09-28 提交，较新但项目小。 | medium |
| D7 WorkBuddy 适配性 | 8/10 | E3 | 8/10 | `pyproject.toml:1-40`<br>Windows 下 fixture 实跑成功。 | -2 Windows 下 fixture 实跑成功。 | high |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `LICENSE`<br>Apache-2.0；只读审计，风险低。 | -1 Apache-2.0；只读审计，风险低。 | medium |

> 备注：结果审计层；与 Experiment Doctor 的 bundle 对接。

### hydra-ecosystem/hydra — 原始分 71 / 归一化 71（`975652a792`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 11/15 | E2 | 11/15 | `hydra/_internal/config_loader_impl.py:406-440`<br>默认列表/覆盖机制完整，实际 multirun 已跑。 | -4 默认列表/覆盖机制完整，实际 multirun 已跑。 | medium |
| D3 源码审查能力 | 12/15 | E2 | 12/15 | `hydra/_internal/defaults_list.py:891-914`<br>`hydra/compose.py:9-45`<br>组合核心是真实代码。 | -3 组合核心是真实代码。 | medium |
| D4 证据可靠性 | 11/15 | E2 | 11/15 | `hydra/main.py:16-52`<br>每个 run 保存 .hydra 配置；不保存实验结果。 | -4 每个 run 保存 .hydra 配置；不保存实验结果。 | medium |
| D5 实际执行与验证能力 | 13/15 | E3 | 13/15 | `hydra/main.py:16-52`<br>4 个组合实跑成功；未接真实训练。 | -2 4 个组合实跑成功；未接真实训练。 | high |
| D6 持续迭代能力 | 9/10 | E2 | 9/10 | `README.md:1-80`<br>2026-12-06 仍有提交，维护活跃。 | -1 2026-12-06 仍有提交，维护活跃。 | medium |
| D7 WorkBuddy 适配性 | 8/10 | E3 | 8/10 | `pyproject.toml:1-100`<br>Windows pip 安装并实跑成功。 | -2 Windows pip 安装并实跑成功。 | high |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `LICENSE`<br>MIT；配置注入需要限制不可信 config。 | -1 MIT；配置注入需要限制不可信 config。 | medium |

> 备注：配置层直接采用；不是模块池。

### MIC-DKFZ/nnUNet — 原始分 68.75 / 归一化 68.8（`fa7502514f`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.75/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 12/15 | E2 | 12/15 | `pyproject.toml:63-91`<br>入口多且覆盖完整训练生命周期；未实际执行。 | -3 入口多且覆盖完整训练生命周期；未实际执行。 | medium |
| D3 源码审查能力 | 13/15 | E2 | 13/15 | `nnunetv2/training/nnUNetTrainer/nnUNetTrainer.py:355-376`<br>`nnunetv2/evaluation/evaluate_predictions.py:177-198`<br>核心训练/评估逻辑可读，Windows 分支有明确处理。 | -2 核心训练/评估逻辑可读，Windows 分支有明确处理。 | medium |
| D4 证据可靠性 | 10/15 | E2 | 10/15 | `nnunetv2/training/nnUNetTrainer/nnUNetTrainer.py:712-747`<br>固定 split 与评估指标可核；实验记录/失败管理不足。 | -5 固定 split 与评估指标可核；实验记录/失败管理不足。 | medium |
| D5 实际执行与验证能力 | 11/15 | E2 | 11/15 | `nnunetv2/tests/test_do_split.py`<br>`nnunetv2/tests/test_evaluate_predictions.py`<br>有 65 个测试文件，但本机未安装依赖、未执行。 | -4 有 65 个测试文件，但本机未安装依赖、未执行。 | medium |
| D6 持续迭代能力 | 9/10 | E2 | 9/10 | `README.md:1-88`<br>2026-12-04 仍有提交，维护活跃；无正式 release 说明。 | -1 2026-12-04 仍有提交，维护活跃；无正式 release 说明。 | medium |
| D7 WorkBuddy 适配性 | 7/10 | E2 | 7/10 | `documentation/getting-started/installation-and-setup.md:8-10`<br>`documentation/getting-started/installation-and-setup.md:98-104`<br>Windows 文档明确，但 torch/3D 训练对 6GB 显存压力大。 | -3 Windows 文档明确，但 torch/3D 训练对 6GB 显存压力大。 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `SECURITY.md:1-20`<br>Apache-2.0；风险扫描有 subprocess/eval 命中，需限定在可信数据与命令。 | -2 Apache-2.0；风险扫描有 subprocess/eval 命中，需限定在可信数据与命令。 | medium |

> 备注：基线引擎首选；不把安装文档当成实机跑通。

### xihaian251/paper-doctor — 原始分 68.5 / 归一化 68.5（`ad73389372`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 1.5/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 11/15 | E2 | 11/15 | `src/paper_doctor/rules.py:43-70`<br>claim/evidence/verdict 结构完整；未接真实论文。 | -4 claim/evidence/verdict 结构完整；未接真实论文。 | medium |
| D3 源码审查能力 | 13/15 | E2 | 13/15 | `src/paper_doctor/audit.py:1-120`<br>`src/paper_doctor/latex_index.py:1-100`<br>规则与 LaTeX 索引是实际代码。 | -2 规则与 LaTeX 索引是实际代码。 | medium |
| D4 证据可靠性 | 13/15 | E2 | 13/15 | `src/paper_doctor/rules.py:43-70`<br>claim 到证据的 finding 可复核。 | -2 claim 到证据的 finding 可复核。 | medium |
| D5 实际执行与验证能力 | 12/15 | E3 | 12/15 | `README.md:1-160`<br>quickstart 实跑 exit 0；完整测试受 corpus 缺失影响。 | -3 quickstart 实跑 exit 0；完整测试受 corpus 缺失影响。 | high |
| D6 持续迭代能力 | 6/10 | E2 | 6/10 | `README.md:1-160`<br>2026-09-29 提交，较新。 | -4 2026-09-29 提交，较新。 | medium |
| D7 WorkBuddy 适配性 | 8/10 | E3 | 8/10 | `pyproject.toml:1-40`<br>Windows 下 quickstart 实跑成功。 | -2 Windows 下 quickstart 实跑成功。 | high |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `LICENSE`<br>Apache-2.0；只读审计。 | -1 Apache-2.0；只读审计。 | medium |

> 备注：论文 claim 审计层；与 Result Doctor 共享 evidence-first 思路。

### mlflow/mlflow — 原始分 66.75 / 归一化 66.8（`e794190423`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.75/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 12/15 | E2 | 12/15 | `mlflow/tracking/client.py:609-690`<br>tracking API 完整；本机未跑通。 | -3 tracking API 完整；本机未跑通。 | medium |
| D3 源码审查能力 | 13/15 | E2 | 13/15 | `mlflow/tracking/fluent.py:449-530`<br>`mlflow/tracking/client.py:3996-4060`<br>run/metric/artifact/search 都是实际实现。 | -2 run/metric/artifact/search 都是实际实现。 | medium |
| D4 证据可靠性 | 11/15 | E2 | 11/15 | `mlflow/tracking/client.py:3996-4060`<br>run 元数据可检索；实验证据仍需外部审计。 | -4 run 元数据可检索；实验证据仍需外部审计。 | medium |
| D5 实际执行与验证能力 | 8/15 | E2 | 8/15 | `mlflow/tracking/fluent.py:1144-1190`<br>本机 SQLite model registry 失败；未完成 E3。 | -7 本机 SQLite model registry 失败；未完成 E3。 | medium |
| D6 持续迭代能力 | 9/10 | E2 | 9/10 | `README.md:1-80`<br>2026-12-06 仍有提交，活跃。 | -1 2026-12-06 仍有提交，活跃。 | medium |
| D7 WorkBuddy 适配性 | 7/10 | E2 | 7/10 | `pyproject.toml:9-40`<br>OS Independent，但本机需要 server/registry 配置。 | -3 OS Independent，但本机需要 server/registry 配置。 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `LICENSE`<br>Apache-2.0；server 暴露面与认证需配置。 | -2 Apache-2.0；server 暴露面与认证需配置。 | medium |

> 备注：追踪层选型；不把本机失败写成源码不可用。

### Future-House/paper-qa — 原始分 62.5 / 归一化 62.5（`c692d0dfea`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 1.5/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 11/15 | E2 | 11/15 | `src/paperqa/agents/tools.py:109-314`<br>agent tool 接口完整；依赖外部 LLM。 | -4 agent tool 接口完整；依赖外部 LLM。 | medium |
| D3 源码审查能力 | 12/15 | E2 | 12/15 | `src/paperqa/types.py:238-286`<br>`src/paperqa/core.py:178-260`<br>Context/score/citation 有真实实现。 | -3 Context/score/citation 有真实实现。 | medium |
| D4 证据可靠性 | 12/15 | E2 | 12/15 | `src/paperqa/agents/tools.py:279-311`<br>证据对象可追溯；不生成方法模块。 | -3 证据对象可追溯；不生成方法模块。 | medium |
| D5 实际执行与验证能力 | 9/15 | E2 | 9/15 | `tests/test_agents.py:1-80`<br>90 个测试文件，未执行。 | -6 90 个测试文件，未执行。 | medium |
| D6 持续迭代能力 | 8/10 | E2 | 8/10 | `README.md:1-60`<br>2026-11-30 仍有提交，活跃。 | -2 2026-11-30 仍有提交，活跃。 | medium |
| D7 WorkBuddy 适配性 | 6/10 | E2 | 6/10 | `pyproject.toml:1-100`<br>需要 LLM key 与网络；WorkBuddy 需代理/密钥管理。 | -4 需要 LLM key 与网络；WorkBuddy 需代理/密钥管理。 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `LICENSE`<br>Apache-2.0；外部 API 数据外发是主要风险。 | -2 Apache-2.0；外部 API 数据外发是主要风险。 | medium |

> 备注：Context 证据模型可参考；不作为主路径。

### HiLab-git/PyMIC — 原始分 57.75 / 归一化 57.8（`aa3ef62c8e`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.75/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 10/15 | E2 | 10/15 | `pymic/net_run/train.py:47-80`<br>配置驱动训练/推理链路清楚；未执行。 | -5 配置驱动训练/推理链路清楚；未执行。 | medium |
| D3 源码审查能力 | 12/15 | E2 | 12/15 | `pymic/net_run/agent_seg.py:35-143`<br>`pymic/net_run/agent_abstract.py:13-74`<br>网络/损失/变换/seed 都是实际代码。 | -3 网络/损失/变换/seed 都是实际代码。 | medium |
| D4 证据可靠性 | 9/15 | E2 | 9/15 | `pymic/net_run/predict.py:41-66`<br>配置回写与日志可核；实验级证据不足。 | -6 配置回写与日志可核；实验级证据不足。 | medium |
| D5 实际执行与验证能力 | 9/15 | E2 | 9/15 | `tests/__init__.py`<br>24 个测试文件，未执行；依赖未装。 | -6 24 个测试文件，未执行；依赖未装。 | medium |
| D6 持续迭代能力 | 5/10 | E2 | 5/10 | `README.md:1-40`<br>2026-04-30 后无新提交，维护节奏偏慢。 | -5 2026-04-30 后无新提交，维护节奏偏慢。 | medium |
| D7 WorkBuddy 适配性 | 6/10 | E2 | 6/10 | `setup.py:35-41`<br>Windows 可 pip 但 Python 2 classifier/旧依赖存在兼容风险。 | -4 Windows 可 pip 但 Python 2 classifier/旧依赖存在兼容风险。 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `LICENSE`<br>Apache-2.0；旧依赖需要安全扫描。 | -2 Apache-2.0；旧依赖需要安全扫描。 | medium |

> 备注：适合借配置字典映射；不建议直接替换 nnU-Net。

### PrathamLearnsToCode/paper2code — 原始分 56 / 归一化 56（`96ba0796f5`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 8/15 | E2 | 8/15 | `skills/paper2code/SKILL.md:49-76`<br>阶段编排是 prompt/文档驱动，脚本只覆盖前两步。 | -7 阶段编排是 prompt/文档驱动，脚本只覆盖前两步。 | medium |
| D3 源码审查能力 | 10/15 | E2 | 10/15 | `skills/paper2code/scripts/fetch_paper.py:274-336`<br>`skills/paper2code/scripts/extract_structure.py:21-195`<br>抽取脚本真实；贡献识别/生成仍靠 LLM。 | -5 抽取脚本真实；贡献识别/生成仍靠 LLM。 | medium |
| D4 证据可靠性 | 11/15 | E2 | 11/15 | `skills/paper2code/pipeline/04_code_generation.md:47-314`<br>引用锚定与未指定标记设计强；无自动核验。 | -4 引用锚定与未指定标记设计强；无自动核验。 | medium |
| D5 实际执行与验证能力 | 8/15 | E2 | 8/15 | `skills/paper2code/scripts/extract_structure.py:21-195`<br>抽取脚本 E3；完整 pipeline 未跑。 | -7 抽取脚本 E3；完整 pipeline 未跑。 | medium |
| D6 持续迭代能力 | 7/10 | E2 | 7/10 | `README.md:1-80`<br>2026-11-10 有提交，但无 tests。 | -3 2026-11-10 有提交，但无 tests。 | medium |
| D7 WorkBuddy 适配性 | 6/10 | E2 | 6/10 | `skills/paper2code/SKILL.md:25-30`<br>需要 Bash/pip 与 LLM；WorkBuddy 适配需包装。 | -4 需要 Bash/pip 与 LLM；WorkBuddy 适配需包装。 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `LICENSE`<br>MIT；LLM 生成代码有安全/正确性风险。 | -2 MIT；LLM 生成代码有安全/正确性风险。 | medium |

> 备注：借五阶段与歧义/引用协议，不直接执行生成代码。

### trapoom555/claude-paperloom — 原始分 52 / 归一化 52（`b94a893113`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 8/15 | E2 | 8/15 | `docs/architecture.md:3-72`<br>agent 流水线清楚，但依赖 Claude Code。 | -7 agent 流水线清楚，但依赖 Claude Code。 | medium |
| D3 源码审查能力 | 10/15 | E2 | 10/15 | `scripts/lint.py:1-140`<br>`scripts/assemble_finding.py:1-160`<br>脚本是真实实现；核心抽取仍靠 LLM。 | -5 脚本是真实实现；核心抽取仍靠 LLM。 | medium |
| D4 证据可靠性 | 11/15 | E2 | 11/15 | `templates/finding.md:1-60`<br>atomic finding + evidence 字段可追溯。 | -4 atomic finding + evidence 字段可追溯。 | medium |
| D5 实际执行与验证能力 | 6/15 | E2 | 6/15 | `README.md:1-92`<br>无 tests，未运行。 | -9 无 tests，未运行。 | medium |
| D6 持续迭代能力 | 6/10 | E2 | 6/10 | `README.md:1-92`<br>2026-04-28 提交，维护一般。 | -4 2026-04-28 提交，维护一般。 | medium |
| D7 WorkBuddy 适配性 | 5/10 | E2 | 5/10 | `README.md:1-92`<br>Claude Code plugin，不是 WorkBuddy 入口。 | -5 Claude Code plugin，不是 WorkBuddy 入口。 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `LICENSE.txt`<br>Apache-2.0；LLM 输出仍需人工核。 | -2 Apache-2.0；LLM 输出仍需人工核。 | medium |

> 备注：只借 finding/edge 模型；不直接安装。

### SamuelSchmidgall/AgentLaboratory — 原始分 41.75 / 归一化 41.8（`d9017d90e3`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.75/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 8/15 | E2 | 8/15 | `ai_lab_repo.py:60-65`<br>阶段编排存在，但依赖强 LLM 与自动执行。 | -7 阶段编排存在，但依赖强 LLM 与自动执行。 | medium |
| D3 源码审查能力 | 9/15 | E2 | 9/15 | `ai_lab_repo.py:310-341`<br>`tools.py:292-325`<br>状态/执行逻辑真实；无隔离。 | -6 状态/执行逻辑真实；无隔离。 | medium |
| D4 证据可靠性 | 7/15 | E2 | 7/15 | `ai_lab_repo.py:106-113`<br>checkpoint 可恢复；证据/审计弱。 | -8 checkpoint 可恢复；证据/审计弱。 | medium |
| D5 实际执行与验证能力 | 4/15 | E2 | 4/15 | `README.md:1-160`<br>无 tests，未执行。 | -11 无 tests，未执行。 | medium |
| D6 持续迭代能力 | 3/10 | E2 | 3/10 | `README.md:1-160`<br>最后提交 2025-08-20，维护停滞。 | -7 最后提交 2025-08-20，维护停滞。 | medium |
| D7 WorkBuddy 适配性 | 5/10 | E2 | 5/10 | `requirements.txt:1-80`<br>依赖/执行环境重；WorkBuddy 接入风险高。 | -5 依赖/执行环境重；WorkBuddy 接入风险高。 | medium |
| D8 安全性与维护性 | 2/5 | E2 | 2/5 | `tools.py:292-325`<br>同进程 exec + pickle，安全阻断。 | -3 同进程 exec + pickle，安全阻断。 | medium |

> 备注：只作阶段状态/人工检查点的反例；不采纳代码。

## 3. 覆盖率

| 仓库 | 证据覆盖率 | 关键文件命中率 | 入口脚本执行率 | 未验证事项数 | 入口脚本 | 成功执行(含非入口) |
|---|---|---|---|---|---|---|
| xihaian251/experiment-doctor | 100% (5/5) | 25% (3/12) | 0% (0/7) | 2 | 7 | 2 |
| Project-MONAI/MONAI | 100% (5/5) | 8% (1/12) | 0% (0/5) | 3 | 5 | 1 |
| xihaian251/result-doctor | 100% (5/5) | 42% (5/12) | 0% (0/7) | 2 | 7 | 1 |
| hydra-ecosystem/hydra | 100% (5/5) | 17% (2/12) | 0% (0/6) | 2 | 6 | 1 |
| MIC-DKFZ/nnUNet | 100% (5/5) | 17% (2/12) | 0% (0/5) | 3 | 5 | 1 |
| xihaian251/paper-doctor | 100% (5/5) | 42% (5/12) | 0% (0/7) | 3 | 7 | 1 |
| mlflow/mlflow | 100% (4/4) | 50% (2/4) | 0% (0/1) | 3 | 1 | 0 |
| Future-House/paper-qa | 100% (5/5) | 25% (3/12) | 0% (0/7) | 3 | 7 | 1 |
| HiLab-git/PyMIC | 100% (5/5) | 9% (1/11) | 0% (0/1) | 3 | 1 | 1 |
| PrathamLearnsToCode/paper2code | 100% (6/6) | 29% (2/7) | 100% (0/0) | 3 | 0 | 1 |
| trapoom555/claude-paperloom | 80% (4/5) | 25% (3/12) | 0% (0/6) | 3 | 6 | 1 |
| SamuelSchmidgall/AgentLaboratory | 100% (6/6) | 36% (4/11) | 0% (0/6) | 3 | 6 | 1 |

> 覆盖率衡量“我们知道多少”，不衡量“它有多好”。覆盖率低的高分必须视为低置信结论。
> 关键文件命中率 = 已读文件 ∩ facts.key_files / key_files；入口脚本执行率按命令中的脚本名与实际入口匹配，非入口脚本的成功执行只计入末列。
