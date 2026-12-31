"""the hero dressed, side by side: python tools/zite/see/dress.py out.png view  sex:face:hair:beard:set:clip:t:weapon[:shield] ..."""
import sys,os,subprocess; from concurrent.futures import ThreadPoolExecutor; from PIL import Image
out,view,*who=sys.argv[1:]; O='out/game/models/'
def one(i):
    s,f,h,b,a,clip,t,w,*sh=who[i].split(':'); W=['body','under','face_'+f,'eyes_'+f,'iris_'+f,'brows_'+f,'hair_'+h]+(['beard_'+b] if b!='0' else [])+['%s_%s'%(k,s) for k in 'head shoulders chest hands legs feet'.split() if not (k=='head' and a[0]=='-')]
    a=a.lstrip('-'); p='work/percy/_d%d.png'%i; c=[sys.executable,'tools/zite/look.py','one',O+'hero/hero_%s.glb'%s,p,'w=460','h=640','view='+view,'clip='+clip,'t='+t,'high=2.7','mid=1.05','over=%sarmor/%s.glb'%(O,a),'wear='+','.join(W),'dye=hair_%s:%s,brows_%s:%s,beard_%s:%s'%(h,'c98b4a' if s=='m' else 'b4543a',f,'a06a3a',b,'c98b4a')]
    if w: c.append('hold=R:%sweapons/%s.glb'%(O,w))
    if sh: c.append('hold=arm:%sweapons/%s.glb'%(O,sh[0]))
    r=subprocess.run(c,capture_output=True,text=True); 
    if not os.path.exists(p): print(r.stdout[-600:],r.stderr[-600:])
    return p
for i in range(len(who)):
    try: os.remove('work/percy/_d%d.png'%i)
    except OSError: pass
P=list(ThreadPoolExecutor(2).map(one,range(len(who)))); I=[Image.open(p).convert('RGB') for p in P if os.path.exists(p)]
im=Image.new('RGB',(sum(i.width for i in I),I[0].height)); x=0
for i in I: im.paste(i,(x,0)); x+=i.width
im.save(out); print(im.size)
