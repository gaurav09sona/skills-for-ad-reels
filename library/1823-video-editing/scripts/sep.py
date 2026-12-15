"""MDX-Net instrumental separation with onnxruntime + numpy STFT (no torch)."""
import av, numpy as np, onnxruntime as ort, soundfile as sf, sys
V=sys.argv[1]; SR=44100
c=av.open(V); rs=av.AudioResampler(format="fltp",layout="stereo",rate=SR)
x=np.concatenate([fr.to_ndarray() for p in c.decode(audio=0) for fr in rs.resample(p)],axis=1).astype(np.float32)   # (2,N)
sf.write("ref_full.wav",x.T,SR)
sess=ort.InferenceSession("models/inst_hq3.onnx",providers=["CPUExecutionProvider"])
shp=sess.get_inputs()[0].shape; print("model in",shp)
dim_f,dim_t=shp[2],shp[3]; n_fft=(6144 if dim_f==3072 else 7680 if dim_f==3072 else (dim_f*2)); hop=1024
n_fft=6144 if dim_f==3072 else 2*dim_f
win=(0.5-0.5*np.cos(2*np.pi*np.arange(n_fft)/n_fft)).astype(np.float32)
def stft(ch):
    y=np.pad(ch,n_fft//2,mode="reflect"); n=1+(len(y)-n_fft)//hop
    idx=np.arange(n_fft)[None,:]+hop*np.arange(n)[:,None]
    return np.fft.rfft(y[idx]*win,axis=1).T                       # (bins, frames)
def istft(S,length):
    fr=np.fft.irfft(S.T,n=n_fft,axis=1)*win; n=fr.shape[0]; out=np.zeros(n_fft+hop*(n-1),np.float32); wsum=np.zeros_like(out)
    for i in range(n): out[i*hop:i*hop+n_fft]+=fr[i]; wsum[i*hop:i*hop+n_fft]+=win**2
    out/=np.maximum(wsum,1e-8); return out[n_fft//2:n_fft//2+length]
chunk=hop*(dim_t-1); trim=n_fft//2; gen=chunk-2*trim
N=x.shape[1]; pad=gen-N%gen
mix=np.concatenate([np.zeros((2,trim),np.float32),x,np.zeros((2,pad),np.float32),np.zeros((2,trim),np.float32)],1)
outs=[]
for i in range(0,N+pad,gen):
    w=mix[:,i:i+chunk]
    S=[stft(w[0]),stft(w[1])]
    inp=np.stack([S[0].real[:dim_f],S[0].imag[:dim_f],S[1].real[:dim_f],S[1].imag[:dim_f]])[None].astype(np.float32)
    o=sess.run(None,{sess.get_inputs()[0].name:inp})[0][0]
    res=[]
    for ch in range(2):
        full=np.zeros((n_fft//2+1,dim_t),np.complex64); full[:dim_f]=o[2*ch]+1j*o[2*ch+1]
        res.append(istft(full,chunk)[trim:-trim])
    outs.append(np.stack(res))
inst=np.concatenate(outs,1)[:,:N]*1.022
sf.write("music.wav",inst.T,SR); sf.write("voice.wav",(x-inst).T,SR)
r=lambda a: round(20*np.log10(np.sqrt(np.mean(a**2))+1e-9),1)
for a,b in [(0.3,2.3),(3.7,4.3),(5.3,6.3),(13.5,16)]: print("speech",a,b,"mix",r(x[:,int(a*SR):int(b*SR)]),"music",r(inst[:,int(a*SR):int(b*SR)]),"voice",r((x-inst)[:,int(a*SR):int(b*SR)]))
for a,b in [(6.5,8),(11.3,13.3),(16.2,17.3)]: print("nospeech",a,b,"mix",r(x[:,int(a*SR):int(b*SR)]),"music",r(inst[:,int(a*SR):int(b*SR)]),"voice-resid",r((x-inst)[:,int(a*SR):int(b*SR)]))
