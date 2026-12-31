"""Each blow of the recording: when it begins, when the point of the blade goes fastest, when it lands, and when its whoosh is loudest (from the tape itself).   python tools/mix/blades.py n17_weapons
Then the tape around each landing. The scene is `weapons` of mixbot.gd, which writes blades.txt."""
import sys, collections; sys.dont_write_bytecode=True; sys.path.insert(0,'tools/mix'); sys.path.insert(0,'tools')
from measure import *; from measure import _raw
def tell(d, say=True):
    x=_raw(d,'effects').mean(1)*BUS['effects']; w=weighted(x); A=collections.OrderedDict(); cur=None
    for l in open(d+'/blades.txt',encoding='utf-8'):
        q=l.rstrip('\n').split('\t')
        if len(q)<3 or (q[1]=='tip' and len(q)<4) or (q[1]=='lands' and len(q)<5): continue
        t=float(q[0])
        if q[1]=='holds': cur=q[2]; A[cur]={'tip':[],'lands':[],'a':t}
        elif q[1]=='tip': A[cur]['tip'].append((t,float(q[2]),q[3])); A[cur]['b']=t
        else: A[cur]['lands'].append((t,q[2],float(q[3]),q[4]))
    S=[(float(q[0]),q[1],float(q[2])) for q in (l.rstrip('\n').split('\t') for l in open(d+'/list.txt',encoding='utf-8')) if len(q)>3 and q[0][:1].isdigit() and q[1]!='beds']
    R={}
    for k,a in A.items():
        begins=[]; last='-'
        for i,(t,v,m) in enumerate(a['tip']):
            if m!='-' and (last=='-' or last!=m or (i>1 and a['tip'][i-1][2]!='-' and any(s[1].startswith(('swing_','m_wand','m_staff')) and abs(s[0]-t)<.02 for s in S) and begins and t-begins[-1][0]>1)): begins.append((t,m))
            last=m
        rows=[]
        for t,m in begins:
            L=[y for y,*_ in a['lands'] if t<=y<t+1.4]
            if not L: continue
            T=[(y,v) for y,v,_ in a['tip'] if t<=y<=L[0]+.12]; top=max(T,key=lambda q:q[1])
            if k in('staff','wand'): sw=[(y,n) for y,n,_ in S if n in('m_wand','m_staff') and t-.05<=y<t+.6]; 
            else: sw=[(y,n) for y,n,_ in S if n.startswith('swing_') and t-.05<=y<t+.6]
            y0=sw[0][0]-.034 if sw else t; y1=min(L[0]-.002, y0+.75); s=w[int(y0*SR):int(y1*SR)]; e=frames(s,.012,.002); pk=int(e.argmax()); hit=float(db(frames(w[int(L[0]*SR)-1600:int((L[0]+.2)*SR)],.05,.005).max()))
            s2=w[int(y0*SR):int((y0+.75)*SR)]
            rows.append((m,top[0]-t,L[0]-t,y0+pk*.002-t,float(db(frames(s,.05,.005).max())) if len(s)>2500 else -99.,hit,sw[0][1] if sw else '-',top[1]))
        R[k]=rows
        if say and rows:
            print('%-11s %d blows'%(k,len(rows)))
            for m in dict.fromkeys(r[0] for r in rows):
                q=[r for r in rows if r[0]==m]; f=lambda i:np.mean([r[i] for r in q]); print('   %-9s x%-2d point fastest +%.2f (%.0f m/s)  lands +%.2f  whoosh (%s) loudest +%.2f: %.2f s before it lands   whoosh %.1f dB, the hit %.1f'%(m,len(q),f(1),f(7),f(2),q[0][6],f(3),f(2)-f(3),f(4),f(5)))
    return R
"""How loud every 15 ms, from .3 s before the hit is first heard to .1 after (the middle of all blows of a weapon)."""
def around(d):
    x=_raw(d,'effects').mean(1)*BUS['effects']; w=weighted(x); cur=None; A={}
    S=[(float(q[0]),q[1]) for q in (l.rstrip('\n').split('\t') for l in open(d+'/list.txt',encoding='utf-8')) if len(q)>3 and q[0][:1].isdigit() and q[1].startswith(('swing_','strike_flesh'))]
    for l in open(d+'/blades.txt',encoding='utf-8'):
        q=l.rstrip('\n').split('\t')
        if len(q)<3: continue
        if q[1]=='holds': cur=q[2]
        if q[1]=='lands' and len(q)>4: A.setdefault(cur,[]).append(float(q[0]))
    for k,L in A.items():
        if k in('staff','wand'): continue
        R=[]
        for t in L:
            a=int((t-.05)*SR); s=np.abs(x[a:a+int(.16*SR)]); p=s.max(); on=a+int(np.flatnonzero(s>p*.35)[0])      # the hit's first sound on the tape
            b=on-int(.30*SR)
            if b<0: continue
            e=[np.sqrt((w[b+j*720:b+(j+1)*720]**2).mean()) for j in range(27)]; R.append(db(np.array(e)+1e-6))
            sw=[y for y,n in S if n.startswith('swing_') and t-.7<y<=t+.05]
        m=np.median(np.array(R),0); q=m[:20]; print('%-11s x%-2d hit starts %.3f after the count; the whoosh before it: top %.0f dB, %.3f s before; every 15 ms: %s | %s'%(k,len(R),on/SR-t,q.max(),(20-int(q.argmax())-.5)*.015,' '.join('%.0f'%v for v in q),' '.join('%.0f'%v for v in m[20:])))
if __name__=='__main__':
    for d in sys.argv[1:]: print(d); tell('work/mix/'+d); around('work/mix/'+d)
