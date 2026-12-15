"""Voice take -> words.json (word start/end times) with faster-whisper. Any TTS or a recorded voice works.
usage: words.py <take.wav> <words.json> [--model medium.en] [--lang en]
needs: pip install faster-whisper   (first run downloads the model)
Check the transcript against the script word for word; the picture is fitted to the take, never the take to the picture.
For Arabic or another language pass --lang ar (the multilingual 'medium' model is then used; cue() needs the words as transcribed)."""
import json, sys
def opt(name, dflt):
    if name in sys.argv:
        i = sys.argv.index(name); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
    return dflt
MODEL, LANG = opt('--model', 'medium.en'), opt('--lang', 'en')
src, out = sys.argv[1], sys.argv[2]
if LANG != 'en' and MODEL.endswith('.en'):   # the .en models only transcribe English
    MODEL = MODEL[:-3]; print(f'--lang {LANG}: using the multilingual model {MODEL}')
from faster_whisper import WhisperModel
m = WhisperModel(MODEL, device='auto', compute_type='auto')
segs, _ = m.transcribe(src, language=LANG, word_timestamps=True, vad_filter=False, beam_size=5)
W = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in segs for w in s.words if w.word.strip()]
json.dump(W, open(out, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
print('words', len(W)); print(' '.join(w['w'] for w in W))
