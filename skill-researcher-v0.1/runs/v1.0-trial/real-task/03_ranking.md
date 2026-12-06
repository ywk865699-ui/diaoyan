# 排名与分档

> A=直接使用，B=组合使用（在报告层判定，脚本只给单仓建议），C=改造使用，D=淘汰
> 门槛：A 需 D1≥12 且 D7≥8 且 归一化≥75 且 License 允许且无阻断风险；D1<8 或已归档直接 D

| 排名 | 仓库 | 归一化 | D1 | D7 | License | 建议 | 理由 |
|---|---|---|---|---|---|---|---|
| 1 | PyCQA/pyflakes | 84.5 | 15 | 9 | MIT | **A** | 总分 84.5、D1 15.0、D7 9、License mit |
| 2 | PyCQA/flake8 | 79 | 15 | 8 | MIT | **A** | 总分 79.0、D1 15.0、D7 8、License mit |
| 3 | PyCQA/autoflake | 70.4 | 10.91 | 8 | MIT | **C** | 总分 70.4（50–75），需改造 |

## 同档合并

分差 < 3 视为同档，需用定性理由决胜：无

## 最低置信维度（结论软肋）

- **PyCQA/pyflakes**：E2（5 项：D2,D3,D6,D7,D8）
- **PyCQA/flake8**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **PyCQA/autoflake**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）

> 共 21 个评分维度：E3（有 scope/exit 的实机验证）2 处（PyCQA/pyflakes/D4, PyCQA/pyflakes/D5），其余按 E2 封顶 90%；E2 共 19 个。分数高不代表「可放心使用」，只代表「证据较多」。