# -*- coding: utf-8 -*-
import json
rows = [json.loads(l) for l in open(r"D:\Temp\bench01\run\搜索日志.jsonl", encoding="utf-8") if l.strip()]
for r in rows:
    print("{}\t{}\t{}\t{}\t{}\t{}".format(r["qid"], r.get("round", "1"), r.get("total_count"), r.get("returned"), r.get("taken"), r["query"]))
