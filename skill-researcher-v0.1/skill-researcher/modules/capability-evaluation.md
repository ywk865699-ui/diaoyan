# 模块 4 · 能力评估与统一评分

**产出**：`scores/<owner>__<repo>.json`（你的判断）、`03_evaluation.md`、`03_ranking.md`（脚本生成）
**目的**：把审查结果压成可比较的数字，且**数字不能超过证据能支撑的高度**。

口径见 `references/scoring-rubric.md`；执行细节在这里。

## 一、打分顺序（不要颠倒）

1. **先定证据等级**：对每个维度，问"我手上最强的证据是什么？"→ E0/E1/E2/E3。
2. **再给原始分**：按锚点给 0–max 的整数，写清扣分理由。
3. **让脚本封顶**：最终分 = min(原始分, max × cap[等级])。
4. **最后看总分**：不要一边打一边瞄总分，那会诱导"凑分"。

## 二、`scores/<owner>__<repo>.json` 格式

```json
{
  "repo": "owner/name",
  "commit": "abc1234",
  "criteria_hits": [
    {"id": "M1", "text": "无 Docker 可跑", "weight": 3, "met": true, "evidence": "pyproject.toml:1-40"},
    {"id": "S1", "text": "支持增量更新", "weight": 1, "met": false, "evidence": "grep incremental src/ 无命中"}
  ],
  "dimensions": [
    {"id": "D2", "raw": 9, "level": "E2",
     "evidence": ["scripts/search.py:41-120", "SKILL.md:20-64"],
     "reason": "有完整检索→筛选→报告流程，但缺自动纠错，空结果直接终止",
     "deductions": [{"points": 3, "reason": "无空结果重试", "evidence": "cli.py:88-96"}],
     "confidence": "medium", "na": false},
    {"id": "D6", "raw": 6, "level": "E2",
     "evidence": ["facts.pushed_at=2026-03-19", "facts.commits=17"],
     "reason": "半年内 17 次提交，但无 release、无 issue 响应记录",
     "deductions": [{"points": 4, "reason": "无版本发布节奏", "evidence": "无 tag/release"}],
     "confidence": "medium", "na": false}
  ],
  "notes": "未运行任何脚本；web/ 目录未读"
}
```

规则：
- `dimensions` 必须覆盖 D2–D8 七项（D1 由 `criteria_hits` 自动算，不要手填）。
- `evidence` 至少 1 条，且必须能在 `review.json` 的 `files_read` 或 `facts.json` 中找到对应（脚本会校验，找不到直接报错）。
- `deductions` 之和必须等于 `max - raw`。
- `na: true` 时必须给 `na_reason`，且 `raw` 为 0。

## 三、运行评分

```powershell
python scripts/score.py --run-dir .
```

脚本做四件事，任何一件不通过就非零退出并指出具体位置：

1. **校验**：维度齐全、证据可追溯、扣分自洽、等级合法；
2. **计算**：D1 按权重、D2–D8 按证据封顶；
3. **统计覆盖率**：证据覆盖率、静态审查覆盖率、运行验证覆盖率、未验证能力数；
4. **输出**：`03_evaluation.md`（逐项得分+证据+扣分）、`03_ranking.md`（横向表+排序）、追加 `../db/decisions.jsonl`。

校验失败时**改证据或改分数，不要改脚本**去迁就结论。

## 四、怎么处理这几类难判情形

**README 说支持，代码里没有**
→ `Contradicted`，D3 与 D4 各扣，并在报告"宣传与实现差距"一节单独列出。这是最有价值的发现，不要淡化。

**功能有，但要改很多才能用**
→ D1 可高（能力对口），D3 中（实现存在），D7 低（接入成本）。三项分开打，不要用一个"综合印象"糊过去。

**没有测试、也没跑过**
→ D5 的等级只能是 E2（看到入口）而不是 E3，最终分被 90% 封顶。别因为"看起来很简单应该能跑"给高分。

**依赖付费 API**
→ D7 大幅扣分；若需求 MUST-NOT 里写了"禁止付费 API"，直接命中淘汰门槛，不必再纠结其他维度。

**项目很大、只读了一小块**
→ 只对读过的部分给 E2，其余记 `Unverified`；D4 因"覆盖面不足"扣分。诚实的分低，好过虚假的高分。

## 五、横向可比性检查（出排名前必做）

1. 所有候选是否用了**同一份** `00_requirement.md` 的条目？（不同则 D1 不可比）
2. 是否有候选因为"文档写得好"而在 D4 上偏高？D4 评的是它自己的证据机制。
3. 是否有候选的 E3 只来自 `--help`？那不算验证核心能力，降为 E2。
4. 分差 < 3 的，视为同档，用定性理由决胜，不要拿小数点说事。

## 六、检查点

- [ ] 每个短名单仓库都有 `scores/*.json`，且 `score.py` 通过
- [ ] 每条 MUST 在 `criteria_hits` 里有对应条目
- [ ] 没有任何维度的等级高于其证据实际支持的水平
- [ ] 覆盖率四项指标已写入 `03_evaluation.md`
- [ ] 已列出"最低置信维度"，并在报告正文提示读者

## 七、常见错误

- **先想总分再分配**：典型注水路径。
- **把"没查到"记成"不具备"**：前者是 `Unverified`（扣置信度），后者要有反证。
- **D1 手填**：D1 只能由条目命中率算出，否则需求与分数脱钩。
- **忘了 N/A 规则**：不适用就给 0 并写原因，不要"给个中间分意思一下"。
- **覆盖率当质量分**：覆盖率低说明"不知道"，不说明"不好"，两者不能混。
