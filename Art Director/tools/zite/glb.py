"""Reads and writes .glb with numpy alone (no Blender, no engine). Inside: y up, faces +z, his left +x, metres, colours linear in COLOR_0.
    still(path, name, [near, far, farthest])     a thing that stands: meshes `<name>.0`, `.1`, `.2`; COLOR_0's alpha is how much the wind takes a corner (Skin.w). Cards with uv (parts.py: sprigs) get their needles from a small picture, cut out by alpha: needles(); their own alpha is then 1, and the wind may take them by how far out on the card a point lies (uv.x)
    figure(path, [(mesh name, skin, weights)], bones)     a figure to be moved: moves.py writes its movements into the same file afterwards
    MAN                                          the 22 bones of a man of 1.8 m, arms straight out, the names every one of our figures has (`mixamorig:` is only a name); man(...) for other lengths
    weigh(points, bones, radii)                  each corner to the bones it lies nearest, a leg only with its own side
    Glb(path)                                    a file read: names, joints, clips as matrices, the skin bent into a pose
Skins come from kit.py and parts.py with z up and the front toward -y; both writers turn them."""
import json, os, struct
import numpy as np
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
class Glb:
    def __init__(s, path):
        b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.bin = b[28 + n:]; s.nodes = s.j['nodes']; s.par = [-1] * len(s.nodes)
        for i, q in enumerate(s.nodes):
            for c in q.get('children', []): s.par[c] = i
        s.order = []; seen = set()
        def go(i):
            if i in seen: return
            if s.par[i] >= 0: go(s.par[i])
            seen.add(i); s.order.append(i)
        for i in range(len(s.nodes)): go(i)
        s.names = [q.get('name', str(i)).replace('mixamorig:', '') for i, q in enumerate(s.nodes)]
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = NC[a['type']]; at = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0)
        if st and st != t.itemsize * k: raw = np.frombuffer(s.bin, 'u1', st * a['count'], at).reshape(-1, st)[:, :t.itemsize * k]; o = np.frombuffer(raw.tobytes(), t).reshape(-1, k)
        else: o = np.frombuffer(s.bin, t, a['count'] * k, at).reshape(-1, k)
        if a.get('normalized'): o = np.maximum(o / np.iinfo(t).max, -1)
        return o.astype(float)
    def clip(s, name, fps=30):
        """the global matrices of every node at each frame: [frames, nodes, 4, 4]"""
        a = next(q for q in s.j['animations'] if q['name'] == name); T = max(s.j['accessors'][q['input']]['max'][0] for q in a['samplers']); T0 = min(s.j['accessors'][q['input']]['min'][0] for q in a['samplers']); n = int(round((T - T0) * fps)) + 1; ts = T0 + np.arange(n) / fps
        tr = np.array([q.get('translation', [0, 0, 0]) for q in s.nodes], float)[None].repeat(n, 0); ro = np.array([q.get('rotation', [0, 0, 0, 1]) for q in s.nodes], float)[None].repeat(n, 0); sc = np.array([q.get('scale', [1, 1, 1]) for q in s.nodes], float)[None].repeat(n, 0)
        for c in a['channels']:
            q = a['samplers'][c['sampler']]; x, y = s.acc(q['input'])[:, 0], s.acc(q['output']); i = c['target']['node']; p = c['target']['path']
            if p == 'rotation':
                y = y.copy()
                for k in range(1, len(y)):
                    if y[k] @ y[k - 1] < 0: y[k] = -y[k]
            o = np.stack([np.interp(ts, x, y[:, k]) for k in range(y.shape[1])], 1)
            if p == 'rotation': ro[:, i] = o / np.linalg.norm(o, axis=1, keepdims=True)
            elif p == 'translation': tr[:, i] = o
            else: sc[:, i] = o
        return s.world(tr, ro, sc)
    def world(s, tr, ro, sc):
        n = len(tr); x, y, z, w = (ro[..., k] for k in range(4)); M = np.zeros((n, len(s.nodes), 4, 4)); M[..., 3, 3] = 1
        M[..., 0, 0], M[..., 0, 1], M[..., 0, 2] = 1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w); M[..., 1, 0], M[..., 1, 1], M[..., 1, 2] = 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w); M[..., 2, 0], M[..., 2, 1], M[..., 2, 2] = 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)
        M[..., :3, :3] *= sc[..., None, :]; M[..., :3, 3] = tr; G = M.copy()
        for i in s.order:
            if s.par[i] >= 0: G[:, i] = G[:, s.par[i]] @ M[:, i]
        return G
    def rest(s): return s.world(np.array([q.get('translation', [0, 0, 0]) for q in s.nodes], float)[None], np.array([q.get('rotation', [0, 0, 0, 1]) for q in s.nodes], float)[None], np.array([q.get('scale', [1, 1, 1]) for q in s.nodes], float)[None])
    def skins(s, only=None, step=1):
        o = []
        for i, q in enumerate(s.nodes):
            if 'mesh' not in q or 'skin' not in q or only and q['name'] not in only: continue
            for p in s.j['meshes'][q['mesh']]['primitives']:
                A = p['attributes']; sk = s.j['skins'][q['skin']]; o.append((q['name'], s.acc(A['POSITION'])[::step], np.array(sk['joints'])[s.acc(A['JOINTS_0'])[::step].astype(int)], s.acc(A['WEIGHTS_0'])[::step], s.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1), np.array(sk['joints'])))
        return o
    def skinned(s, G, sk):
        """the corners of a skin in one frame's pose"""
        n, P, J, W, IB, JN = sk; inv = np.zeros((len(s.nodes), 4, 4)); inv[JN] = IB; M = np.einsum('nij,njk->nik', G, inv); Ph = np.c_[P, np.ones(len(P))]; return np.einsum('vk,vkij,vj->vi', W, M[J], Ph)[:, :3]
def lin(c): c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def up(q): q = np.asarray(q, float); return np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1)
class _Bin:
    """the bytes of a file and what is said about them"""
    def __init__(s): s.b = bytearray(); s.views, s.accs = [], []; s.small = False
    def put(s, x, kind, ct, norm=False, box=False, target=None):
        s.b.extend(b'\0' * (-len(s.b) % 4)); v = {'buffer': 0, 'byteOffset': len(s.b), 'byteLength': x.nbytes}
        if target: v['target'] = target
        s.views.append(v); s.b.extend(x.tobytes()); a = {'bufferView': len(s.views) - 1, 'componentType': ct, 'count': len(x), 'type': kind}
        if norm: a['normalized'] = True
        if box: a['min'], a['max'] = x.min(0).tolist(), x.max(0).tolist()
        s.accs.append(a); return len(s.accs) - 1
    def normal(s, n):
        """a way in four bytes and not twelve (KHR_mesh_quantization). Godot 4.8, Blender 5.2 and Three.js read it; said under extensionsUsed alone, for Godot refuses a file that *requires* it"""
        q = np.zeros((len(n), 4), 'i1'); q[:, :3] = np.round(np.clip(n, -1, 1) * 127); i = s.put(q, 'VEC3', 5120, True, target=34962); s.views[-1]['byteStride'] = 4; s.small = True; return i
    def skin(s, k, sway=True):
        n = k.n if k.n is not None else k.normals(); n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9); w = np.clip(k.w, 0, 1) if sway else np.ones(len(k.p))
        at = {'POSITION': s.put(up(k.p).astype('<f4'), 'VEC3', 5126, box=True, target=34962), 'NORMAL': s.normal(up(n)), 'COLOR_0': s.put(np.round(np.concatenate([lin(k.c), w[:, None]], 1) * 65535).astype('<u2'), 'VEC4', 5123, True, target=34962)}
        if getattr(k, 'uv', None) is not None: at['TEXCOORD_0'] = s.put(np.asarray(k.uv).astype('<f4'), 'VEC2', 5126, target=34962)
        return at, s.put(np.asarray(k.f).astype('<u2' if len(k.p) < 65535 else '<u4').reshape(-1, 1), 'SCALAR', 5123 if len(k.p) < 65535 else 5125, target=34963)
    def save(s, path, j):
        s.b.extend(b'\0' * (-len(s.b) % 4)); j = {'asset': {'version': '2.0', 'generator': 'Baldr, library/tools/sculpt'}, 'scene': 0, **j, **({'extensionsUsed': sorted({*j.get('extensionsUsed', []), 'KHR_mesh_quantization'})} if s.small else {}), 'accessors': s.accs, 'bufferViews': s.views, 'buffers': [{'byteLength': len(s.b)}]}; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(s.b)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(s.b), b'BIN\0') + bytes(s.b)); from normals import mend; mend(path); print('WROTE', path, os.path.getsize(path) // 1024, 'KB')
def png(a):
    """a picture [h, w, 4] of bytes as a .png's bytes, without any other program (Blender's python has no PIL)"""
    import zlib
    c = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d)); h, w = a.shape[:2]; return b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + c(b'IDAT', zlib.compress(np.concatenate([np.zeros((h, 1), 'u1'), a.reshape(h, -1)], 1).tobytes(), 9)) + c(b'IEND', b'')
def needles(rows=4, w=256, h=96, seed=3):
    """the picture a spruce twig's card is cut with: thirteen needles a side, slanting forward, no two as long, in tufts. `rows` twigs below each other; .png bytes"""
    R = np.random.RandomState(seed); k = 4; x = (np.arange(w * k) + .5) / (w * k); y = (np.arange(h * k) + .5) / (h * k); X, Y = np.meshgrid(x, y); o = []
    for r in range(rows):
        nx = np.abs(Y * 2 - 1); sd = (Y > .5).astype(int); ns = X * 13 - nx * 2.6; L = R.rand(2, 24)[sd, (np.floor(ns).astype(int) + 4) % 24]; tu = np.abs((X * 3.6 - nx * 1.3 + sd * .45 + r * .23) % 1 - .5) * 2; e = np.maximum((1 - .6 * tu * tu) * (.72 + .28 * L) * np.minimum(1, (1.05 - X) * 2.1), .05)
        on = ((nx < e) & (np.abs(ns % 1 - .5) * 2 < np.maximum(.74 * (1 - .72 * nx / e), 0))) | (nx < .07 * np.minimum(1, (1.02 - X) * 4)); o.append(on.reshape(h, k, w, k).mean((1, 3)))
    a = np.concatenate(o); im = np.full((*a.shape, 4), 255, 'u1'); im[..., 3] = np.round(a * 255); return png(im)
PAINTED = [{'name': 'painted', 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 1}}]
def cutting(b, png, cutoff=.4):
    """what a file needs beside the painted stuff so that some of its surfaces are cut out by a picture's alpha; its material is number 1"""
    b.b.extend(b'\0' * (-len(b.b) % 4)); b.views.append({'buffer': 0, 'byteOffset': len(b.b), 'byteLength': len(png)}); b.b.extend(png)
    return {'materials': PAINTED + [{'name': 'cut', 'doubleSided': True, 'alphaMode': 'MASK', 'alphaCutoff': cutoff, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': 1}}], 'images': [{'bufferView': len(b.views) - 1, 'mimeType': 'image/png'}], 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}], 'textures': [{'source': 0, 'sampler': 0}]}
def still(path, name, lods, tags=('0', '1', '2'), rows=4):
    b = _Bin(); N, M, cut = [], [], False
    for i, k in enumerate(lods):
        P = []; uv = getattr(k, 'uv', None); on = uv is not None and (uv[k.f] > .004).any(1).any(1); which = [np.zeros(len(k.f), bool)] if uv is None else [on]
        for m, take in ((0, ~which[0]), (1, which[0])):
            if not take.any(): continue
            f = np.asarray(k.f)[take]; u, ix = np.unique(f, return_inverse=True); q = type('Part', (), {})(); q.p, q.c, q.w = k.p[u], k.c[u], k.w[u]; q.n = (k.n if k.n is not None else k.normals())[u]; q.f = ix.reshape(-1, 3)
            if m: q.w = np.ones(len(u)); card = np.arange(len(u)) // 6; q.uv = np.stack([uv[u, 0], (uv[u, 1] * .96 + .02 + card % rows) / rows], 1); cut = True
            at, x = b.skin(q); P.append({'attributes': at, 'indices': x, 'material': m})
        M.append({'name': '%s.%s' % (name, tags[i]), 'primitives': P}); N.append({'name': '%s.%s' % (name, tags[i]), 'mesh': i})
    b.save(path, {'scenes': [{'nodes': list(range(len(N)))}], 'nodes': N, 'meshes': M, 'materials': PAINTED, **(cutting(b, needles(rows)) if cut else {})}); print('  triangles', [len(k.f) for k in lods])
def figure(path, parts, bones):
    """parts: [(mesh name, Skin, weights {bone: one number a corner})]; bones: {name: (parent or None, (x, y, z) of its joint, z up)}, a parent before its children. Every bone's own axes are the world's at rest"""
    b = _Bin(); names = list(bones); ix = {n: i for i, n in enumerate(names)}; P = {n: up(np.array(bones[n][1], float)) for n in names}; nodes = []
    for n in names: p = bones[n][0]; nodes.append({'name': n, 'translation': (P[n] - (P[p] if p else 0)).tolist()})
    for n in names:
        if bones[n][0]: nodes[ix[bones[n][0]]].setdefault('children', []).append(ix[n])
    inv = np.tile(np.eye(4), (len(names), 1, 1)); inv[:, 3, :3] = -np.array([P[n] for n in names]); ib = b.put(inv.astype('<f4').reshape(-1, 16), 'MAT4', 5126); M, tops = [], [ix[n] for n in names if not bones[n][0]]
    for name, k, W in parts:
        A = np.zeros((len(k.p), len(names)))
        for n, w in W.items(): A[:, ix[n]] = w
        o = np.argsort(-A, 1)[:, :4]; w = np.take_along_axis(A, o, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); at, i = b.skin(k, sway=False); at['JOINTS_0'] = b.put(np.where(w > 0, o, 0).astype('u1'), 'VEC4', 5121, target=34962); at['WEIGHTS_0'] = b.put(w.astype('<f4'), 'VEC4', 5126, target=34962)
        nodes.append({'name': name, 'mesh': len(M), 'skin': 0}); tops.append(len(nodes) - 1); M.append({'name': name, 'primitives': [{'attributes': at, 'indices': i, 'material': 0}]}); print('  %-10s %6d triangles' % (name, len(k.f)))
    b.save(path, {'scenes': [{'nodes': tops}], 'nodes': nodes, 'meshes': M, 'skins': [{'joints': list(range(len(names))), 'inverseBindMatrices': ib, 'skeleton': ix[names[0]]}], 'materials': PAINTED})
# ---------------------------------------------------------------- a man's bones
JOINT = {'Hips': (0, .012, .955), 'Spine': (0, .012, 1.045), 'Spine1': (0, .015, 1.165), 'Spine2': (0, .018, 1.30), 'Neck': (0, .022, 1.50), 'Head': (0, .012, 1.575), 'Shoulder': (.035, .012, 1.47), 'Arm': (.192, .018, 1.452), 'ForeArm': (.474, .02, 1.420), 'Hand': (.728, .02, 1.417), 'UpLeg': (.098, .012, .918), 'Leg': (.098, .012, .495), 'Foot': (.088, .006, .083), 'ToeBase': (.118, -.115, .016)}
UP = {'Hips': None, 'Spine': 'Hips', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck', 'Shoulder': 'Spine2', 'Arm': 'Shoulder', 'ForeArm': 'Arm', 'Hand': 'ForeArm', 'UpLeg': 'Hips', 'Leg': 'UpLeg', 'Foot': 'Leg', 'ToeBase': 'Foot'}
TIP = {'Hips': 'Spine', 'Spine': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Neck', 'Neck': 'Head', 'Head': (0, .012, 1.86), 'Shoulder': 'Arm', 'Arm': 'ForeArm', 'ForeArm': 'Hand', 'Hand': (.83, .02, 1.416), 'UpLeg': 'Leg', 'Leg': 'Foot', 'Foot': 'ToeBase', 'ToeBase': (.140, -.185, .012)}      # where each bone ends
WIDE = {'Hips': .125, 'Spine': .125, 'Spine1': .125, 'Spine2': .125, 'Neck': .055, 'Head': .085, 'Shoulder': .062, 'Arm': .048, 'ForeArm': .038, 'Hand': .032, 'UpLeg': .078, 'Leg': .046, 'Foot': .034, 'ToeBase': .024}      # about how thick he is round it
def man(joint=None):
    """the bones of a man; joint: what is to lie elsewhere, {'Arm': (x, y, z)}, given for the left side"""
    J = {**JOINT, **(joint or {})}; o = {}; f = lambda s, n: 'mixamorig:' + (s if n in SIDED else '') + n
    for n, p in UP.items():
        for s in (('Left', 'Right') if n in SIDED else ('',)): x, y, z = J[n]; o[f(s, n)] = (f(s, p) if p else None, (-x if s == 'Right' else x, y, z))
    return o
SIDED = ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase'); MAN = man()
def weigh(p, bones=None, wide=None, tau=.017, only=None):
    """{bone: weight of every point}. Nearest wins, softly over about `tau` metres. only: ['Head', 'Neck'], these bones and no others (a head never takes a shoulder)"""
    bones = bones or MAN; wide = {**WIDE, **(wide or {})}; p = np.asarray(p, float); N, D = [], []
    for n, (_, a) in bones.items():
        s = -1 if 'Right' in n else 1; q = n.split(':')[-1].replace('Left', '').replace('Right', ''); two = 'Left' in n or 'Right' in n
        if only and q not in only: continue
        t = TIP[q]; b = np.array([t[0] * s, t[1], t[2]] if isinstance(t, tuple) else bones[n[:n.index(':') + 1] + (('Left' if s > 0 else 'Right') if t in SIDED else '') + t][1], float); a = np.array(a, float); d = b - a; u = np.clip(((p - a) @ d) / (d @ d), 0, 1); r = p - a - u[:, None] * d; k = np.sqrt((r ** 2 * ((1, 1, 1) if two else (.55, 1, 1))).sum(1)) - wide[q]
        if q in ('UpLeg', 'Leg', 'Foot', 'ToeBase'): k = k + np.maximum(0, -s * p[:, 0] + .004) * 3.5
        N.append(n); D.append(np.maximum(k, -.02))
    D = np.array(D); W = np.exp(-(D - D.min(0)) / tau); W[W < .02] = 0; W /= W.sum(0); return dict(zip(N, W))
