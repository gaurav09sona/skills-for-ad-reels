#!/usr/bin/env python3
"""OpenAI Images API adapter; API key is obtained from the secure process environment."""
from __future__ import annotations
import argparse, base64, json, os, sys, urllib.request, urllib.error
from pathlib import Path

ENDPOINT = "https://api.openai.com/v1/images/generations"

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--prompt',required=True)
    ap.add_argument('--output',required=True)
    ap.add_argument('--model',default='gpt-image-2.6-flare')
    ap.add_argument('--size',default='1536x1024',help='GPT Image size such as 1024x1024, 1536x1024, 1024x1536 or a supported custom multiple-of-16 size.')
    ap.add_argument('--quality',default='high',choices=['low','medium','high','xhigh','max','auto'])
    ap.add_argument('--background',default='auto',choices=['auto','transparent','opaque'])
    args=ap.parse_args()
    key=os.getenv('OPENAI_API_KEY')
    if not key: raise SystemExit('OPENAI_API_KEY missing. Connect an authorized OpenAI provider or inject it through the secure runtime; never place it in the Skill ZIP.')
    body={'model':args.model,'prompt':args.prompt,'size':args.size,'quality':args.quality,'background':args.background}
    req=urllib.request.Request(ENDPOINT,data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},method='POST')
    try:
        with urllib.request.urlopen(req,timeout=240) as r: data=json.loads(r.read().decode())
    except urllib.error.HTTPError as exc:
        raise SystemExit(f'OpenAI Images API HTTP {exc.code}: {exc.read().decode("utf-8","replace")[:1800]}')
    items=data.get('data') or []
    if not items: raise SystemExit('OpenAI Images API returned no image data.')
    item=items[0]; output=Path(args.output).resolve();output.parent.mkdir(parents=True,exist_ok=True)
    if item.get('b64_json'):
        output.write_bytes(base64.b64decode(item['b64_json']))
    elif item.get('url'):
        with urllib.request.urlopen(item['url'],timeout=180) as r: output.write_bytes(r.read())
    else: raise SystemExit('OpenAI image response has neither b64_json nor url.')
    if output.stat().st_size<1024: raise SystemExit('Generated image is unexpectedly small.')
    report={'status':'downloaded','provider':'OpenAI Images API','model':args.model,'prompt':args.prompt,'output':str(output),'bytes':output.stat().st_size,'revisedPrompt':item.get('revised_prompt')}
    output.with_suffix(output.suffix+'.provider.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
