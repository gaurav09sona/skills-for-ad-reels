import av, numpy as np, json, sys
from PIL import Image
V=sys.argv[1]
c=av.open(V); vs=c.streams.video[0]; print("size",vs.width,vs.height,"fps",float(vs.average_rate),"dur",float(c.duration/1e6))
prev=None; cuts=[]; diffs=[]; n=0; thumbs=[]
for f in c.decode(video=0):
    t=float(f.pts*vs.time_base); im=f.to_image().convert("L").resize((64,114)); a=np.asarray(im,np.float32)
    if prev is not None:
        d=float(np.abs(a-prev).mean()); diffs.append((t,d))
        if d>22: cuts.append(round(t,2))
    prev=a; n+=1
print("frames",n,"cuts",len(cuts)); print(cuts)
json.dump({"cuts":cuts,"diffs":diffs},open("cuts.json","w"))
# audio: rms per 0.5s
c=av.open(V); rs=av.AudioResampler(format="flt",layout="mono",rate=16000)
x=np.concatenate([fr.to_ndarray()[0] for p in c.decode(audio=0) for fr in rs.resample(p)]).astype(np.float32)
np.save("audio16k.npy",x)
r=[int(round(20*np.log10(np.sqrt(np.mean(x[i:i+8000]**2))+1e-6))) for i in range(0,len(x),8000)]
print("rms/0.5s:"," ".join(map(str,r)))
from faster_whisper import WhisperModel
m=WhisperModel("small.en",device="cpu",compute_type="int8")
segs,_=m.transcribe(x,word_timestamps=True)
out=[]
for s in segs:
    print(f"[{s.start:.1f}-{s.end:.1f}] {s.text.strip()}")
    out+= [{"w":w.word.strip(),"s":round(w.start,2)} for w in s.words]
json.dump(out,open("words.json","w"))
