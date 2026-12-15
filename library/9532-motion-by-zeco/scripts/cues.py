"""Generate separate synchronized stereo Foley for the three example actions."""
import argparse
import wave
import numpy as np

def design(style,duration):
    sr=48000
    n=round(sr*duration)
    mix=np.zeros((n,2))
    rng=np.random.default_rng(86)
    def add(signal,pan):
        p=np.broadcast_to(pan,(n,))
        mix[:,0]+=signal*np.sqrt((1-p)/2)
        mix[:,1]+=signal*np.sqrt((1+p)/2)
    t=np.arange(n)/sr
    u=t/duration
    def bell(when,hz,decay,gain,pan=0):
        x=t-duration*when
        y=np.maximum(0,x)
        transient=(1-np.exp(-y/.003))*np.exp(-y/decay)
        tone=sum(level*np.sin(2*np.pi*hz*ratio*x)*np.exp(-y/decay*damp)
                 for ratio,level,damp in [(1,1,0),(2.008,.23,1.5),(3.986,.07,3)])
        add(gain*transient*tone,pan)
    def air(start,end,volume,left,right):
        x=np.clip((u-start)/(end-start),0,1)
        noise=rng.normal(0,1,n)
        def smooth(k):
            return np.convolve(noise,np.hanning(k)/np.hanning(k).sum(),'same')
        hiss=smooth(11)-smooth(36)
        body=smooth(49)-smooth(121)
        add(volume*np.sin(np.pi*x)**2*((.8-x*.65)*body*3+(.19+.48*x)*hiss),
            left+(right-left)*x)
    if style=='scanner':
        # Integer cycles keep the rotating signal continuous across the cut.
        for freq,pan,level in [(110,-.2,.18),(220,.3,.07),(660,-.7,.022),(881,.8,.016)]:
            add(level*(.72+.25*np.cos(2*np.pi*u+pan))*np.sin(2*np.pi*round(freq*duration)*u+.52*np.sin(2*np.pi*u)),pan)
        for i in range(12):
            x=((u-i/12)%1)*duration
            ping=(1-np.exp(-x/.002))*np.exp(-x/(.09 if i%3==0 else .018))
            add(ping*np.sin(2*np.pi*(1320 if i%3==0 else 988)*x)*(.21 if i%3==0 else .074),.74*np.cos(2*np.pi*i/12))
    if style=='award':
        air(.005,.238,.45,-.76,.37)
        y=np.maximum(t-.211*duration,0)
        add(.53*np.sin(2*np.pi*(93*y+8*(1-np.exp(-y/.055))))*np.exp(-y/.089),0)
        for i,hz in enumerate([523.25,659.25,783.99,1046.5]):
            bell(.212+.038*i,hz,.36,.31-.036*i,(-1)**i*.33)
        for i,hz in enumerate([1568,2093,2637,3136]):
            bell(.348+.071*i,hz,.116,.051,.72*(-1)**i)
        air(.42,.65,.103,.63,-.58)
        air(.767,.994,.33,.59,-.62)
    if style=='bloom':
        air(.02,.42,.076,-.28,.56)
        for i,hz in enumerate([440,554.37,659.25,830.61,987.77,1318.51]):
            bell(.05+.063*i,hz,.315,.14-.009*i,(-1)**i*.49)
        bell(.412,880,.49,.117)
        bell(.457,1108.73,.38,.064,.21)
        air(.758,.995,.089,.34,-.68)
        bell(.792,659.25,.166,.073,-.28)
    if style!='scanner':
        mix*=np.clip((1-u)*20,0,1)[:,None]
    # Leave headroom for layering over voice-over.
    mix*=dict(scanner=.14,bloom=.28,award=.44)[style]/max(.01,np.max(np.abs(mix)))
    return sr,(mix*32767).round().astype('<i2')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('style',choices=('award','scanner','bloom'))
    p.add_argument('output')
    p.add_argument('--seconds',type=float,default=3)
    a=p.parse_args()
    if a.seconds<.1 or not a.output.lower().endswith('.wav'):p.error('Use a WAV and a duration of at least 0.1s')
    sr,pcm=design(a.style,a.seconds)
    with open(a.output,'xb') as out, wave.open(out,'wb') as file:
        file.setparams((2,2,sr,len(pcm),'NONE','not compressed'))
        file.writeframes(pcm.tobytes())
    print(a.output,len(pcm)/sr,"s",round(20*np.log10(abs(pcm).max()/32768),2),"dBFS")

