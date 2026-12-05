# 排名与分档

> A=直接使用，B=组合使用（在报告层判定，脚本只给单仓建议），C=改造使用，D=淘汰
> 门槛：A 需 D1≥12 且 D7≥8 且 归一化≥75 且 License 允许且无阻断风险；D1<8 或已归档直接 D

| 排名 | 仓库 | 归一化 | D1 | D7 | License | 建议 | 理由 |
|---|---|---|---|---|---|---|---|
| 1 | NVIDIA/SkillEvaluator | 64.2 | 4.17 | 7 | Apache-2.0 | **D** | D1=4.2/15 < 8，核心需求对不上 |
| 2 | zjunlp/SkillNet | 59.7 | 6.67 | 6 | MIT | **D** | D1=6.7/15 < 8，核心需求对不上 |
| 3 | lingzhi227/agent-research-skills | 52 | 10 | 3 | none | **C** | 总分 52.0（50–75），需改造 |
| 4 | SkillAudit/skillaudit | 43.3 | 3.33 | 2 | Apache-2.0 | **D** | D1=3.3/15 < 8，核心需求对不上 |
| 5 | py-sit/github-search-skill | 42.2 | 9.17 | 5 | none | **D** | 总分 42.2 < 50 |
| 6 | huggingface/upskill | 40.8 | 0.83 | 4 | Apache-2.0 | **D** | D1=0.8/15 < 8，核心需求对不上 |

## 同档合并

分差 < 3 视为同档，需用定性理由决胜：SkillAudit/skillaudit ≈ py-sit/github-search-skill；py-sit/github-search-skill ≈ huggingface/upskill

## 最低置信维度（结论软肋）

- **NVIDIA/SkillEvaluator**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **zjunlp/SkillNet**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **lingzhi227/agent-research-skills**：E2（6 项：D2,D3,D4,D6,D7,D8）
- **SkillAudit/skillaudit**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **py-sit/github-search-skill**：E2（6 项：D2,D3,D4,D6,D7,D8）
- **huggingface/upskill**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）

> 共 42 个评分维度：E3（实机验证）2 处（lingzhi227/agent-research-skills/D5, py-sit/github-search-skill/D5），其余按 E2 封顶 90%；E2 共 40 个。分数高不代表「可放心使用」，只代表「证据较多」。