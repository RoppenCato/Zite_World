"""The weapons against the real clothes, pose by pose, in cells of 2 cm: how many of a weapon's points lie in a piece, when, and which part of the haft (y: 0 is the fist, minus is behind it).
    From the studio's folder: python tools/zite/make/moves/plate.py out/game/models/hero/hero_m.glb m greataxe_12 warrior_12,made_warrior_12 ready_two_great swing_two_great_r ..      A weapon in each hand; bladestorm_loop only the right."""
import sys; sys.path.insert(0,'tools/zite'); sys.path.insert(0,'work/moves'); from glb import Glb; import numpy as np
key=lambda p:(lambda q:q[:,0]*4000003+q[:,1]*2003+q[:,2])(np.floor(p/.02).astype(np.int64)+500)
F,sex,wn,ars,*CL=sys.argv[1:]; g=Glb(F); nm=lambda q:[n.get('name','').replace('mixamorig:','') for n in q.nodes]; N=nm(g); R0=g.rest()[0]
def pts(path):
    w=Glb(path); P=[]
    for q in w.nodes:
        if 'mesh' in q and not q['name'].endswith(('_1','_2')):
            for p in w.j['meshes'][q['mesh']]['primitives']:
                a=w.acc(p['attributes']['POSITION']); i=w.acc(p['indices']).astype(int).reshape(-1,3); P+=[a,a[i].mean(1),(a[i[:,0]]+a[i[:,1]])/2]
    P=np.concatenate(P); return P[np.abs(P[:,1])>.12]
P=pts('out/game/models/weapons/%s.glb'%wn)
def grip(h):
    s=-1 if h=='R' else 1; o=np.array([s*.820,1.384,-.003]); x=np.array([s*.940,0,-.340]); y=np.array([s*.340,0,.940]); x/=np.linalg.norm(x); y/=np.linalg.norm(y); B=np.eye(4); B[:3,0]=x; B[:3,1]=y; B[:3,2]=np.cross(x,y); B[:3,3]=o; return B
for ar in ars.split(','):
    a=Glb('out/game/models/armor/%s.glb'%ar); An=nm(a); ix=[N.index(n) if n in N else -1 for n in An]; S={k:a.skins(['%s_%s'%(k,sex)]) for k in ('head','shoulders','chest','legs','feet')}; Ar=a.rest()[0]
    tri={}
    for k in S:
        mi=next(n['mesh'] for n in a.nodes if n.get('name')=='%s_%s'%(k,sex)); tri[k]=[a.acc(p['indices']).astype(int).reshape(-1,3) for p in a.j['meshes'][mi]['primitives']]
    for c in CL:
        G=g.clip(c); bad={}; cache={}
        for f in range(len(G)):
            M=np.array([G[f][i] if i>=0 else Ar[j] for j,i in enumerate(ix)])
            for h in ('R','L')[:1 if c.startswith('blade') else 2]:
                hi=N.index({'R':'RightHand','L':'LeftHand'}[h]); W=G[f][hi]@np.linalg.inv(R0[hi])@grip(h); w=P@W[:3,:3].T+W[:3,3]
                for k,s in S.items():
                    for j_,q in enumerate(s):
                        kk=(f,k,j_)
                        if kk not in cache:
                            v=a.skinned(M,q); i=tri[k][j_] if len(tri[k])==len(s) else tri[k][0]; T=v[i] if i.max()<len(v) else v[None]; cache[kk]=np.unique(key(np.concatenate([v,T.mean(1),(T[:,0]+T[:,1])/2,(T[:,1]+T[:,2])/2,(T[:,0]+T[:,2])/2]) if i.max()<len(v) else v))
                        hit=np.isin(key(w),cache[kk]); n=int(hit.sum()); yy=P[hit,1]
                        if n>2: e=bad.setdefault((h,k),[0,0,0.,'',[]]); e[0]+=1; e[4].append(f); (n>e[1]) and e.__setitem__(slice(1,4),[n,f/30,'y %.2f..%.2f'%(yy.min(),yy.max())])
        print('%-16s %-14s %-18s'%(ar,wn,c),'; '.join('%s %s: %d of %d poses (%.2f-%.2f), most %d points at %.2f %s'%(h,k,e[0],len(G),e[4][0]/30,e[4][-1]/30,e[1],e[2],e[3]) for (h,k),e in bad.items()) or 'clear')
