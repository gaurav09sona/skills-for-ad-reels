#!/usr/bin/env python3
"""Create approximate text-to-viseme cues for TTS lines; phoneme-accurate sync needs forced alignment."""
import argparse,json,re
from pathlib import Path

def token_visemes(word):
    word=re.sub(r"[^a-zA-ZÀ-ÿ]","",word.lower())
    if not word:return ["REST"]
    out=[]
    i=0
    while i<len(word):
        c=word[i]
        if c in "aáàâä": v="AA"
        elif c in "iíìîï": v="EE"
        elif c in "eéèêë": v="EH"
        elif c in "oóòôö": v="OH"
        elif c in "uúùûü": v="OO"
        elif c in "bmp": v="MBP"
        elif c in "fv": v="FV"
        elif c in "tdnlrsz": v="DENTAL"
        else: v="REST"
        if not out or out[-1][0]!=v: out.append([v,1])
        else: out[-1][1]+=1
        i+=1
    return out or [["REST",1]]

def syllable_weight(word):
    return max(1,len(re.findall(r"[aiueoáéíóúàèìòùâêîôûäëïöü]+",word.lower())))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--schedule",required=True);ap.add_argument("--output",required=True);ap.add_argument("--fps",type=int,default=30)
    a=ap.parse_args()
    data=json.loads(Path(a.schedule).read_text(encoding="utf-8")); events=[]
    for line in data.get("lines",[]):
        words=re.findall(r"\S+",str(line.get("text","")))
        if not words:continue
        weights=[syllable_weight(w) for w in words];total=sum(weights)
        start=float(line["startSeconds"]);end=float(line["endSeconds"]);cursor=start
        for word,weight in zip(words,weights):
            dur=(end-start)*weight/max(total,1)
            shapes=token_visemes(word);shape_total=sum(x[1] for x in shapes);sc=cursor
            for shape,n in shapes:
                span=dur*n/max(shape_total,1)
                events.append({"startSeconds":round(sc,4),"endSeconds":round(sc+span,4),"viseme":shape,
                               "dialogueId":line.get("dialogueId"),"characterId":line.get("characterId"),"textToken":word})
                sc+=span
            cursor+=dur
    payload={"fps":a.fps,"source":"grapheme-to-viseme approximation from synthesized dialogue text","phonemeAccurate":False,"events":events,
             "note":"Use provider phoneme timestamps/forced alignment for production-grade lip sync. These cues give the renderer visible mouth-shape changes, not exact phonetic alignment."}
    Path(a.output).parent.mkdir(parents=True,exist_ok=True)
    Path(a.output).write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Generated {len(events)} viseme events.")
if __name__=="__main__":main()
