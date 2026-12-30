"""python tools/zite/see/drift.py file.glb [least=.25]   how far the hips end from where they began in each movement (metres in the file: x to its left, z forward), and the farthest they stray; the game moves the figure itself, so a movement should end where it began"""
import json, struct, sys
import numpy as np
f = sys.argv[1]; least = float(([a[6:] for a in sys.argv if a.startswith('least=')] or [.25])[0])
b = open(f, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; g = json.loads(b[20:20 + n]); B = b[20 + n + 8:]
def acc(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
    return np.frombuffer(B, '<f4', a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
hips = next(i for i, d in enumerate(g['nodes']) if 'hips' in d.get('name', '').lower()); bad = 0
for a in g['animations']:
    for c in a['channels']:
        if c['target'].get('node') == hips and c['target']['path'] == 'translation':
            p = acc(a['samplers'][c['sampler']]['output']); t = acc(a['samplers'][c['sampler']]['input']); d = p - p[0]; far = np.hypot(d[:, 0], d[:, 2]).max()
            if np.hypot(d[-1, 0], d[-1, 2]) > least or far > least * 2: bad += 1; print('%-14s %.2f s  ends x %+.2f z %+.2f  strays %.2f  height %.2f..%.2f' % (a['name'], t[-1, 0], d[-1, 0], d[-1, 2], far, p[:, 1].min(), p[:, 1].max()))
print(bad, 'of', len(g['animations']), 'movements move from their place')
