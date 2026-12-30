"""The map's painted corners and signs, photographed (Blender): each land's own trees, flowers and stones from out/game/models, laid into a corner; mapart.py draws the line round them and makes the frames.
    python tools/zite/bl.py tools/zite/make/ui/corners.py all | sunblossom_top sunblossom_foot town lair ...
A picture is 100 wide and 100 high, u to the right, v down. _top is the upper left corner (0, 0), _foot the lower left (0, 100); the right ones are the same, mirrored by the game.
A thing: (model, u, v, height, turn in the picture with the clock, yaw, more). It stands on (u, v). Later ones lie nearer.
Out: work/mapart/<name>.npz: rgb (as seen), a, d (how near)"""
import os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); Z = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, Z)
import numpy as np, bpy
from zw import args
from glb import Glb
ROOT = os.path.dirname(os.path.dirname(Z)); M = os.path.join(ROOT, 'out', 'game', 'models'); OUT = os.path.join(ROOT, 'work', 'mapart'); os.makedirs(OUT, exist_ok=True)
N = 768
S = {}
def nat(z): return lambda n, u, v, h, turn=0, yaw=0, **k: (n if '/' in n else 'nature/%s/%s' % (z, n), u, v, h, turn, yaw, k)
def crown(t, big, mid, low, hs=(84, 60, 58)):
    """three boughs out of the corner: inward, along the top, down the side; their trunks lie outside"""
    return [t(mid, 2, -16, hs[1], 112, 40, crown=1), t(low, -16, 2, hs[2], 158, 200, crown=1), t(big, -15, -15, hs[0], 135, 0, crown=1)]
t = nat('sunblossom')
S['sunblossom_top'] = crown(t, 'blossom_c', 'blossom_a', 'blossom_b', (74, 58, 56)) + [t('bush_c', 0, 0, 24, 135), t('flowerbush_a', 48, 7, 14, 168, 30), t('flowerbush_b', 7, 50, 14, 102, 60), t('fern_a', 66, 9, 12, 176), t('fern_b', 9, 68, 12, 94), t('clover_a', 82, 9, 8, 178)]
S['sunblossom_foot'] = [t('bush_b', 6, 97, 46), t('sunflower_a', 36, 95, 50, 6, 30), t('sunflower_a', 17, 96, 74, -4), t('fern_b', 4, 74, 17, 60), t('bluebell_a', 5, 58, 15, 76), t('boulder_a', 12, 101, 22), t('flowerbush_a', 27, 101, 25), t('tulip_a', 48, 100, 24, 4), t('flowerbush_b', 6, 90, 20, 14, 40), t('poppy_a', 63, 100, 19, 4), t('mushrooms_a', 41, 102, 15), t('daisy_a', 78, 100, 12, 5), t('buttercup_a', 91, 100, 9, 6)]
t = nat('moonwhisper')
S['moonwhisper_top'] = [t('web_a', 26, 56, 46)] + crown(t, 'moontree_b', 'moontree_a', 'elder_a', (66, 54, 54)) + [t('vines_a', 48, 8, 46), t('vines_a', 68, 8, 30, 0, 60), t('vines_a', 13, 46, 38, 0, 20), t('bush_a', 0, 0, 24, 135), t('gleamcaps_a', 9, 50, 11, 88), t('gleamcaps_b', 82, 9, 9, 176), t('glowfern_a', 60, 9, 9, 176)]
S['moonwhisper_foot'] = [t('glowcap_c', 7, 95, 48, -6), t('glowcap_a', 43, 97, 38, 8, 20), t('glowcap_b', 24, 98, 64, 2), t('glowfern_b', 4, 72, 14, 70), t('gleamcaps_b', 4, 56, 12, 82), t('crystal_a', 34, 101, 24), t('rock_b', 10, 102, 25), t('moonflower_c', 58, 100, 27, 4), t('glowfern_a', 22, 101, 18), t('moonflower_b', 72, 100, 17, 4), t('gleamcaps_a', 47, 102, 14), t('moonflower_a', 85, 100, 13, 6)]
t = nat('dragonspine')
S['dragonspine_top'] = [t('spire_a', -4, -6, 66, 118), t('spire_a', -6, -4, 64, 152, 90), t('crystal_giant_b', 6, -8, 48, 105), t('crystal_giant_a', -8, 6, 48, 165, 40), t('crystal_giant_a', -6, -6, 70, 135), t('rock_a', -4, 0, 18, 135), t('crystal_small_a', 46, 7, 18, 170), t('crystal_small_b', 7, 46, 18, 100), t('heather_a', 62, 9, 12, 176), t('heather_a', 9, 62, 12, 94, 90), t('fern_a', 78, 9, 9, 176)]
S['dragonspine_foot'] = [t('pine_a', 9, 96, 82, -3), t('snowpine_a', 27, 97, 62, 2), t('crystal_giant_a', 44, 98, 46, 8), t('dwarfpine_a', 3, 74, 22, 50), t('boulder_a', 17, 102, 26), t('crystal_giant_b', 31, 101, 34, -4, 30), t('fern_a', 4, 56, 12, 80), t('heather_a', 48, 101, 18), t('bush_a', 5, 95, 19), t('crystal_small_a', 61, 100, 22, 6), t('alpine_b', 72, 100, 13), t('rock_c', 78, 101, 14), t('alpine_a', 90, 100, 10, 5)]
t = nat('crownlands')
S['crownlands_top'] = crown(t, 'blossom_b', 'plane_a', 'blossom_b', (70, 54, 54)) + [t('rosebush_a', 0, 0, 22, 135), t('rosebush_b', 60, 4, 22, 176), t('rosebush_a', 46, 7, 13, 172, 60), t('rosebush_a', 7, 52, 13, 98, 120), t('rosebush_a', 72, 8, 10, 176, 200), t('rosebush_a', 8, 70, 9, 94, 20)]
S['crownlands_foot'] = [t('cypress_a', 8, 96, 84, -2), t('cypress_b', 25, 97, 62, 2), t('topiary_a', 43, 98, 42), t('rosebush_b', 5, 78, 26, 52), t('hedge_a', 12, 102, 17), t('rosebush_a', 27, 102, 24), t('flowerbed_a', 58, 101, 17), t('rosebush_a', 5, 60, 13, 78, 80), t('lily_a', 76, 100, 9), t('rock_b', 43, 102, 9), t('flowerbed_b', 90, 100, 8)]
t = nat('goldsands')
S['goldsands_top'] = [t('palm_b', 48, 56, 56, 0, 200, crown=1, bare=.74), t('palm_b', 2, 88, 58, 0, 80, crown=1, bare=.74), t('palm_a', 16, 84, 90, 0, 0, crown=1, bare=.74), t('aloe_a', 2, 2, 22, 135), t('aloe_a', 72, 8, 12, 172), t('aloe_a', 8, 68, 12, 98, 60)]
S['goldsands_foot'] = [t('palm_a', 6, 98, 88, 6), t('obelisk_a', 28, 98, 72), t('cactus_b', 47, 98, 40, 4), t('papyrus_a', 5, 76, 22, 52), t('aloe_a', 5, 60, 12, 76), t('ruin_column_a', 13, 101, 42, -7), t('cactus_a', 62, 100, 28), t('skull_a', 33, 101, 18, 0, 30), t('desertrose_a', 21, 102, 20), t('aloe_a', 50, 102, 16), t('desertrose_a', 75, 100, 15), t('cactus_c', 88, 100, 12)]
t = nat('mistveil')
S['mistveil_top'] = [t('willow_b', 22, 74, 88, 0, 40, crown=1), t('willow_a', 6, 78, 92, 0, 0, crown=1), t('willow_c', 54, 44, 54, 0, 60, crown=1), t('mushrooms_a', 0, 0, 24, 135), t('fern_a', 72, 9, 12, 172), t('mushrooms_b', 8, 62, 13, 96), t('fern_a', 8, 78, 11, 94)]
S['mistveil_foot'] = [t('cattail_a', 10, 96, 76, -4), t('reeds_a', 28, 97, 62, 4), t('mushrooms_a', 46, 98, 42, 4), t('reeds_b', 4, 78, 24, 48), t('mushrooms_b', 5, 62, 14, 76), t('pitcher_a', 24, 101, 34), t('rock_b', 8, 102, 28), t('mushrooms_b', 62, 100, 25), t('fern_a', 40, 102, 14), t('reeds_b', 76, 100, 18, 5), t('lily_b', 57, 102, 9), t('glowmoss_a', 88, 100, 10)]
t = nat('frostfang')
S['frostfang_top'] = [t('icicles_a', 50, 10, 30), t('icicles_a', 78, 9, 20, 0, 180), t('fir_a', 4, -12, 50, 110, 40), t('fir_c', -12, 4, 50, 160, 90), t('iceshard_d', -6, -6, 58, 135), t('icicles_a', 13, 48, 24, 0, 10), t('snowdrift_a', 0, 4, 18, 135), t('iceshard_a', 40, 7, 15, 172), t('iceshard_c', 7, 46, 15, 98), t('frostflower_a', 9, 64, 11, 94)]
S['frostfang_foot'] = [t('fir_a', 9, 97, 82, -3), t('fir_b', 27, 98, 60, 2), t('iceshard_d', 46, 98, 46, 7), t('icespire_a', 4, 78, 24, 46), t('iceshard_c', 32, 101, 32, -5), t('props/snowman_a', 17, 101, 27), t('frostflower_a', 4, 60, 12, 78), t('rock_b', 4, 102, 24), t('bush_a', 45, 102, 15), t('iceshard_a', 64, 100, 24, 5), t('frostflower_a', 78, 100, 13), t('snowdrift_a', 90, 101, 8)]
t = nat('stormcoast')
S['stormcoast_top'] = crown(t, 'windpine_a', 'windpine_b', 'windpine_c', (68, 54, 54)) + [t('driftwood_b', 0, 0, 24, 135), t('props/quest/boat_lamp', 46, 36, 24), t('shell_a', 2, 2, 17, 135), t('coral_a', 62, 7, 13, 176), t('coral_a', 7, 58, 13, 94), t('thrift_a', 76, 9, 9, 178), t('thrift_a', 9, 72, 9, 92)]
S['stormcoast_foot'] = [t('seagrass_a', 6, 96, 48, -4), t('coral_a', 22, 98, 74, -2), t('coral_b', 45, 98, 44, 5), t('coral_c', 4, 78, 24, 48), t('coral_a', 5, 60, 16, 76), t('coral_c', 11, 101, 38, -4), t('shell_b', 31, 102, 24), t('barnacle_rock_a', 5, 103, 24), t('coral_b', 65, 100, 24, 5), t('shell_a', 51, 102, 16), t('thrift_a', 79, 100, 17), t('coral_a', 92, 100, 10)]
t = nat('evernight')
S['evernight_top'] = crown(t, 'moonwood_c', 'moonwood_a', 'moonwood_b', (68, 54, 54)) + [t('floating_rock_a', 52, 40, 26), t('shard_c', -4, -4, 48, 135), t('nightrose_a', 1, 1, 24, 135), t('nightrose_a', 48, 8, 14, 172), t('nightrose_a', 8, 50, 14, 98), t('starflower_a', 70, 9, 11, 176), t('starflower_a', 9, 68, 11, 94)]
S['evernight_foot'] = [t('deadtree_b', 9, 97, 80, -4), t('statue_b', 28, 98, 56), t('shard_c', 46, 98, 46, 7), t('shard_a', 4, 78, 24, 46), t('nightrose_a', 5, 60, 13, 76), t('nightrose_b', 15, 101, 40, -5), t('grave_a', 37, 101, 28, 6), t('glowbush_a', 4, 102, 22), t('nightrose_a', 53, 101, 24), t('shard_a', 67, 100, 22, 5), t('starflower_a', 26, 102, 14), t('starflower_a', 79, 100, 14), t('violetgrass_a', 91, 100, 12)]
t = nat('sunblossom'); C = 'land/cloud_isle_a'; D = 'land/cloud_isle_b'
S['world_top'] = [t('land/isle_c', 76, 26, 22), t('land/isle_a', 15, 82, 25), t('land/isle_castle', 34, 46, 62), t(C, 8, 20, 26), t(D, 30, 10, 20), t(D, 10, 48, 18), t(C, 54, 12, 18), t(D, 74, 9, 13), t(C, 8, 68, 13), t(D, 90, 7, 9)]
S['world_foot'] = [t('land/mountain_a', 10, 97, 72), t('land/mountain_c', 42, 98, 46), t('land/zite', 25, 97, 70), t(D, 6, 74, 18), t(C, 6, 92, 30), t(D, 30, 96, 24), t(C, 52, 96, 21), t(D, 70, 96, 15), t(D, 5, 60, 12), t(C, 85, 97, 11)]
t = lambda n, h, v=88, yaw=0, u=50, **k: (n, u, v, h, 0, yaw, k)      # signs: they stand before a round shield
S['town'] = [t('town/millbrook/cottage_a', 56, 80, 28)]
S['city'] = [t('town/aurenhal/crown_hall', 84, 90)]
S['stone'] = [t('props/waystone#core', 76, 86)]
S['camp'] = [t('town/hearthglade/tent_a', 60, 80, 25), t('props/campfire_a', 22, 89, 0, 70)]
S['lair'] = [t('nature/evernight/dragonbone_a', 70, 84)]
for n, *k in (('sunblossom', 'sunflower_a', 84), ('moonwhisper', 'glowcap_a', 72), ('dragonspine', 'crystal_giant_a', 80), ('goldsands', 'palm_a', 88), ('mistveil', 'mushrooms_a', 60), ('frostfang', 'iceshard_d', 78), ('stormcoast', 'coral_b', 54), ('evernight', 'nightrose_b', 80)): S['land_' + n] = [t('nature/%s/%s' % (n, k[0]), k[1])]
S['land_crownlands'] = [t('town/aurenhal/spire', 88, 92)]; S['land_world'] = [t('land/zite', 88, 92)]
CACHE = {}
def load(n):
    if n in CACHE: return CACHE[n]
    g = Glb(os.path.join(M, n.split('#')[0] + '.glb')); G = g.rest()[0]; P, Q, F, K = [], [], [], []; at = 0
    for i, q in enumerate(g.nodes):
        if 'mesh' not in q or '#' in n and q.get('name') != n.split('#')[1]: continue
        for p in g.j['meshes'][q['mesh']]['primitives']:
            A = p['attributes']; v = g.acc(A['POSITION']); v = (np.c_[v, np.ones(len(v))] @ G[i].T)[:, :3]; m = g.acc(A['NORMAL']) @ G[i][:3, :3].T; c = g.acc(A['COLOR_0']); c = c if c.shape[1] > 3 else np.c_[c, np.ones(len(c))]
            f = g.acc(p['indices']).astype(int).reshape(-1, 3) if 'indices' in p else np.arange(len(v)).reshape(-1, 3); P.append(v); Q.append(m); K.append(c); F.append(f + at); at += len(v)
    CACHE[n] = tuple(map(np.concatenate, (P, Q, F, K))); return CACHE[n]
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def mats():
    m = bpy.data.materials.new('paint'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); L = n.links.new; o = n.nodes.new('ShaderNodeOutputMaterial'); v = n.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'
    d = n.nodes.new('ShaderNodeBsdfDiffuse'); e = n.nodes.new('ShaderNodeEmission'); x = n.nodes.new('ShaderNodeAddShader'); k = n.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = -1.25; k.inputs[2].default_value = 1.25
    L(v.outputs['Color'], d.inputs['Color']); L(v.outputs['Color'], e.inputs['Color']); L(v.outputs['Alpha'], k.inputs[0]); L(k.outputs[0], e.inputs['Strength']); L(d.outputs[0], x.inputs[0]); L(e.outputs[0], x.inputs[1]); L(x.outputs[0], o.inputs[0])
    q = bpy.data.materials.new('near'); q.use_nodes = True; n = q.node_tree; n.nodes.clear(); L = n.links.new; o = n.nodes.new('ShaderNodeOutputMaterial'); e = n.nodes.new('ShaderNodeEmission'); g = n.nodes.new('ShaderNodeNewGeometry'); s = n.nodes.new('ShaderNodeSeparateXYZ'); a = n.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = -.001
    L(g.outputs['Position'], s.inputs[0]); L(s.outputs['Y'], a.inputs[0]); L(a.outputs[0], e.inputs['Strength']); L(e.outputs[0], o.inputs[0]); return m, q
def setup():
    sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; ok = 0
    for k in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = k; pr.get_devices(); ok = 0
            for d in pr.devices: d.use = d.type == k; ok += d.use
            if ok: break
        except Exception as e: print('no', k, e)
    sc.cycles.device = 'GPU' if ok else 'CPU'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = N; sc.view_settings.view_transform = 'Raw'
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '32'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.60, .58, 1.0, 1); b.inputs[1].default_value = .62
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.1; l.angle = .25; l.color = (1, .90, .70); o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o)
    from mathutils import Vector
    o.rotation_euler = Vector((.62, .75, -.72)).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.ortho_scale = 100; c.clip_end = 5000; o = bpy.data.objects.new('cam', c); sc.collection.objects.link(o); o.location = (50, -1500, -50); o.rotation_euler = (math.pi / 2, 0, 0); sc.camera = o; return sc
def take(sc, path, spp, mat=None):
    sc.cycles.samples = spp; sc.view_layers[0].material_override = mat; sc.cycles.use_denoising = mat is None; sc.render.filepath = path; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(path, check_existing=False); im.colorspace_settings.name = 'Non-Color'
    a = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(path); return a.reshape(N, N, 4)[::-1]
def shoot(name, sc, m, near):
    t0 = time.time(); os_ = []; tri = 0
    for i, (n, u, v, h, turn, yaw, k) in enumerate(S[name]):
        P, Q, F, K = load(n); P = P - np.array([P[:, 0].mean(), P[:, 1].min(), P[:, 2].mean()]) if '#' in n else P; top = P[:, 1].max(); low = P[:, 1].min(); H = top - (low if n.startswith('land/') or top < -.4 * low or '#' in n else 0); wide = max(np.ptp(P[:, 0]), np.ptp(P[:, 2]), 1e-6); s = h / max(H, wide * .62)
        if k.get('crown'): c = P[F].mean(1); F = F[~((c[:, 1] < .50 * top) & (np.hypot(c[:, 0], c[:, 2]) < .17 * top) | (c[:, 1] < k.get('bare', .10) * top))]
        A = rz(math.radians(-turn)) @ rx(math.radians(k.get('pitch', 14))) @ ry(math.radians(yaw)); q = P @ A.T * s; w = Q @ A.T; z = 22 * i
        p = np.stack([q[:, 0] + u, -(q[:, 2] * .55 + z), q[:, 1] - v], 1); w = np.stack([w[:, 0], -w[:, 2], w[:, 1]], 1)
        me = bpy.data.meshes.new('m'); me.from_pydata(p.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', K.ravel()); me.normals_split_custom_set_from_vertices((w / np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)).tolist()); me.materials.append(m); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); os_.append(o); tri += len(F)
    f = os.path.join(OUT, '_%d.exr' % os.getpid()); a = take(sc, f, 64); d = take(sc, f, 8, near); np.savez_compressed(os.path.join(OUT, name + '.npz'), rgb=a[..., :3].astype(np.float16), a=a[..., 3].astype(np.float16), d=(d[..., 0] / np.maximum(d[..., 3], 1e-4)).astype(np.float32))
    for o in os_: me = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)
    print('%s: %d things, %d triangles, %.1f s' % (name, len(S[name]), tri, time.time() - t0))
def main(a):
    sc = setup(); m, near = mats(); names = [n for n in (S if a[:1] == ['all'] else a) if S.get(n)]
    for n in names:
        try: shoot(n, sc, m, near)
        except Exception as e: print('FAULT', n, type(e).__name__, e)
main(args())
