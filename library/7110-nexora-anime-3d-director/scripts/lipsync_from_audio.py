#!/usr/bin/env python3
"""Analyze recorded dialogue into time-coded mouth cues (Rhubarb when available)."""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

MAP = {"A":"MBP", "B":"EE", "C":"EH", "D":"AA", "E":"OH", "F":"OO", "G":"FV", "H":"DENTAL", "X":"REST"}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--voice", required=True); ap.add_argument("--output", required=True)
    ap.add_argument("--schedule"); ap.add_argument("--transcript")
    ap.add_argument("--default-speaker", default="")
    ap.add_argument("--language", default="id-ID")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--recognizer", choices=["auto","phonetic","pocketSphinx"], default="auto")
    ap.add_argument("--fallback-visemes", help="Existing grapheme-derived visemes JSON to use if Rhubarb is unavailable.")
    ap.add_argument("--viseme-map", help="Provider/aligner JSON with timestamped viseme or phoneme events; highest priority.")
    args=ap.parse_args()
    voice=Path(args.voice).resolve(); out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True)
    schedule=json.loads(Path(args.schedule).read_text(encoding="utf-8")) if args.schedule and Path(args.schedule).exists() else {"lines":[]}
    lines=schedule.get("lines",[])
    transcript=Path(args.transcript).resolve() if args.transcript else None
    if transcript is None:
        texts=[str(x.get("text","")).strip() for x in lines if str(x.get("text","")).strip()]
        if texts:
            transcript=out.parent/"rhubarb_dialogue.txt"
            transcript.write_text("\n".join(texts)+"\n",encoding="utf-8")
    bundled=Path(__file__).resolve().parents[1]/"tools"/"rhubarb"/("rhubarb.exe" if os.name=="nt" else "rhubarb")
    rhubarb=os.getenv("RHUBARB_BIN") or shutil.which("rhubarb") or shutil.which("rhubarb-lip-sync") or (str(bundled) if bundled.exists() else None)
    if rhubarb and not Path(rhubarb).exists() and os.sep in rhubarb: rhubarb=None
    events=[]; source="audio-envelope-fallback"; confidence="low"; notes=[]; timestamped=False
    if args.viseme_map:
        viseme_file=Path(args.viseme_map).resolve()
        if not viseme_file.exists(): raise SystemExit(f"Timestamped viseme map not found: {viseme_file}")
        raw=json.loads(viseme_file.read_text(encoding="utf-8"))
        raw_events=raw.get("events",raw.get("visemes",raw.get("phonemes",[])))
        known={"MBP","EE","EH","AA","OH","OO","FV","DENTAL","REST"}
        def convert_phoneme(value):
            q=str(value).strip().lower().replace("ː","")
            if q in {"m","b","p","ɱ","mp","mb"}: return "MBP"
            if q in {"f","v","ɸ","β"}: return "FV"
            if q in {"θ","ð","th","dh"}: return "DENTAL"
            if q in {"a","ɑ","æ","ɐ","ʌ","ə","ɒ"}: return "AA"
            if q in {"i","ɪ","e","ɛ","j"}: return "EE" if q in {"i","ɪ","j"} else "EH"
            if q in {"u","ʊ","w","ɯ","y","ʉ"}: return "OO"
            if q in {"o","ɔ","ɵ","ø"}: return "OH"
            return "REST"
        mapped=[]
        for item in raw_events:
            start=float(item.get("startSeconds",item.get("start",0)))
            end=float(item.get("endSeconds",item.get("end",start)))
            if end<=start: continue
            shape=str(item.get("viseme",item.get("value",""))).upper()
            if shape in MAP: shape=MAP[shape]
            if shape not in known:
                phoneme=item.get("phoneme",item.get("ipa",item.get("phone",shape)))
                shape=convert_phoneme(phoneme)
            speaker=item.get("characterId",item.get("speakerId"))
            if not speaker:
                mid=(start+end)/2
                active=[ln for ln in lines if float(ln.get("startSeconds",0))<=mid<float(ln.get("endSeconds",1e12)) and ln.get("characterId")]
                if active: speaker=active[0]["characterId"]
            mapped.append({"startSeconds":round(start,5),"endSeconds":round(end,5),"viseme":shape,"characterId":str(speaker) if speaker else None,"sourcePhoneme":item.get("phoneme",item.get("ipa"))})
        if not mapped: raise SystemExit("Timestamped viseme file contains no valid events.")
        events=mapped; source="provider-timestamped-visemes"; confidence="timestamped-provider-data"; timestamped=True
    if not events and rhubarb:
        with tempfile.TemporaryDirectory(prefix="nexora-rhubarb-") as td:
            raw=Path(td)/"rhubarb.json"
            recognizer=args.recognizer
            if recognizer=="auto": recognizer="pocketSphinx" if args.language.lower().startswith("en") else "phonetic"
            cmd=[rhubarb,"-r",recognizer,"-f","json","-o",str(raw)]
            if transcript and transcript.exists(): cmd += ["-d",str(transcript)]
            cmd += [str(voice)]
            proc=subprocess.run(cmd,capture_output=True,text=True)
            if proc.returncode==0 and raw.exists():
                parsed=json.loads(raw.read_text(encoding="utf-8"))
                cues=parsed.get("mouthCues",[])
                for cue in cues:
                    start=float(cue.get("start",0)); end=float(cue.get("end",start))
                    if end<=start: continue
                    speaker=args.default_speaker
                    mid=(start+end)/2
                    matches=[ln for ln in lines if float(ln.get("startSeconds",0))<=mid<float(ln.get("endSeconds",1e12)) and ln.get("characterId")]
                    if matches: speaker=str(matches[0]["characterId"])
                    value=str(cue.get("value","X")).upper()
                    events.append({"startSeconds":round(start,4),"endSeconds":round(end,4),"viseme":MAP.get(value,"REST"),"rhubarbShape":value,"characterId":speaker or None})
                if events:
                    source="rhubarb-"+recognizer; confidence="phonetic-mouth-cue"
                else: notes.append("Rhubarb returned no mouth cues; fallback selected.")
            else:
                notes.append("Rhubarb failed: "+(proc.stderr or proc.stdout or f"exit {proc.returncode}")[-900:])
    if not events and args.fallback_visemes and Path(args.fallback_visemes).exists():
        fb=json.loads(Path(args.fallback_visemes).read_text(encoding="utf-8"))
        events=fb.get("events",[]); source=fb.get("source","grapheme-viseme-fallback"); confidence="text-approximation"
    if not events:
        # No transcript or aligner. The renderer will use per-frame voice envelope only.
        source="audio-envelope-only"; confidence="jaw-amplitude-only"
        notes.append("No Rhubarb output or transcript visemes. Mouth timing is approximate jaw amplitude, not phoneme alignment.")
    speaker_mapped = sum(1 for e in events if e.get("characterId") and e.get("characterId") != "__unknown_speaker__")
    payload={"schemaVersion":"1.4.0","fps":args.fps,"source":source,"confidence":confidence,"timestampedSource":timestamped,"phonemeAccurate":False,
             "speakerMappedEvents":speaker_mapped,
             "timingMaster":"uploaded-dialogue-audio","events":events,"notes":notes,
             "note":"Rhubarb returns timed mouth-shape cues, not a guaranteed phoneme-perfect transcription. For maximum accuracy use provider phoneme timestamps or a language-matched forced aligner."}
    out.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"source":source,"confidence":confidence,"timestampedSource":timestamped,"events":len(events),"speakerMapped":sum(1 for e in events if e.get("characterId") and e.get("characterId") != "__unknown_speaker__"),"output":str(out)},ensure_ascii=False))
if __name__=="__main__": main()
