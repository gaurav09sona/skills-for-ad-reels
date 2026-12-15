#!/usr/bin/env python3
"""Build per-line emotional voice direction and provider-neutral SSML/instruction metadata."""
from __future__ import annotations
import argparse, html, json, re
from pathlib import Path

EMOTIONS={
 'neutral':(1.00,0.0,0.08,0.12,'Conversational, clear, relaxed.'),
 'calm':(.92,-1.0,.16,.20,'Calm, measured, soft energy, controlled breath.'),
 'sad':(.82,-1.5,.22,.28,'Sad, restrained, slightly breathy, gentle downward cadence.'),
 'angry':(1.08,1.0,.06,.10,'Angry, firm projection, clipped consonants, tense but intelligible.'),
 'fear':(1.06,1.0,.08,.15,'Fearful, alert, slightly shaky, quick breath.'),
 'surprised':(1.10,1.5,.05,.12,'Surprised onset, quick intake, rising pitch contour.'),
 'excited':(1.13,1.6,.04,.10,'Energetic, bright, quick but articulate.'),
 'whisper':(.82,-1.0,.10,.12,'Whispered or intimate, low energy, close-mic delivery.'),
 'determined':(1.02,.6,.06,.12,'Focused, resolute, grounded, controlled emphasis.'),
 'mysterious':(.88,-.8,.18,.20,'Mysterious, restrained, deliberate pauses, low energy.'),
 'pain':(.90,-.6,.08,.18,'Strained, breath-led, brief effort sounds where appropriate.'),
 'triumphant':(1.05,1.0,.06,.16,'Confident, open, triumphant finish.')
}

def infer(label: str):
    s=(label or 'neutral').lower()
    aliases={'marah':'angry','sedih':'sad','takut':'fear','cemas':'fear','terkejut':'surprised','semangat':'excited','bersemangat':'excited','bertekad':'determined','tegas':'determined','misterius':'mysterious','sakit':'pain','menang':'triumphant','berbisik':'whisper','tenang':'calm','penasaran':'surprised'}
    for k,v in aliases.items():
        if k in s: return v
    for k in EMOTIONS:
        if k in s: return k
    return 'neutral'

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project',required=True);a=ap.parse_args()
    path=Path(a.project).resolve();project=json.loads(path.read_text(encoding='utf-8'))
    result=[]
    for scene in project.get('scenes',[]):
        for line in scene.get('dialogue',[]):
            emotion=infer(str(line.get('emotion',line.get('delivery','neutral'))))
            rate,pitch,pb,pa,acting=EMOTIONS[emotion]
            intensity=float(line.get('intensity',.72 if emotion not in ('neutral','calm') else .48))
            direction={'emotion':emotion,'intensity':max(0,min(1,intensity)),'rate':rate,'pitchSemitones':pitch,'pauseBeforeSeconds':pb,'pauseAfterSeconds':pa,'actingDirection':acting,'emphasisWords':line.get('emphasisWords',[]),'breathCue':line.get('breathCue',''),'providerInstruction':f"Speak in {line.get('language','id-ID')}; {acting} Keep the character's established voice identity; do not sing."}
            line['voiceDirection']=direction
            result.append({'sceneId':scene.get('sceneId'),'dialogueId':line.get('dialogueId'),'characterId':line.get('characterId'),'text':line.get('text'),'language':line.get('language','id-ID'),**direction})
    audio_dir=path.parent/'audio';audio_dir.mkdir(parents=True,exist_ok=True)
    payload={'schemaVersion':'1.0.0','engine':'NEXORA Emotional Voice Direction Engine','lines':result,'note':'Direction metadata is provider-neutral. It is only acoustically applied when the selected TTS engine supports expressive instructions; uploaded human recordings are not altered.'}
    (audio_dir/'voice_direction.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    # SSML is a reference artifact; not all providers accept all prosody controls.
    ssml=['<speak>']
    for row in result:
        text=html.escape(str(row['text']))
        rate_pct=int(round(row['rate']*100))
        pitch=f"{row['pitchSemitones']:+.1f}st"
        ssml.append(f'<p><prosody rate="{rate_pct}%" pitch="{pitch}">{text}</prosody></p>')
    ssml.append('</speak>')
    (audio_dir/'voice_direction.ssml').write_text('\n'.join(ssml)+'\n',encoding='utf-8')
    path.write_text(json.dumps(project,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'status':'voice-direction-ready','lines':len(result),'output':str(audio_dir/'voice_direction.json')}))
if __name__=='__main__':main()
