"""Validate V5 library coverage and bookkeeping for observed visual evidence."""
import argparse
import json
from pathlib import Path

from identity_v5 import REGISTRY,HAIR,FEATURES,POSES,check_identity

MINIMUMS={"male":20,"female":15,"identities":12,"expressions":30,"lineup":8}
VISUAL=("male_hair","female_hair","neutral_identity","expression_primary","expression_repeat_a",
        "expression_repeat_b","lineup","motion_playback")
MAIN_MOTION=["neutral","happy","laughing","confused","shocked","angry","sad","crying","neutral"]


def validate(report,base):
    if not isinstance(report,dict) or report.get("version")!=5:
        return ["expected a V5 JSON object"]
    problems=[]
    for name,dna in REGISTRY.items():
        problems.extend(f"{name}: {issue}" for issue in check_identity(dna))
    for group,min_count in (("eyes",18),("brows",12),("mouths",20)):
        if len(FEATURES[group])<min_count:
            problems.append(f"feature catalog has fewer than {min_count} {group}")
    coverage=report.get("coverage",{})
    if not isinstance(coverage,dict):
        coverage={}
    valid={"male":set(HAIR["male"]),"female":set(HAIR["female"]),"identities":set(REGISTRY),
           "lineup":set(REGISTRY),"expressions":set(POSES)-{"happy_smile","laugh","mischievous_grin"}}
    for key,minimum in MINIMUMS.items():
        values=coverage.get(key)
        if not isinstance(values,list) or any(not isinstance(value,str) for value in values):
            problems.append(f"missing reviewed coverage: {key}")
        elif not set(values).issubset(valid[key]) or len(set(values))<minimum:
            problems.append(f"{key} needs at least {minimum} distinct, registered entries")
    if report.get("motion_order")!=MAIN_MOTION or report.get("playback_checked") is not True:
        problems.append("inspect the requested motion sequence in playback")
    entries=report.get("visual",{})
    if not isinstance(entries,dict):
        entries={}
    for key in VISUAL:
        review=entries.get(key)
        if not isinstance(review,dict) or review.get("status")!="pass":
            problems.append(f"blocking visual review: {key}")
            continue
        files=review.get("evidence")
        note=review.get("finding")
        if not isinstance(note,str) or not note.strip() or not isinstance(files,list) or not files:
            problems.append(f"{key}: add a visual finding and artifacts")
            continue
        allowed={".mp4"} if key=="motion_playback" else {".png",".jpg",".jpeg",".webp"}
        for value in files:
            if not isinstance(value,str):
                problems.append(f"{key}: invalid evidence path")
                continue
            path=(base/value).resolve()
            if not path.is_relative_to(base) or path.suffix.lower() not in allowed or not path.is_file() or not path.stat().st_size:
                problems.append(f"{key}: missing or invalid evidence: {value}")
    return problems


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review",type=Path)
    args=parser.parse_args()
    try:
        issues=validate(json.loads(args.review.read_text(encoding="utf-8-sig")),args.review.resolve().parent)
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    if issues:
        print("V5 REVIEW BLOCKED")
        for item in issues:
            print("-",item)
        raise SystemExit(1)
    print("V5 coverage and visual evidence verified. Aesthetic evaluation comes from the recorded review.")
