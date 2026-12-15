"""Transcribes voice files with Whisper (OpenAI) to check that they are understandable; prints the text heard.

Key: OPENAI_API_KEY read from the environment, then ~/.config/motion-barel/.env, then ~/.config/watch/.env; never printed. Sends the audio to api.openai.com.
Transcription language is fixed to French ("fr" below).
Usage: python -I verif_voix.py file1.wav [file2.wav ...]
"""
import json, os, re, sys, uuid, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
key = os.environ.get("OPENAI_API_KEY")
for envf in (os.path.expanduser("~/.config/motion-barel/.env"), os.path.expanduser("~/.config/watch/.env")):
    if not key and os.path.exists(envf):
        for l in open(envf, encoding="utf-8"):
            m = re.match(r"\s*OPENAI_API_KEY\s*=\s*['\"]?([^'\"\s]+)", l)
            if m: key = m.group(1)
if not key: sys.exit("no OPENAI_API_KEY key (environment or ~/.config/motion-barel/.env)")
for f in sys.argv[1:]:
    b = uuid.uuid4().hex; data = open(f, "rb").read()
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\nwhisper-1\r\n--{b}\r\nContent-Disposition: form-data; name=\"language\"\r\n\r\nfr\r\n"
            f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.wav\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + data + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request("https://api.openai.com/v1/audio/transcriptions", data=body,
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "multipart/form-data; boundary=" + b})
    print(os.path.basename(f), "→", json.loads(urllib.request.urlopen(req, timeout=180).read())["text"])
