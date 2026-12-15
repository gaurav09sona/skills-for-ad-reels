# usage: strip.py <media> <transcript.json> <start> <dur>
# 10 ms RMS strip ('.'<-45 '-'<-35 '+'<-25 '#' louder), 0.5 s per row, transcript words underneath.
# Read the real word boundaries off the envelope; transcript starts run early.
import sys, json, struct, math, subprocess
media, tr, st, du = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
d = subprocess.run(['ffmpeg','-loglevel','error','-ss',str(st),'-t',str(du),'-i',media,'-vn','-ac','1','-ar','2000','-af','highpass=f=80','-f','s16le','-'], capture_output=True).stdout
a = struct.unpack('<%dh' % (len(d)//2), d)
W = json.load(open(tr))
for row in range(0, len(a), 1000):
    t0 = st + row/2000
    s = ''
    for i in range(row, min(row+1000, len(a)), 20):
        w = a[i:i+20]; v = 20*math.log10(math.sqrt(sum(x*x for x in w)/len(w))/32768+1e-9)
        s += '.' if v < -45 else '-' if v < -35 else '+' if v < -25 else '#'
    lab = [' ']*len(s)
    for k, w in enumerate(W):
        p = int(round((w['start']-t0)/0.01))
        if 0 <= p < len(s):
            for j, ch in enumerate(f'|{k}{w["text"]}'):
                if p+j < len(lab): lab[p+j] = ch
    print(f'{t0:7.2f} {s}\n        {"".join(lab)}')
