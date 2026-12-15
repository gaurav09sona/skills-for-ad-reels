"""Ambient piano-like pad (Am-F-C-G), ducked under voice. python make_music.py <dir> -> audio/mix.wav"""
import pathlib, subprocess, sys
d = pathlib.Path(sys.argv[1]); voice = d / "audio/voice.wav"
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(voice)], capture_output=True, text=True).stdout)
chords = [(220, 261.63, 329.63), (174.61, 220, 261.63), (196, 261.63, 329.63), (196, 246.94, 293.66)]
seg = 3.0; n = int(dur / seg) + 2; parts = []
for i in range(n):
    c = chords[i % 4]; e = "+".join(f"0.3*sin(2*PI*{f}*t)*exp(-1.1*mod(t,1.5))+0.1*sin(2*PI*{f*2}*t)*exp(-2*mod(t,1.5))" for f in c)
    parts.append(f"aevalsrc='({e})*0.5':d={seg}:s=44100,afade=t=in:d=0.05,afade=t=out:st={seg-0.2}:d=0.2[m{i}]")
fc = ";".join(parts) + ";" + "".join(f"[m{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,atrim=0:{dur},afade=t=in:d=1.5,afade=t=out:st={dur-1.5}:d=1.5,volume=0.55[bg];[0:a]volume=1.0[v];[bg][v]amix=inputs=2:normalize=0[o]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice), "-filter_complex", fc, "-map", "[o]", str(d / "audio/mix.wav")], check=True)
print("music mixed")
