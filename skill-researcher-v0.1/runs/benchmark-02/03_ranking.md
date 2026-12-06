# 排名与分档

> A=直接使用，B=组合使用（在报告层判定，脚本只给单仓建议），C=改造使用，D=淘汰
> 门槛：A 需 D1≥12 且 D7≥8 且 归一化≥75 且 License 允许且无阻断风险；D1<8 或已归档直接 D

| 排名 | 仓库 | 归一化 | D1 | D7 | License | 建议 | 理由 |
|---|---|---|---|---|---|---|---|
| 1 | xihaian251/experiment-doctor | 77.2 | 3.75 | 8 | Apache-2.0 | **D** | D1=3.8/15 < 8，核心需求对不上 |
| 2 | Project-MONAI/MONAI | 76.8 | 8.25 | 7 | Apache-2.0 | **C** | 未达 A 的全部门槛，按改造处理 |
| 3 | xihaian251/result-doctor | 72.8 | 3.75 | 8 | Apache-2.0 | **D** | D1=3.8/15 < 8，核心需求对不上 |
| 4 | hydra-ecosystem/hydra | 71 | 3 | 8 | MIT | **D** | D1=3.0/15 < 8，核心需求对不上 |
| 5 | MIC-DKFZ/nnUNet | 68.8 | 3.75 | 7 | Apache-2.0 | **D** | D1=3.8/15 < 8，核心需求对不上 |
| 6 | xihaian251/paper-doctor | 68.5 | 1.5 | 8 | Apache-2.0 | **D** | D1=1.5/15 < 8，核心需求对不上 |
| 7 | mlflow/mlflow | 66.8 | 3.75 | 7 | Apache-2.0 | **D** | D1=3.8/15 < 8，核心需求对不上 |
| 8 | Future-House/paper-qa | 62.5 | 1.5 | 6 | Apache-2.0 | **D** | D1=1.5/15 < 8，核心需求对不上 |
| 9 | HiLab-git/PyMIC | 57.8 | 3.75 | 6 | Apache-2.0 | **D** | D1=3.8/15 < 8，核心需求对不上 |
| 10 | PrathamLearnsToCode/paper2code | 56 | 3 | 6 | MIT | **D** | D1=3.0/15 < 8，核心需求对不上 |
| 11 | trapoom555/claude-paperloom | 52 | 3 | 5 | Apache-2.0 | **D** | D1=3.0/15 < 8，核心需求对不上 |
| 12 | SamuelSchmidgall/AgentLaboratory | 41.8 | 3.75 | 5 | MIT | **D** | D1=3.8/15 < 8，核心需求对不上 |

## 同档合并

分差 < 3 视为同档，需用定性理由决胜：xihaian251/experiment-doctor ≈ Project-MONAI/MONAI；xihaian251/result-doctor ≈ hydra-ecosystem/hydra；hydra-ecosystem/hydra ≈ MIC-DKFZ/nnUNet；MIC-DKFZ/nnUNet ≈ xihaian251/paper-doctor；xihaian251/paper-doctor ≈ mlflow/mlflow；HiLab-git/PyMIC ≈ PrathamLearnsToCode/paper2code

## 最低置信维度（结论软肋）

- **xihaian251/experiment-doctor**：E2（5 项：D2,D3,D4,D6,D8）
- **Project-MONAI/MONAI**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **xihaian251/result-doctor**：E2（5 项：D2,D3,D4,D6,D8）
- **hydra-ecosystem/hydra**：E2（5 项：D2,D3,D4,D6,D8）
- **MIC-DKFZ/nnUNet**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **xihaian251/paper-doctor**：E2（5 项：D2,D3,D4,D6,D8）
- **mlflow/mlflow**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **Future-House/paper-qa**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **HiLab-git/PyMIC**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **PrathamLearnsToCode/paper2code**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **trapoom555/claude-paperloom**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **SamuelSchmidgall/AgentLaboratory**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）

> 共 84 个评分维度：E3（实机验证）8 处（xihaian251/experiment-doctor/D5, xihaian251/experiment-doctor/D7, xihaian251/result-doctor/D5, xihaian251/result-doctor/D7, hydra-ecosystem/hydra/D5, hydra-ecosystem/hydra/D7, xihaian251/paper-doctor/D5, xihaian251/paper-doctor/D7），其余按 E2 封顶 90%；E2 共 76 个。分数高不代表「可放心使用」，只代表「证据较多」。