"""A street of Aurenhal with the plaza and the Zite over it, one .glb put together from finished ones. Needs no Blender:
    python scene.py <folder with town/aurenhal and land, more folders to look in ..> out.glb"""
import json, math, os, struct, sys
import numpy as np
roots, out = sys.argv[1:-1], sys.argv[-1]
J = dict(asset={'version': '2.0'}, scene=0, scenes=[{'nodes': []}], nodes=[], meshes=[], materials=[{'name': 'painted', 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 1}}], accessors=[], bufferViews=[], buffers=[{'byteLength': 0}], extensionsUsed=['KHR_mesh_quantization']); B = bytearray(); KEEP = {}
def load(name):
    if name in KEEP: return KEEP[name]
    f = next((q for q in (os.path.join(r, name + '.glb') for r in roots) if os.path.exists(q)), None)
    if not f: print('missing', name); KEEP[name] = []; return []
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]; v0, a0, m0 = len(J['bufferViews']), len(J['accessors']), len(J['meshes'])
    while len(B) % 4: B.append(0)
    o = len(B); B.extend(d)
    for v in j['bufferViews']: J['bufferViews'].append({**v, 'byteOffset': v.get('byteOffset', 0) + o})
    for a in j['accessors']: J['accessors'].append({**a, 'bufferView': a['bufferView'] + v0})
    for m in j['meshes']: J['meshes'].append({'name': name.split('/')[-1], 'primitives': [{'attributes': {k: q + a0 for k, q in p['attributes'].items()}, 'indices': p['indices'] + a0, 'material': 0} for p in m['primitives']]})
    KEEP[name] = [(q['mesh'] + m0, q.get('translation', [0, 0, 0])) for q in j['nodes'] if 'mesh' in q]; return KEEP[name]
def put(name, x, y, turn=0, z=0, k=1, lift=.3):
    """x, y as one models (front to -y), turned about the upright"""
    a = math.radians(turn)
    for m, t in load(name if '/' in name else 'town/aurenhal/' + name): tx, tz = t[0] * math.cos(a) + t[2] * math.sin(a), -t[0] * math.sin(a) + t[2] * math.cos(a); J['scenes'][0]['nodes'].append(len(J['nodes'])); J['nodes'].append({'mesh': m, 'name': 'n%d %s' % (len(J['nodes']), name.split('/')[-1]), 'translation': [x + tx * k, lift + z + t[1] * k, -y + tz * k], 'rotation': [0, math.sin(a / 2), 0, math.cos(a / 2)], 'scale': [k] * 3})
def ground(x0, x1, y0, y1, z, c):
    """a paved field"""
    P, C, I = [], [], []; g = np.random.RandomState(3); c = np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2; X, Y = np.arange(x0, x1, 1.6), np.arange(y0, y1, 1.1)
    for i, y in enumerate(Y):
        for x in X + (i % 2) * .8: k = len(P); P += [(x + .03, z, -y - .03), (x + 1.57, z, -y - .03), (x + 1.57, z, -y - 1.07), (x + .03, z, -y - 1.07)]; I += [k, k + 1, k + 2, k, k + 2, k + 3]; q = c * g.uniform(.86, 1.08); C += [[*q, 1]] * 4
    P, C, I = np.array(P, '<f4'), (np.clip(np.array(C), 0, 1) * 65535).astype('<u2'), np.array(I, '<u4'); N = np.tile(np.array([0, 1, 0], '<f4'), (len(P), 1)); v = len(J['bufferViews']); a = len(J['accessors'])
    for d, ct, t, n in ((P, 5126, 'VEC3', 0), (N, 5126, 'VEC3', 0), (C, 5123, 'VEC4', 1), (I, 5125, 'SCALAR', 0)):
        while len(B) % 4: B.append(0)
        J['bufferViews'].append({'buffer': 0, 'byteOffset': len(B), 'byteLength': d.nbytes}); B.extend(d.tobytes()); J['accessors'].append({'bufferView': len(J['bufferViews']) - 1, 'componentType': ct, 'count': len(d), 'type': t, **({'normalized': True} if n else {}), **({'min': P.min(0).tolist(), 'max': P.max(0).tolist()} if ct == 5126 and d is P else {})})
    J['meshes'].append({'name': 'paving', 'primitives': [{'attributes': {'POSITION': a, 'NORMAL': a + 1, 'COLOR_0': a + 2}, 'indices': a + 3, 'material': 0}]}); J['scenes'][0]['nodes'].append(len(J['nodes'])); J['nodes'].append({'mesh': len(J['meshes']) - 1, 'name': 'paving'})
if __name__ == '__main__':
    ground(-8, 8, -98, -20, .28, '#e8d8dc'); ground(-52, 52, -30, 62, .24, '#d9cbe6'); put('plaza', 0, 0); put('zite_anchor', 0, 0, 0, .04); put('land/zite', 0, 0, 0, 17)
    put('crown_hall', 0, 46); put('temple', -39, 14, 68); put('mages_tower', 40, 24, -60); put('warriors_hall', -34, 42, 40); put('bell_tower', 25, 41, -20); put('spire', 20, 62); put('spire', -20, 62); put('spire', 48, 46, 30); put('market_hall', 38, -10, -90)
    L = [('house_a', -34, 90), ('house_c', -47.5, 90), ('house_b', -61, 90), ('house_narrow', -71, 90), ('house_e', -81, 90)]; R = [('house_d', -34, -90), ('inn', -48.5, -90), ('house_f', -62, -90), ('house_narrow', -71.5, -90), ('house_a', -81, -90)]
    for s, q in ((-1, L), (1, R)):
        for n, y, t in q: put(n, s * 13.2, y, t)
    put('smithy', -36, -16, 80); put('house_c', -29, -28, 40); put('house_b', 29, -29, -40)
    put('gate', 0, -99, 180)
    for i in range(1, 5): put('wall', -3 - i * 12, -99); put('wall', 3 + i * 12, -99)
    for x in (-57, 57): put('wall_tower', x, -99)
    for y in (-30, -44, -58, -72, -86): put('lamp', -6.6, y, 90); put('lamp', 6.6, y, 90)
    for a in range(0, 360, 45): b = math.radians(a + 22.5); put('flower_urn' if a % 90 else 'banner', math.cos(b) * 23.5, math.sin(b) * 23.5, a + 112.5)
    put('fountain', 0, -37, 0, 0, .8); put('stall_a', -20, -20, 48); put('stall_b', -24.5, -14, 62); put('stall_c', 20, -20, -48); put('statue_a', -9, 27, 0); put('statue_b', 9, 27, 0); put('bench', -7.2, -51, 90); put('bench', 7.2, -65, -90); put('sign_b', 7, -52, 180); put('sign_a', -26, -22, 0)
    for x, y in ((-15.5, -8), (15.5, -8)): put('orrery' if x < 0 else 'book_ring', x, y, 0, 3.2)
    B_ = bytes(B) + b'\0' * (-len(B) % 4); J['buffers'][0]['byteLength'] = len(B_); t = json.dumps(J, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(B_)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(B_), 0x004E4942) + B_); print('WROTE', out, len(J['nodes']), 'things,', sum(J['accessors'][J['meshes'][q['mesh']]['primitives'][0]['indices']]['count'] // 3 for q in J['nodes']), 'triangles')
