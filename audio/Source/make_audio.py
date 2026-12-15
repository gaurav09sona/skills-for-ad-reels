from pathlib import Path
import numpy as np, wave, csv
from scipy import signal as sg, ndimage as ndi
import math
root=Path(__file__).resolve().parent
out=root.parent
R=48000
rng=np.random.default_rng(572)
pi=np.pi
def freq(n):return 440*2**((n-69)/12)
def sine(x):return np.sin(x*2*pi)
def filt(x,hz,typ='low',n=2):return sg.sosfilt(sg.butter(n,hz,btype=typ,fs=R,output='sos'),x)
def db(x):return 20*np.log10(1e-7+np.abs(x))
def lin(d):return 10**(d/20)
def clock(d):return np.arange(round(d*R))/R
def write(n,x):
 with wave.open(str(n)+'.wav','wb') as w:
  w.setparams((2,2,R,0,'NONE','NONE'))
  w.writeframes((32767*np.clip(x,-1,1)).astype('<i2').tobytes())

def save(name,x):
 path=out/(name+'.wav')
 path.parent.mkdir(exist_ok=True,parents=True)
 write(out/name,x)
def peak(x):
 return np.max(np.abs(x))
def normalize(x):
 return x*lin(-3)/peak(x)
def delay(m):
 for c in range(2):
  for sec,amp in [(.093,.095),(.186,.082),(.282,.07),(.381,.05)]:
   o=int((sec+.01*c)*R);m[o:,c]+=amp*m[:-o,1-c]
def build(small=False,loop=False):
 name='15s' if small else '27s'
 N=(8 if loop else (15 if small else 27))*R
 m=np.zeros((N,2));s=np.zeros_like(m)
 group='';events={};samples={}
 parts={k:np.zeros_like(m) for k in ['Drums','Bass','Keys','Plucks']} if loop else {}
 def put(f,x,vol,pan=0,m=m):
  x=x*vol/(np.max(abs(x))+1e-7)
  n=round(f*2000);l=max(0,-n);h=min(len(x),N-n)
  if l<h:
   a=x[l:h,None]*np.sqrt([1-pan,1+pan])
   m[n+l:n+h]+=a
   if m is s:
    events.setdefault(group,[]).append((n+l,a))
   elif loop:
    idx=(np.arange(len(x))+n)%N
    parts[instr][idx]+=x[:,None]*np.sqrt([1-pan,1+pan])
   elif sample and not small:
    samples.setdefault(sample,[]).append((n+l,a))
 def noise(t,lo,hi):
  return filt(rng.normal(size=len(t)),[lo,hi],'band',3)
 def kick(f,v):
  nonlocal instr,sample
  instr='Drums';sample='Kick'
  t=clock(.39)
  x=sine(52*t+2.5*(1-np.exp(-t*63))+1.1*(1-np.exp(-t*21)))*np.exp(-t*12)
  x+=noise(t,1400,4000)*np.exp(-t*280)*.37
  put(f,np.tanh(x*1.7)*np.minimum(1,t*1250),v)
 def snap(f,v):
  nonlocal instr,sample
  instr='Drums';sample='Snap'
  t=clock(.24)
  env=sum((t>i)*np.exp(-np.maximum(0,t-i)*a) for i,a in [(0,240),(.008,290),(.015,160),(.023,37)])
  x=noise(t,990,7600)*env+.55*sine(865*t+1.7*(1-np.exp(-t*190)))*np.exp(-t*100)
  put(f,x,v,-.11);put(f+.36,noise(t,1100,4900)*env,v*.7,.47)
 def hat(f,v,o):
  nonlocal instr,sample
  instr='Drums';sample='Open-hat' if o else 'Closed-hat'
  t=clock(.22);x=noise(t,7100,14500)*np.exp(-t*(26 if o else 85))
  put(f,x,v,rng.uniform(-.48,.48))
 def bass(f,n,dur,v):
  nonlocal instr,sample
  instr='Bass';sample=f'Bass-midi-{n}'
  t=clock(dur+.08);a=t*freq(n)
  x=sine(a)+.34*sine(2*a)+.18*sine(3*a)*np.exp(-t*5)+.08*sine(4*a)*np.exp(-t*15)
  put(f,np.tanh(x*1.3)*np.minimum(1,t*230)*np.exp(-t*2.1-np.maximum(t-dur,0)*50),v)
 def ep(f,ch,v,dur=.28):
  nonlocal instr,sample
  instr='Keys';sample=f'Keys-midi-{ch[0]}'
  for j,n in enumerate(ch):
   t=clock(dur+.42);a=t*freq(n)
   x=sine(a+.115*np.exp(-t*14)*sine(a*2.004))+.32*sine(1.003*a)+.14*sine(a*2)
   x*=np.minimum(1,t*280)*np.exp(-t*3.1-np.maximum(t-dur,0)*16)
   put(f+j*.065,x,v*(1-.06*j),j*.21-.38)
 def pluck(f,n,v,pan=0,tone=False):
  nonlocal instr,sample
  instr='Plucks';sample=f'Pluck-midi-{n}'
  t=clock(1.25);a=t*freq(n)
  x=(sine(a)+.38*sine(2.005*a)*np.exp(-t*7)+.14*sine(3.98*a)*np.exp(-t*11)+.24*sine(a*.998))*np.minimum(1,t*480)*np.exp(-t*(5.9 if tone else 9.5))
  put(f,x,v,pan,s if tone else m);put(f+8.96,x,v*.21,-pan,s if tone else m)
 def whip(f,v=.10,dt=.29):
  t=clock(dt*1.35);r=t/dt
  x=(noise(t,340,3400)+.25*noise(t,2800,11200))*np.exp(-((r-.91)/.28)**2)
  x+=.18*sine(140*t+280*t*t)*np.exp(-((r-.84)/.22)**2)
  put(f-dt*24,x,v,-.18,s)
 def pop(f,n=460,v=.095):
  t=clock(.145);x=sine(n*(t-.019*(1-np.exp(-44*t))))*np.exp(-35*t)*np.minimum(1,t*440)
  put(f,x,v,0,s)
 instr=sample=None
 end=306 if small else 582
 price=124 if small else 184
 proof=156 if small else 282
 chords=[(42,[57,61,64,68]),(35,[57,63,68,73]),(40,[56,59,63,66]),(37,[53,59,64,68])]
 for bar in range(4 if loop else 14):
  F=(0 if loop else 12)+48*bar
  if not loop and F>=end:break
  rootnote,ch=chords[bar%4]
  def mute(f):
   if loop:return False
   return price-15<=f<price or proof+55<=f<proof+77 or end-7<=f or (not small and 425<=f<432)
  for beat in range(4):
   f=F+12*beat
   if mute(f):continue
   if beat!=3 or bar%3!=2:kick(f,.165 if beat==0 else .136)
   if beat%2==1:snap(f+.19,.095)
   hat(f+6,.047,True);hat(f+3.24,.025,False)
   if (bar+beat)%2==1:hat(f+9.25,.032,False)
  for p,off,du in [(0,0,.31),(9,12,.105),(18,7,.17),(27,0,.25),(36,12,.117),(42,7,.16)]:
   if not mute(F+p):bass(F+p,rootnote+off,du,.094 if off==0 else .07)
  for p,du in [(0,.38),(15.23,.13),(30,.22),(39.22,.1)]:
   if not mute(F+p):ep(F+p,ch,.031 if p==0 else .023,du)
  for p,n in ([(6,80),(21,76),(27,73),(42,76)],[(6,78),(18,75),(33,71)],[(6,71),(12,75),(21,76),(30,78),(42,75)],[(6,73),(30,68),(39,73)])[bar%4]:
   if not mute(F+p):pluck(F+p,n,.027 if bar%4!=1 else .023,.33 if p>20 else -.24)
 if loop:
  layers=[]
  for key,x in parts.items():
   y=np.tile(x,(2,1));delay(y);layers.append(y[N:])
  gain=lin(-3)/peak(sum(layers))
  for k,y in zip(parts,layers):save('Music/Loops/'+k+'-120bpm',gain*y)
  save('Music/Loops/Full-120bpm',gain*sum(layers))
  return
 group='Hook-impact'
 t=clock(.38)
 put(0,sine(80*t+2*(1-np.exp(-35*t)))*np.exp(-12*t),.175,0,s)
 group='Hook-pop';pop(.2,590,.137)
 group='Opening-swish-15s' if small else 'Opening-swish';whip(14,.092,.25)
 for f in ([66,96,156,180,260,306] if small else [66,97,126,157,216,264,307,432,483,516,582]):
  group=f'Whoosh-{name}-f{f:03d}';whip(f,.084)
 group="Price-chime"
 for j in range(3):pluck(price+j*2,[88,92,95][j],.075-j*.01,j*.25-.25,True)
 kick(price,.15)
 group="Bubble-low";pop(proof+58,600)
 group="Bubble-high";pop(proof+61,910,.055)
 group="Gloss-sparkle"
 for j in range(3):pluck(proof+80+j*1.45,[85,88,92][j],.045,.3,True)
 group='Resin-pour';pour=np.load(root/'pour.npy');pour=pour*np.hanning(len(pour))
 put(proof-18 if not small else proof-2,pour,.075,0,s)
 if not small:
  group="Brand-pop";pop(247,530,.08)
  group="Clock-pop";pop(480,680,.055)
 kick(end,.17);ep(end,[56,59,63,66,71],.051,.71);bass(end,40,.57,.122)
 group="Closing-chime"
 for i,n in enumerate([76,80,83,87,88]):pluck(end+1+[0,3,6,12,18][i],n,.072,-.28+.14*i,True)
 group="CTA-pop";pop(end+16,670,.064)

 delay(m)
 m[-27000:]*=np.linspace(1,0,27000)[:,None]
 gains=np.load(root/('automation-'+name+'.npz'))
 music=m*gains['music'][:,None]
 effects=s*gains['fx'][:,None]
 save('Music/Ad-music-'+name,music)
 save('Music/Standalone-'+name,normalize(m))
 save('SFX/Ad-effects-'+name,effects)
 def join(hits):
  lo=min(i for i,a in hits);hi=max(i+len(a) for i,a in hits)
  b=np.zeros((hi-lo,2))
  for i,a in hits:b[i-lo:i-lo+len(a)]+=a
  return lo,b
 rows=[];check=np.zeros_like(s)
 for k,hits in events.items():
  lo,b=join(hits);check[lo:lo+len(b)]+=b
  file='One-shots/'+k+'.wav'
  if not small or k.startswith('Whoosh-') or k=='Opening-swish-15s':save('SFX/'+file[:-4],normalize(b))
  rows.append([file,lo,round(lo/R,6),round(lo/2000,4),round(len(b)/R,6),round(db(peak(b))+3,4)])
 assert peak(check-s)<1e-9
 with (out/'SFX'/('Cues-'+name+'.csv')).open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(['File','Start sample','Start seconds','Start frame at 24 fps','Duration seconds','Gain dB from normalized WAV']);w.writerows(sorted(rows,key=lambda r:r[1]))
 for k,hits in samples.items():
  lo=hits[0][0]
  _,b=join([(n,a) for n,a in hits if n-lo<1800])
  save('Music/Instruments/'+k,normalize(b))
if __name__=='__main__':
 build()
 build(True)
 build(loop=True)


