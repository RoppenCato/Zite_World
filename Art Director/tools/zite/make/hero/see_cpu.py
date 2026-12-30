"""Him or her in armour, drawn on the processor alone (Blender), for when somebody plays and the graphics card is theirs. Cloth is seen from both sides, as in the game; the light is only like the game's.
    LIMIT=300 python tools/zite/bl.py tools/zite/make/hero/see_cpu.py work/x.png out/game/models/armor/warrior_00.glb out/game/models/hero/hero_f.glb [views=0:4,-42:8] [wear=body,face_1,chest_f,..] [high=.6 mid=1.25] [px=420] [clip=idle t=0] [wire=1: the faces of chest_*] [plain=1]
One picture a view: x_0.png, x_1.png ... Paths from the studio's folder."""
import os, sys, math; HERE=os.path.dirname(os.path.abspath(__file__)); Z=os.path.dirname(os.path.dirname(HERE)); AD=os.path.dirname(os.path.dirname(Z)); sys.path.insert(0,Z); import numpy as np, bpy
from glb import Glb; from zw import args
from mathutils import Vector
a=args(); K=dict(q.split('=',1) for q in a if '=' in q); A=[q for q in a if '=' not in q]; px=int(K.get('px',420)); high=float(K.get('high',.6)); mid=float(K.get('mid',1.25)); wear=K.get('wear','body,face_1,hair_1,chest_f,legs_f,shoulders_f,hands_f').split(',')
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.render.threads_mode='FIXED'; sc.render.threads=5; sc.cycles.samples=int(K.get('spp',20)); sc.cycles.use_denoising=True; sc.cycles.max_bounces=2; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=px
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.60,.62,1,1); b.inputs[1].default_value=.55
def mat(col=None):
    m=bpy.data.materials.new('m'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); L=n.links.new; o=n.nodes.new('ShaderNodeOutputMaterial'); d=n.nodes.new('ShaderNodeBsdfDiffuse'); L(d.outputs[0],o.inputs[0])
    if col: d.inputs[0].default_value=col
    else: v=n.nodes.new('ShaderNodeVertexColor'); v.layer_name='Col'; L(v.outputs[0],d.inputs[0])
    return m
paint=mat(); plain=mat((.55,.5,.5,1)); hero=Glb(os.path.join(AD,A[2])); arm=Glb(os.path.join(AD,A[1])); clip=K.get('clip','idle'); t=float(K.get('t',0))
H=hero.clip(clip); k=min(int(round(t*30)),len(H)-1); G=H[k]; nm={q.get('name','').replace('mixamorig:',''):i for i,q in enumerate(hero.nodes)}
def put(g,name):
    # he has not the four soft bones: what hangs on them goes with the spine and the hips
    for q in g.nodes:
        if q.get('name')!=name or 'mesh' not in q: continue
        sk=g.j['skins'][q['skin']]; ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); J=[nm[n if n in nm else {'b':'Spine2','s':'Hips'}[n[0]]] for n in (g.nodes[i].get('name','').replace('mixamorig:','') for i in sk['joints'])]; M=G[J]@ib
        for p in g.j['meshes'][q['mesh']]['primitives']:
            B=p['attributes']; P=g.acc(B['POSITION']); N=g.acc(B['NORMAL']); C=g.acc(B['COLOR_0']); C=C if C.shape[1]>3 else np.c_[C,np.ones(len(C))]; j=g.acc(B['JOINTS_0']).astype(int); wt=g.acc(B['WEIGHTS_0']); X=np.einsum('nk,nkij->nij',wt,M[j]); P=np.einsum('nij,nj->ni',X[:,:3,:3],P)+X[:,:3,3]; N=np.einsum('nij,nj->ni',X[:,:3,:3],N); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); F=g.acc(p['indices']).astype(int).reshape(-1,3)
            up=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],1); me=bpy.data.meshes.new(name); me.from_pydata(up(P).tolist(),[],F.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(F)); c=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',C.astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(up(N).tolist()); me.materials.append(plain if K.get('plain') and name!='body' else paint); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
            if K.get('wire') and name.startswith('chest'):
                m=o.copy(); m.data=me.copy(); sc.collection.objects.link(m); q2=m.modifiers.new('w','WIREFRAME'); q2.thickness=.0012; m.data.materials.clear(); m.data.materials.append(mat((0,0,.1,1)))
for n in wear: put(arm if n.endswith(('_f','_m')) else hero,n)
l=bpy.data.lights.new('s','SUN'); l.energy=3.6; l.angle=.03; l.color=(1,.93,.78); so=bpy.data.objects.new('s',l); sc.collection.objects.link(so); c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=high; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; ims=[]
for v in K.get('views','0:4,-42:8,-90:4').split(','):
    y,p=(math.radians(float(q)) for q in v.split(':')); d=Vector((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p))); co.location=Vector((0,0,mid))+d*4; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s=Vector((math.sin(y-.7),-math.cos(y-.7),1.1)); so.rotation_euler=(-s).to_track_quat('-Z','Y').to_euler()
    f=os.path.join(AD,os.path.splitext(A[0])[0])+'_%d.png'%len(ims); sc.render.filepath=f; bpy.ops.render.render(write_still=True); ims.append(f)
print('DONE',ims)
