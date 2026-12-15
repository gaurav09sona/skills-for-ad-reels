from __future__ import annotations
import csv, json, sys
from pathlib import Path

p=Path(sys.argv[1])
project=json.loads((p/"project.json").read_text(encoding="utf-8"))
with (p/"03_storyboard/shots.csv").open(encoding="utf-8-sig",newline="") as f:
    rows=list(csv.DictReader(f))
costs=[]
for r in rows:
    try: costs.append(float(r.get("cost") or 0))
    except ValueError: costs.append(0)
total=sum(costs); limit=float(project.get("budget",{}).get("limit",0) or 0)
report={
 "shots":len(rows),"estimated_cost":round(total,2),"budget_limit":limit,
 "remaining_after_estimate":round(limit-total,2) if limit else None,
 "within_budget":total<=limit if limit else None,
 "missing_cost_rows":[r.get("shot_id") for r,c in zip(rows,costs) if c==0]
}
(p/"10_qa/budget_estimate.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
