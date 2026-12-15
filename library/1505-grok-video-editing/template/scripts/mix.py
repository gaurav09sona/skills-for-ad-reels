"""Procedural music bed (Am-F-C-G pad + soft kick, 100 bpm) + SFX at plan/beats.json times -> cache/mix.wav.
Usage: python3 scripts/mix.py <duration_seconds>"""
import json,sys,os,numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
sr=48000;D=float(sys.argv[1]) if len(sys.argv)>1 else 63;os.makedirs('cache',exist_ok=True);N=int(sr*D);t=np.arange(N)/sr;out=np.zeros(N)
# original procedural music bed: Am-F-C-G pad + soft pulse, 100 bpm
chords=[[220,261.63,329.63],[174.61,220,261.63],[261.63,329.63,392],[196,246.94,293.66]]
bar=2.4;pad=np.zeros(N)
for i in range(int(D/bar)+1):
    s=int(i*bar*sr);e=min(N,int((i+1)*bar*sr)+sr//2)
    if s>=N:break
    tt=np.arange(e-s)/sr;env=np.minimum(tt/.6,1)*np.exp(-np.maximum(tt-bar,0)/.3)
    for f in chords[i%4]:
        for det in(-.6,.6):pad[s:e]+=env*np.sin(2*np.pi*(f+det)*tt)
pad=sosfilt(butter(2,1800,fs=sr,output='sos'),pad)
beat=60/100;kick=np.zeros(N)
for k in np.arange(min(15,D*.25),max(0,D-7),beat):  # original: kick from 15 s to 56 s of a 63 s cut
    s=int(k*sr);tt=np.arange(int(.25*sr))/sr;e=min(N,s+len(tt))
    kick[s:e]+=np.sin(2*np.pi*(55+90*np.exp(-tt/.03))*tt)[:e-s]*np.exp(-tt/.12)[:e-s]
mus=pad/np.max(abs(pad))*.16+kick*.18
mus*=np.minimum(t/1.5,1)*np.clip((D-t)/2.5,0,1)
out+=mus
B=json.load(open('plan/beats.json'))
for k,times in B.items():
    _,x=read(f'assets/sfx/{k}.wav');x=x.astype(float)/32767
    for tm in times:
        s=int(tm*sr);e=min(N,s+len(x));out[s:e]+=x[:e-s]*1.6
out*=10**(-1.5/20)/max(np.max(abs(out)),1e-9)
write('cache/mix.wav',sr,np.rint(np.stack([out,out],1)*32767).astype(np.int16));print('ok')
