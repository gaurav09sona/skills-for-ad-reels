#!/usr/bin/env python3
"""Align a supplied voiceover transcript to audible speech regions; no ASR model required."""
import argparse,json,re,subprocess
from pathlib import Path

def duration(path):
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(path)],capture_output=True,text=True,check=True)
    return float(p.stdout.strip())
def segments(path,noise_db=-38,min_silence=.16):
    p=subprocess.run(["ffmpeg","-hide_banner","-i",str(path),"-af",f"silencedetect=noise={noise_db}dB:d={min_silence}","-f","null","-"],capture_output=True,text=True)
    log=p.stderr
    starts=[float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)",log)]
    ends=[float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)",log)]
    d=duration(path);out=[];cursor=0.0
    for i,s in enumerate(starts):
        if s-cursor>.07:out.append([cursor,s])
        if i<len(ends):cursor=ends[i]
    if d-cursor>.07:out.append([cursor,d])
    if not out:out=[[0.0,d]]
    return out,d
def syllables(word):
    w=re.sub(r"[^a-zA-ZÀ-ÿ]","",word.lower())
    if not w:return 1
    groups=re.findall(r"[aiueoàèéìòù]+",w)
    return max(1,len(groups))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("audio");ap.add_argument("script");ap.add_argument("--out",default="work")
    a=ap.parse_args(); audio=Path(a.audio); script=Path(a.script).read_text(encoding="utf-8")
    spans,d=segments(audio)
    phrases=[x.strip() for x in re.findall(r"[^,.;:!?]+[,.;:!?\"”']*",script.replace("\n"," ")) if x.strip()]
    if not phrases:raise SystemExit("Transcript script is empty.")
    weights=[sum(syllables(w) for w in p.split()) for p in phrases]
    total=sum(weights); active_total=sum(e-s for s,e in spans)
    words=[]; phrase_rows=[]; phrase_index=0
    # Distribute phrases proportionally over active speech windows, preserving pauses between detected regions.
    active_cursor=0.0
    for phrase,weight in zip(phrases,weights):
        frac0=active_cursor/max(total,1);active_cursor+=weight;frac1=active_cursor/max(total,1)
        start=active_position(frac0,spans);end=active_position(frac1,spans)
        if end<=start:end=min(d,start+.08)
        phrase_rows.append({"text":phrase,"startSeconds":round(start,3),"endSeconds":round(end,3)})
        tokens=re.findall(r"\S+",phrase);tw=[syllables(w) for w in tokens];sumw=sum(tw);cur=start
        for token,ww in zip(tokens,tw):
            dur=(end-start)*ww/max(sumw,1)
            words.append({"word":token,"startSeconds":round(cur,3),"endSeconds":round(cur+dur,3)})
            cur+=dur
        phrase_index+=1
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    payload={"durationSeconds":d,"speechSegments":spans,"source":"script-to-silence-region-proportional-alignment","phrases":phrase_rows,"words":words,
        "note":"Approximate timing; review phrase boundaries. This is not ASR or phoneme-level forced alignment."}
    (out/"phrases.json").write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n")
    print(f"Wrote {len(phrase_rows)} phrase timings and {len(words)} word timings to {out}")
def active_position(frac,spans):
    total=sum(e-s for s,e in spans);target=max(0,min(1,frac))*total
    for s,e in spans:
        length=e-s
        if target<=length:return s+target
        target-=length
    return spans[-1][1]
if __name__=="__main__":main()
