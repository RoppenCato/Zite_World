"""The icons' photographer (Blender): takes things from things_*.py, lights each six ways in white, and lays the pictures down for the painter (paint.py), who gives every light its colour.
    python tools/zite/bl.py tools/zite/make/icons/studio.py sword hammer ...        named ones
    python tools/zite/bl.py tools/zite/make/icons/studio.py all | new               every one, or only those not there yet (or older than nothing)
Out: work/icons/obj/<name>.npz: a (how much it covers), key (from the upper left before it), amb (the sky all round), rl rr (from behind, left and right), low (from below), glow (what shines by itself); 512 x 512, linear."""
import os, sys, math, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from zw import *
import bpy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))); OUT = os.path.join(ROOT, 'work', 'icons', 'obj'); os.makedirs(OUT, exist_ok=True)
THINGS = {}
class Part:
    """a skin and what it is made of: paint, metal, glass, gloss; r how rough (0 a mirror)"""
    def __init__(s, skin, mat='paint', r=None): s.s, s.mat, s.r = skin, mat, {'paint': .62, 'metal': .30, 'glass': .06, 'gloss': .16}[mat] if r is None else r
def met(s, col='steel', r=.30, k=1.0):
    """true metal: its colour is what it throws back"""
    c = {'steel': '#b9c6de', 'silver': '#e4ecfa', 'iron': '#7c86a4', 'dark': '#4c5078', 'gold': '#ffc04a', 'bronze': '#d98f4c', 'copper': '#ea8055', 'brass': '#eebb58', 'obsidian': '#3f3668', 'rose': '#f5a48c', 'blue': '#5c86dc', 'red': '#d8433c', 'verdigris': '#58c4a0'}.get(col, col); s.paint(C(c)); return Part(s, 'metal', r)
def glass(s, col=None, r=.06):
    if col is not None: s.paint(C(col))
    return Part(s, 'glass', r)
def gloss(s, r=.16): return Part(s, 'gloss', r)
def thing(view=(-25, 12), roll=0, fov=24, brush=.6, fin=True, edge=.45):
    """marks a function as a thing: view (yaw, pitch) in degrees as it is seen, roll: turned in the picture against the clock"""
    def f(fn): THINGS[fn.__name__] = dict(fn=fn, view=view, roll=roll, fov=fov, brush=brush, fin=fin, edge=edge); return fn
    return f
def flat(L):
    o = []
    for q in (L if isinstance(L, (list, tuple)) else [L]):
        if q is None: continue
        if isinstance(q, (list, tuple)): o += flat(q)
        else: o.append(q if isinstance(q, Part) else Part(q))
    return o
def _mat(kind, r):
    n = '%s_%.2f' % (kind, r); m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; t.links.new(v.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = r
    if kind == 'metal': b.inputs['Metallic'].default_value = 1.0
    if kind == 'gloss': b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .06; b.inputs['Roughness'].default_value = max(r, .25)
    if kind == 'glass': b.inputs['Transmission Weight'].default_value = .86; b.inputs['IOR'].default_value = 1.42; b.inputs['Coat Weight'].default_value = .6
    if kind == 'paint': b.inputs['Subsurface Weight'].default_value = .0
    e = t.nodes.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = 0.0; e.name = 'glowk'; i = t.nodes.new('ShaderNodeMath'); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1.0; t.links.new(v.outputs['Alpha'], i.inputs[1]); t.links.new(i.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], b.inputs['Emission Strength']); t.links.new(v.outputs['Color'], b.inputs['Emission Color']); return m
def _obj(p, name):
    s = p.s; n = s.n if s.n is not None else s.normals(); me = bpy.data.meshes.new(name); me.from_pydata(s.p.tolist(), [], s.f.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(s.f)); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([zw_lin(s.c), np.clip(s.a, 0, 1)[:, None]], 1).ravel()); me.normals_split_custom_set_from_vertices(unit(n).tolist()); me.update(); me.materials.append(_mat(p.mat, p.r)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def zw_lin(c): c = np.clip(c, 0, 1); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def setup(N=512, spp=40):
    sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; ok = ''
    for k in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = k; pr.get_devices(); on = 0
            for d in pr.devices: d.use = d.type == k; on += d.use
            if on: ok = k; break
        except Exception as e: print('no', k, e)
    sc.cycles.device = 'GPU' if ok else 'CPU'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.max_bounces = 6; sc.cycles.transmission_bounces = 6; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.sample_clamp_indirect = 4
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = N; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; g = t.nodes.new('ShaderNodeTexCoord'); x = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); t.links.new(g.outputs['Generated'], x.inputs[0]); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1; t.links.new(x.outputs['Z'], mr.inputs[0]); t.links.new(mr.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], bg.inputs[0])
    e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.10, .10, .10, 1); e[1].position = 1; e[1].color = (1, 1, 1, 1)
    for p, v in ((.40, .05), (.52, .16), (.66, .85), (.76, .30)): q = e.new(p); q.color = (v, v, v, 1)
    def area(name, pos, size, power):
        l = bpy.data.lights.new(name, 'AREA'); l.shape = 'DISK'; l.size = size; l.energy = power; o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector((0, 0, 0)) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o
    L = {'key': [area('key', (-1.7, -2.3, 2.3), 1.3, 330)], 'rl': [area('rl', (-2.4, 1.9, 1.3), 1.5, 420), area('rl2', (-1.6, 2.3, -1.2), 1.0, 90)], 'rr': [area('rr', (2.5, 1.8, .7), 1.5, 420), area('rr2', (1.7, 2.2, 1.9), 1.0, 90)], 'low': [area('low', (.5, -1.5, -2.6), 1.6, 260)]}
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; print('light by', ok or 'CPU'); return sc, L, bg, cam
def shoot(name, T, sc, L, bg, cam, N=512):
    t0 = time.time(); parts = flat(T['fn']())
    if T['fin']:      # the painter's hand over what is painted (not over metal and glass: they have the light itself)
        pp = [p for p in parts if p.mat in ('paint', 'gloss')]
        if pp:
            for p in pp:
                if p.s.n is None: p.s.normals()
            cnt = [len(p.s.p) for p in pp]; f = fuse([p.s for p in pp]); finish(f, ao=.75, brush=T['brush'], edge=T['edge'], sun=.15, low=.25, ground=None, rays=10); i = 0
            for p, n in zip(pp, cnt): p.s.c = f.c[i:i + n]; i += n
    M = R(T['view'][1], 0, 0) @ R(0, 0, T['view'][0]); M = R(0, -T['roll'], 0) @ M; al = np.concatenate([p.s.p for p in parts]) @ M.T; lo, hi = al.min(0), al.max(0); mid = (lo + hi) / 2; S = 2.0 / max((hi - lo)[[0, 2]].max(), 1e-6); os_ = []
    d = 1 / math.tan(math.radians(T['fov'] / 2)); P = (al - mid) * S; dist = d * 1.0 + P[:, 1].min() * 0 + 1.0; off = V(0, 0); sc_ = 1.0
    for _ in range(12):      # fits the frame as seen, near things larger
        y = P[:, 1] * sc_ + dist; u = (P[:, 0] * sc_ - off[0]) / y * d; v = (P[:, 2] * sc_ - off[1]) / y * d; e = max(np.ptp(u), np.ptp(v)) / 2; cu, cv = (u.max() + u.min()) / 2, (v.max() + v.min()) / 2; off = off + V(cu, cv) * dist / d; sc_ *= .93 / e
    for i, p in enumerate(parts):
        n = unit(p.s.n if p.s.n is not None else p.s.normals()) @ M.T; p.s.p = (p.s.p @ M.T - mid) * S * sc_ - np.array([off[0], 0, off[1]]); p.s.n = n; os_.append(_obj(p, 'o%d' % i))
    cam.location = (0, -dist, 0); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.lens_unit = 'FOV'; cam.data.angle = math.radians(T['fov']); o = {}
    glows = any((p.s.a < .999).any() for p in parts); tmp = os.path.join(OUT, '_%d.exr' % os.getpid())
    for k in ('key', 'amb', 'rl', 'rr', 'low') + (('glow',) if glows else ()):
        for q, z in L.items():
            for l in z: l.hide_render = q != k
        bg.inputs[1].default_value = 1.0 if k == 'amb' else 0.0
        for m in bpy.data.materials:
            if m.use_nodes and 'glowk' in m.node_tree.nodes: m.node_tree.nodes['glowk'].inputs[1].default_value = 1.6 if k == 'glow' else 0.0
        sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp, check_existing=False); im.colorspace_settings.name = 'Non-Color'; a = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a = a.reshape(N, N, 4)[::-1]; o[k] = a[..., :3].astype(np.float16)
        if k == 'key': o['a'] = a[..., 3].astype(np.float16)
    os.remove(tmp); np.savez_compressed(os.path.join(OUT, name + '.npz'), **o)
    for q in os_: me = q.data; bpy.data.objects.remove(q, do_unlink=True); bpy.data.meshes.remove(me)
    print('%s %d triangles %.1f s' % (name, sum(len(p.s.f) for p in parts), time.time() - t0))
def main(a):
    sys.modules['studio'] = sys.modules['__main__']
    for f in sorted(os.listdir(HERE)):
        if f.startswith('things_') and f.endswith('.py'): importlib.import_module(f[:-3])
    names = list(THINGS) if a and a[0] in ('all', 'new') else a
    if a and a[0] == 'new': names = [n for n in names if not os.path.exists(os.path.join(OUT, n + '.npz'))]
    bad = [n for n in names if n not in THINGS]
    if bad: print('no such thing:', bad)
    if not [n for n in names if n in THINGS]: return
    rig_ = setup(); fail = []
    for n in names:
        if n not in THINGS: continue
        try: shoot(n, THINGS[n], *rig_)
        except Exception as e:
            import traceback; fail.append(n); print('FAULT in', n, '|', ' / '.join(l.strip() for l in traceback.format_exc().splitlines()[-5:]).replace('Traceback', 'trace'))
            for q in [q for q in bpy.data.objects if q.type == 'MESH']: bpy.data.objects.remove(q, do_unlink=True)
    print(len(names) - len(fail), 'taken', ('FAILED: ' + ' '.join(fail)) if fail else '')
if __name__ == '__main__': main(args())
