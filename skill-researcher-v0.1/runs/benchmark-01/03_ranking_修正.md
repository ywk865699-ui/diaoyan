# 排名与分档

> A=直接使用，B=组合使用（在报告层判定，脚本只给单仓建议），C=改造使用，D=淘汰
> 门槛：A 需 D1≥12 且 D7≥8 且 归一化≥75 且 License 允许且无阻断风险；D1<8 或已归档直接 D

| 排名 | 仓库 | 归一化 | D1 | D7 | License | 建议 | 理由 |
|---|---|---|---|---|---|---|---|
| 1 | alibaba/open-code-review | 72 | 3.97 | 8 | Apache-2.0 | **D** | D1=4.0/15 < 8，核心需求对不上 |
| 2 | langchain-ai/langgraph | 64.7 | 2.65 | 8 | MIT | **D** | D1=2.7/15 < 8，核心需求对不上；M10=false（无 Windows 专项证据） |
| 3 | The-PR-Agent/pr-agent | 63.9 | 0.88 | 8 | MIT | **D** | D1=0.9/15 < 8，核心需求对不上；M10=false（无 Windows 专项证据） |
| 4 | assafelovic/gpt-researcher | 63 | 3.53 | 8 | Apache-2.0 | **D** | D1=3.5/15 < 8，核心需求对不上 |
| 5 | github/github-mcp-server | 60.5 | 3.97 | 9 | MIT | **D** | D1=4.0/15 < 8，核心需求对不上 |
| 6 | yusufkaraaslan/Skill_Seekers | 52.5 | 3.53 | 7 | MIT | **D** | D1=3.5/15 < 8，核心需求对不上 |
| 7 | stanford-oval/storm | 51.1 | 2.65 | 7 | MIT | **D** | D1=2.6/15 < 8，核心需求对不上 |

## 同档合并

分差 < 3 视为同档，需用定性理由决胜：langchain-ai/langgraph ≈ The-PR-Agent/pr-agent；The-PR-Agent/pr-agent ≈ assafelovic/gpt-researcher；assafelovic/gpt-researcher ≈ github/github-mcp-server；yusufkaraaslan/Skill_Seekers ≈ stanford-oval/storm

## 最低置信维度（结论软肋）

- **alibaba/open-code-review**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **langchain-ai/langgraph**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **The-PR-Agent/pr-agent**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **assafelovic/gpt-researcher**：E1（1 项：D8）
- **github/github-mcp-server**：E1（1 项：D4）
- **yusufkaraaslan/Skill_Seekers**：E2（7 项：D2,D3,D4,D5,D6,D7,D8）
- **stanford-oval/storm**：E1（2 项：D5,D8）

> 共 49 个评分维度：E3（实机验证）0 处，全部维度止于 E2 及以下，分数已按对应等级封顶；E2 共 45 个。分数高不代表「可放心使用」，只代表「证据较多」。