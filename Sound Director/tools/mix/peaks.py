"""When is each take of a sound loudest, and what is it made of:   python tools/mix/peaks.py swing_light swing_great"""
import sys,json; sys.dont_write_bytecode=True; sys.path.insert(0,'tools')
from lab import *
I=json.load(open('out/game/sounds/index.json',encoding='utf-8'))['sounds']
def env(x,ms=8):
    m=weighted(x if x.ndim==1 else x.mean(1)); n=int(ms/1000*SR); c=np.cumsum(np.r_[0,m**2]); return np.sqrt((c[n:]-c[:-n])/n+1e-14)
for n in sys.argv[1:]:
    print(n,I[n]['g'])
    for f in I[n]['f']:
        x=read('out/game/sounds/'+f); e=env(x); k=int(e.argmax()); p=e[k]
        a=np.flatnonzero(e>p*lin(-10)); b=np.flatnonzero(e>p*lin(-20)); s=np.abs(np.fft.rfft(x[:,0] if x.ndim>1 else x))**2; fr=np.fft.rfftfreq(len(x),1/SR); c=(np.cumsum(s)/s.sum())
        print('   %-24s long %.2f  peak at %.3f  -10 dB from %.3f to %.3f  -20 from %.3f to %.3f  half its strength under %d Hz, nine tenths %d'%(f[-24:],len(x)/SR,(k/SR)+.004,a[0]/SR,a[-1]/SR,b[0]/SR,b[-1]/SR,fr[np.searchsorted(c,.5)],fr[np.searchsorted(c,.9)]))
