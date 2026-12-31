"""How a blow is built, by number (docs/rules.md 53): the step, the hips' way forward and down, the heel, who is fastest when and how fast the head of the weapon goes; and roughly how near each weapon comes to his body.
    From the studio's folder: python tools/zite/make/moves/blow.py file.glb swing_two_great_r:.35 ready_two_great [w=greataxe_12] [hands=R]      (clip:when it lands; hands=R: only the right hand holds something)"""
import sys; sys.path.insert(0,'tools/zite'); from glb import Glb; import numpy as np
g=Glb(sys.argv[1]); nm={q.get('name','').replace('mixamorig:',''):i for i,q in enumerate(g.nodes)}
W=[a for a in sys.argv[2:] if '=' not in a]; K=dict(a.split('=') for a in sys.argv[2:] if '=' in a); two=K.get('hands','RL')
wp=Glb('out/game/models/weapons/%s.glb'%K.get('w','greataxe_12')); P=[]
for q in wp.nodes:
    if 'mesh' in q: P+= [wp.acc(p['attributes']['POSITION']) for p in wp.j['meshes'][q['mesh']]['primitives']]
P=np.concatenate(P)[::3]; P=P[np.abs(P[:,1])>.09]      # the fist itself is not asked
def grip(h):
    s=-1 if h=='R' else 1; o=np.array([s*.820,1.384,-.003]); e=np.array([s*.940,0,-.340]); m=np.array([-.340 if h=='R' else .340,0,.940]); e/=np.linalg.norm(e); m/=np.linalg.norm(m); return o,e,m
R0=g.rest()[0]
def world(G,h):
    o,x,y=grip(h); 
    B=np.eye(4); B[:3,1]=y; B[:3,0]=x; B[:3,2]=np.cross(x,y); B[:3,3]=o; i=nm[{'R':'RightHand','L':'LeftHand'}[h]]; return G[i]@np.linalg.inv(R0[i])@B
CAP=[('Hips','Spine2',.19),('Spine2','Neck',.17),('Neck','Head',.10),('LeftUpLeg','LeftLeg',.115),('RightUpLeg','RightLeg',.115),('LeftLeg','LeftFoot',.085),('RightLeg','RightFoot',.085),('LeftArm','LeftForeArm',.075),('RightArm','RightForeArm',.075),('LeftForeArm','LeftHand',.055),('RightForeArm','RightHand',.055)]
def dist(p,a,b): ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-(a+t[:,None]*ab),axis=1)
yaw=lambda M,R:np.degrees(np.arctan2(*( (M[:3,:3]@np.linalg.inv(R[:3,:3]))[[0,2],2])))
for c in W:
    c,_,hit=c.partition(':'); G=g.clip(c); n=len(G); at=lambda b:G[:,nm[b],:3,3]; H=at('Hips'); line=c+' %.2f s'%((n-1)/30)
    if hit:
        k=int(round(float(hit)*30)); hy=np.array([yaw(G[i,nm['Hips']],R0[nm['Hips']]) for i in range(n)]); cy=np.array([yaw(G[i,nm['Spine2']],R0[nm['Spine2']]) for i in range(n)]); w=slice(0,min(n,k+8)); L=at('LeftToeBase'); hl=G[:,nm['RightFoot'],1,3]
        line+=' | step %.0f cm, hips %.0f forward %.0f down, back heel +%.0f cm, hips turn %.0f, chest %.0f'%(100*np.ptp(L[w,2]),100*(H[w,2].max()-H[:k+1,2].min()),100*(H[:k+1,1].max()-H[w,1].min()),100*(hl[w].max()-hl[0]),np.ptp(hy[w]),np.ptp(cy[w]))
        a=int(np.argmin(np.abs(np.arange(n)-0))); v=lambda y:np.argmax(np.abs(np.diff(y[max(0,k-8):k+8])))+max(0,k-8)
        hd={h:np.array([(world(G[i],h)@[0,1.1,0,1])[:3] for i in range(n)]) for h in two}; line+=' | fastest: hips %.2f chest %.2f'%(v(hy)/30,v(cy)/30)+''.join(' head%s %.2f (%.0f m/s)'%(h,np.argmax(np.linalg.norm(np.diff(q,axis=0),axis=1))/30,np.linalg.norm(np.diff(q,axis=0),axis=1).max()*30) for h,q in hd.items())
    print(line)
    for h in two:
        best=[]; low=9
        for i in range(n):
            M=world(G[i],h); p=P@M[:3,:3].T+M[:3,3]; low=min(low,p[:,1].min())
            for a,b,r in CAP:
                if {'R':'Right','L':'Left'}[h] in a and ('ForeArm' in a or 'Arm' in a and 'Fore' not in a): continue
                d=dist(p,G[i,nm[a],:3,3],G[i,nm[b],:3,3])-r; j=int(d.argmin()); best.append((d[j],i/30,a,round(float(P[j,1]),2)))
        best.sort(); seen={}; [seen.setdefault(q[2],q) for q in best]; print('   ',h,'lowest %.2f'%low,'nearest:',', '.join('%s %+.0f cm at %.2f (y %.2f)'%(k,100*q[0],q[1],q[3]) for k,q in list(seen.items())[:4]))
    if two=='RL':
        m=9
        for i in range(n):
            A=world(G[i],'R'); B=world(G[i],'L'); a=P[::9]@A[:3,:3].T+A[:3,3]; b=P[::9]@B[:3,:3].T+B[:3,3]; d=np.sqrt(((a[:,None]-b[None])**2).sum(-1)).min(); m=min(m,d); mi=i if m==d else mi
        print('    the two weapons come within %.0f cm at %.2f'%(100*m,mi/30))
