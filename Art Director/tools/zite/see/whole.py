"""python tools/zite/see/whole.py file.glb ...     the same cure as rig.py's `whole`, for files that are made already: a bone that moves in one movement gets a track in every one, a hair off its rest, so that Godot's import does not throw it away and leave the bone where the movement before had it. Says how many tracks it mended; doing it twice does no harm"""
import json, math, os, struct, sys
import numpy as np
def mend(f):
    b = open(f, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; g = json.loads(b[20:20 + n]); B = bytearray(b[20 + n + 8:]); N = g['nodes']; seen = 0
    def at(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; return v.get('byteOffset', 0) + a.get('byteOffset', 0), a['count'], {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
    def get(i): o, c, k = at(i); return np.frombuffer(bytes(B[o:o + c * k * 4]), '<f4').reshape(c, k)
    def put(v, kind):
        while len(B) % 4: B.append(0)
        g['bufferViews'].append({'buffer': 0, 'byteOffset': len(B), 'byteLength': v.nbytes}); B.extend(v.tobytes()); g['accessors'].append({'bufferView': len(g['bufferViews']) - 1, 'componentType': 5126, 'count': len(v), 'type': kind, **({'min': [float(v.min())], 'max': [float(v.max())]} if kind == 'SCALAR' else {})}); return len(g['accessors']) - 1
    rest = lambda i, w: np.array(N[i].get(w, [0, 0, 0, 1] if w == 'rotation' else [0, 0, 0]), float); a = math.radians(.06) / 2; h = np.array([0, math.sin(a), 0, math.cos(a)])
    def off(q, w): 
        if w == 'translation': return q + np.array([0, 2e-4, 0])
        x, y, z, s = q; X, Y, Z, S = h; return np.array([s * X + x * S + y * Z - z * Y, s * Y - x * Z + y * S + z * X, s * Z + x * Y - y * X + z * S, s * S - x * X - y * Y - z * Z])
    def far(v, r, w): return max(np.abs(v - r).max(1).max(), 0) if w == 'translation' else min(np.abs(v - r).max(), np.abs(v + r).max())
    A = [{(c['target'].get('node'), c['target']['path']): (c, a) for c in a['channels']} for a in g.get('animations', [])]; keys = {k for q in A for k in q if k[1] in ('rotation', 'translation')}; t0 = None
    for k in keys:
        r = rest(*k); d = [far(get(a['samplers'][c['sampler']]['output']), r, k[1]) if k in q else 0.0 for q in A for c, a in [q.get(k, (None, None))]]
        if max(d) < 2e-5: continue
        for q, a, far_ in zip(A, g['animations'], d):
            if far_ > (1.5e-4 if k[1] == 'translation' else 4e-4): continue
            seen += 1; v = off(r, k[1]).astype('<f4').reshape(1, -1)
            if t0 is None: t0 = put(np.zeros((1, 1), '<f4'), 'SCALAR')
            s = {'input': t0, 'output': put(v, 'VEC4' if k[1] == 'rotation' else 'VEC3'), 'interpolation': 'LINEAR'}; a['samplers'].append(s)
            if k in q: q[k][0]['sampler'] = len(a['samplers']) - 1
            else: a['channels'].append({'sampler': len(a['samplers']) - 1, 'target': {'node': k[0], 'path': k[1]}})
    if seen:
        while len(B) % 4: B.append(0)
        g['buffers'][0]['byteLength'] = len(B); j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); t = f + '.part'
        open(t, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); os.replace(t, f)
    return seen
if __name__ == '__main__':
    for f in sys.argv[1:]: print('%5d tracks mended  %s' % (mend(f), os.path.basename(f)))
