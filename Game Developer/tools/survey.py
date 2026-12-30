"""What tools/survey.sh found, as a table: seconds and share of his health for a fight, both classes; and for each kind of mob what it has and what it should have (Norm).
	python tools/survey.py C:/folder[,C:/another] [write]        write: into game/data/mobs.json. SOFT=0.6: only so much of the way; MAG=1.2: as if the magician paid so much more
	python tools/survey.py C:/folder[,C:/later] page        every area as a table (of several the last that saw it) for docs/state/rules.md"""
import re,sys,glob,json,os
from collections import defaultdict
def rows(f):
    """each area's line and each kind's, without the fights that never began (he stood behind a wall for 45 s: older runs counted them)"""
    miss=[]; done=True
    for line in open(f,encoding='utf8',errors='replace'):
        m=re.search(r'!! level (\d+): (\w+) \(level (\d+)\) did not fall in 45 s, it has 100 % left, .* is about calm',line)
        if m:
            if done: miss=[]; done=False
            miss.append(f'{m[2]} {int(m[3])-int(m[1]):+d}'); continue
        m=re.match(r'\[ *[\d.]+\] level +(\d+): +([\d.]+) s, +(\d+) % a fight, (\d+) falls in (\d+), (\w+)',line)
        if m:
            if done: miss=[]
            done=True; n=int(m[5]); k=n-len(miss)
            yield 'area',int(m[1]),(k,(float(m[2])*n-45*len(miss))/k if k else 0,float(m[3])*n/k if k else 0,int(m[4])),m[6]; continue
        m=re.match(r'\[ *[\d.]+\] +([\w*]+) ([+-]\d+) +(\d+) fights, +([\d.]+) s, costs +(-?\d+) %, +([\d.]+) at once, (\d+) falls',line)
        if m:
            n=int(m[3]); q=miss.count(f'{m[1]} {m[2]}'); k=n-q
            if k>0: yield 'kind',m[1],(k,(float(m[4])*n-45*q)/k,float(m[5])*n/k,float(m[6]),int(m[7])),None
if 'page' in sys.argv:      # for docs/state/rules.md: every area, both classes
    A={}; Z={a['id']:a['name'] for a in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game','data','zones.json'),encoding='utf8'))['areas']}
    for n in sys.argv[1].split(','):
        for f in glob.glob(f'{n}/*/life.txt'):
            c='w' if 'warrior' in os.path.basename(os.path.dirname(f)) else 'm'
            for what,l,v,a in rows(f):
                if what=='area' and v[0]: A.setdefault((l,a),{})[c]=[v[0],v[1]*v[0],v[2]*v[0],v[3]]      # of several folders the last one counts
    print('| Level | Area | Warrior: seconds | Health | Falls | Magician: seconds | Health | Falls |\n| --- | --- | --- | --- | --- | --- | --- | --- |')
    for (l,a),v in sorted(A.items()): print(f'| {l} | {Z.get(a,a)} | '+' | '.join(f'{v[c][1]/v[c][0]:.0f} | {v[c][2]/v[c][0]:.0f} % | {v[c][3]} of {v[c][0]}' if c in v and v[c][0] else '- | - | -' for c in 'wm')+' |')
    sys.exit()
names=sys.argv[1].split(','); G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game','data','')
HEAVY={"treant":1.15,"mountain_troll":1.15,"stone_golem":1.15,"bog_troll":1.12,"yeti":1.1,"frost_giant":1.2,"fallen_guardian":1.2,"dark_knight":1.1,"sea_serpent":1.12,"mummy":1.08,"ancient_dragon":1.2,"green_slime":0.9,"giant_bee":0.95}
def curve(P,x):
    for (a,p),(b,q) in zip(P,P[1:]):
        if x<=b: return p+(q-p)*max(0,x-a)/(b-a)
    return P[-1][1]
def want_c(l): return curve([(1,8),(2,12),(3,16),(4,20),(6,24),(9,28),(12,31),(60,31)],l)      # the mean of both classes: 25 to 40 % (Robin, 2026-12-30: far too easy before); at level 1 kinder, never free
def want_t(l): return curve([(1,7.5),(3,9),(8,11),(60,12)],l)      # 9 to 13 s, with the way to it
K=defaultdict(lambda:defaultdict(list)); L=defaultdict(dict)
for n in names:
  for f in glob.glob(f'{n}/*/life.txt'):
    c='w' if 'warrior' in os.path.basename(os.path.dirname(f)) else 'm'; lv=None
    for what,k,v,a in rows(f):
        if what=='area': lv=k; o=L[lv].setdefault(c,[0,0,0,0]); o[0]+=v[0]; o[1]+=v[1]*v[0]; o[2]+=v[2]*v[0]; o[3]+=v[3]
        elif lv: K[k][c].append((lv,)+v)
print('level   warrior: s   %  falls of     magician: s   %  falls of')
T={'w':[0,0,0,0],'m':[0,0,0,0]}
for l in sorted(L):
    r=f'{l:5d}  '
    for c in 'wm':
        o=L[l].get(c)
        if o and o[0]:
            r+=f'        {o[1]/o[0]:5.1f} {o[2]/o[0]:4.0f} {o[3]:3d} {o[0]:3d}   '
            if l>=8: T[c]=[a+b for a,b in zip(T[c],o)]
        else: r+=' '*27
    print(r)
for c in 'wm':
    o=T[c]
    if o[0]: print(f'from 8 on, {c}: {o[1]/o[0]:.1f} s, {o[2]/o[0]:.0f} %, {o[3]} falls in {o[0]}')
M=json.load(open(G+'mobs.json',encoding='utf8')); new={}
band=lambda l:[L[q] for q in L if abs(q-l)<=4]
print('kind               levels  warrior s %  | magician s %  | mean  want ->  hp, dmg')
for k in sorted(K,key=lambda k:min(x[0] for c in K[k].values() for x in c)):
    if k not in M or 'rank' in M[k]: continue
    r={}; lv=[x[0] for c in K[k].values() for x in c]; l=sum(lv)/len(lv)
    for c in 'wm':
        x=K[k].get(c,[]); n=sum(a[1] for a in x); b=[o[c] for o in band(l) if c in o]; bn=sum(o[0] for o in b)
        if not bn: continue
        pt=sum(o[1] for o in b)/bn; pc=sum(o[2] for o in b)/bn; w=4
        r[c]=((sum(a[1]*a[2] for a in x)+w*pt)/(n+w),(sum(a[1]*a[3] for a in x)+w*pc)/(n+w),n,(sum(a[1]*a[4] for a in x)+w*1.2)/(n+w))
    MAG=float(os.environ.get('MAG','1')); r={c:(v[0],v[1]*(MAG if c=='m' else 1),v[2],v[3]) for c,v in r.items()}; t=sum(v[0]/(1+0.5*(v[3]-1)) for v in r.values())/len(r); cst=sum(v[1] for v in r.values())/len(r)
    h=HEAVY.get(k,1); fh=max(0.7,min(1.25,(want_t(l)*h/t)**0.7)); left=cst*(0.35+0.65*fh); fd=max(0.45,min(2.2,(want_c(l)*h/max(1.5,left))**0.75))
    soft=float(os.environ.get('SOFT','1')); fh**=soft; fd**=soft; o=M[k]; new[k]=(round(o['hp']*fh,2),round(o['dmg']*fd,2))
    show=lambda c: f'{r[c][0]:5.1f} {r[c][1]:3.0f} ({r[c][2]:2d})' if c in r else ' '*14
    print(f'{k:18s} {min(lv):2d}-{max(lv):2d}  {show("w")} | {show("m")} | {t:4.1f} {cst:3.0f}  want {want_t(l)*h:4.1f} {want_c(l)*h:3.0f}   hp {o["hp"]} -> {new[k][0]}   dmg {o["dmg"]} -> {new[k][1]}')
E=[x for k in K if k.endswith('*') for c in K[k].values() for x in c]
if E: print(f'elites and rares: {sum(x[1] for x in E)} fights, {sum(x[1]*x[2] for x in E)/sum(x[1] for x in E):.0f} s, {sum(x[1]*x[3] for x in E)/sum(x[1] for x in E):.0f} %, {sum(x[5] for x in E)} falls')
print('not met:',[k for k in M if isinstance(M[k],dict) and 'hp' in M[k] and 'rank' not in M[k] and k not in new])
if 'write' in sys.argv:
    for k in M:
        if isinstance(M[k],dict) and M[k].get('like') in new and 'rank' not in M[k]: q=M[k]['like']; p=M[q]['pack']; new[k]=(round(new[q][0]*p,2),round(new[q][1]*p,2))
    out=[]
    for line in open(G+'mobs.json',encoding='utf8').read().split('\n'):
        m=re.match(r'\t"(\w+)": ',line)
        if m and m[1] in new: line=re.sub(r'"hp": [\d.]+, "dmg": [\d.]+',f'"hp": {new[m[1]][0]}, "dmg": {new[m[1]][1]}',line,count=1)
        out.append(line)
    open(G+'mobs.json','w',encoding='utf8',newline='\n').write('\n'.join(out)); print('written')
