#!/usr/bin/env python3
"""Transcribe uploaded dialogue with local OpenAI Whisper. Whisper is ASR, not diarization."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path


def srt_time(seconds: float) -> str:
    ms=max(0,round(float(seconds)*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--audio',required=True)
    ap.add_argument('--out-dir',default='audio/transcription')
    ap.add_argument('--model',default='small',choices=['tiny','base','small','medium','large','turbo'])
    ap.add_argument('--language',default='auto',help='Whisper language name/code; auto detects.')
    ap.add_argument('--device',default='auto',choices=['auto','cpu','cuda'])
    ap.add_argument('--word-timestamps',action='store_true')
    ap.add_argument('--initial-prompt',default='')
    args=ap.parse_args()
    audio=Path(args.audio).expanduser().resolve()
    if not audio.is_file(): raise SystemExit(f'Audio file not found: {audio}')
    out=Path(args.out_dir); out.mkdir(parents=True,exist_ok=True)
    try:
        import whisper
    except ImportError:
        raise SystemExit('OpenAI Whisper is not installed. Run scripts/install_optional_tools.sh whisper. Whisper models download on first use.')
    device=None if args.device=='auto' else args.device
    print(f'[NEXORA Whisper] Loading {args.model}...',flush=True)
    model=whisper.load_model(args.model,device=device)
    language=None if args.language=='auto' else args.language
    try:
        import torch
        use_fp16=(device=='cuda') or (device is None and bool(torch.cuda.is_available()))
    except Exception:
        use_fp16=(device=='cuda')
    result=model.transcribe(str(audio),language=language,word_timestamps=args.word_timestamps,initial_prompt=args.initial_prompt or None,verbose=False,fp16=use_fp16)
    segments=[]; words=[]; srt=[]
    for i,seg in enumerate(result.get('segments',[]),1):
        start=float(seg.get('start',0)); end=float(seg.get('end',start)); text=str(seg.get('text','')).strip()
        if not text: continue
        row={'index':i,'startSeconds':round(start,4),'endSeconds':round(end,4),'text':text,'language':result.get('language')}
        segments.append(row)
        srt.extend([str(len(srt)//4+1),f'{srt_time(start)} --> {srt_time(end)}',text,''])
        for w in seg.get('words',[]) or []:
            wt=str(w.get('word','')).strip()
            if wt: words.append({'word':wt,'startSeconds':round(float(w.get('start',start)),4),'endSeconds':round(float(w.get('end',end)),4),'probability':float(w.get('probability',0) or 0)})
    if not segments: raise SystemExit('Whisper returned no speech segments; check the selected audio file.')
    payload={'schemaVersion':'1.0.0','engine':'openai-whisper-local','model':args.model,'language':result.get('language'),'audio':str(audio),'durationSeconds':round(max(x['endSeconds'] for x in segments),4),'diarization':'not-provided-by-whisper','wordTimestampsRequested':args.word_timestamps,'segments':segments,'words':words,'text':' '.join(x['text'] for x in segments),'note':'Whisper transcription does not assign character identities. Provide a speaker map or use a separate diarization system for multi-speaker lip-sync.'}
    (out/'transcript.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    (out/'transcript.txt').write_text(payload['text']+'\n',encoding='utf-8')
    (out/'transcript.srt').write_text('\n'.join(srt)+'\n',encoding='utf-8')
    print(json.dumps({'status':'transcribed','language':payload['language'],'segments':len(segments),'words':len(words),'outDir':str(out.resolve()),'diarization':'not-supported'},ensure_ascii=False))
    return 0
if __name__=='__main__': raise SystemExit(main())
