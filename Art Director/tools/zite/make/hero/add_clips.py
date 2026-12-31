"""New movements into the hero files that are there, and nothing else touched (hero_f has been bent by figure.py and is never made anew for a movement's sake):
    python tools/zite/bl.py tools/zite/make/hero/export.py clips=a,b to=work/hero/two ; python tools/zite/make/hero/add_clips.py work/hero/two [names..]
Takes the clips by the bones' names from <folder>/hero_m.glb and hero_f.glb; a clip of the same name is replaced where it stands. Then it reads the file back: the old clips and every mesh must be as they were."""
import sys, os, json, struct, hashlib; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..')); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
import numpy as np
SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; MANY = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def read(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 20 + n; m = struct.unpack('<I', b[o:o + 4])[0]; return j, b[o + 8:o + 8 + m]
def raw(j, b, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = SIZE[a['componentType']] * MANY[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or w
    return b[o:o + w * a['count']] if st == w else b''.join(b[o + k * st:o + k * st + w] for k in range(a['count']))
def prints(j, b):
    """a fingerprint of every clip and every mesh, by what they hold and not by where it lies"""
    h = lambda *x: hashlib.md5(b'|'.join(x)).hexdigest(); nm = [q.get('name', '') for q in j['nodes']]; o = {}
    for a in j['animations']: o['clip ' + a['name']] = h(*[('%s %s %s' % (nm[c['target']['node']], c['target']['path'], a['samplers'][c['sampler']].get('interpolation', ''))).encode() + raw(j, b, a['samplers'][c['sampler']]['input']) + raw(j, b, a['samplers'][c['sampler']]['output']) for c in a['channels']])
    for m in j['meshes']: o['mesh ' + m.get('name', '')] = h(*[raw(j, b, i) for p in m['primitives'] for i in [*p['attributes'].values(), p['indices']]])
    for i, s in enumerate(j['skins']): o['skin %d' % i] = h(raw(j, b, s['inverseBindMatrices']), str(s['joints']).encode())
    o['nodes'] = h(json.dumps(j['nodes'], sort_keys=True).encode()); return o
def add(path, src, only):
    j, b = read(path); J, B = read(src); was = prints(j, b); b = bytearray(b); at = {q.get('name'): i for i, q in enumerate(j['nodes'])}; got = []
    def take(i):
        a = {k: v for k, v in J['accessors'][i].items() if k != 'byteOffset'}; d = raw(J, B, i); b.extend(b'\0' * (-len(b) % 4)); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(b), 'byteLength': len(d)}); b.extend(d); a['bufferView'] = len(j['bufferViews']) - 1; j['accessors'].append(a); return len(j['accessors']) - 1
    for a in J['animations']:
        if only and a['name'] not in only: continue
        if any(q['name'] == a['name'] for q in j['animations']): sys.exit('%s has %s already: put the file back as it was first (git checkout), or old data stays in it' % (path, a['name']))
        seen = {}; new = {'name': a['name'], 'channels': [], 'samplers': []}
        for s in a['samplers']: new['samplers'].append({**s, **{k: seen[s[k]] if s[k] in seen else seen.setdefault(s[k], take(s[k])) for k in ('input', 'output')}})
        for c in a['channels']: new['channels'].append({**c, 'target': {**c['target'], 'node': at[J['nodes'][c['target']['node']]['name']]}})
        j['animations'].append(new); got.append(a['name'])
    b.extend(b'\0' * (-len(b) % 4)); j['buffers'][0]['byteLength'] = len(b); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(b)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(b), b'BIN\0') + bytes(b))
    now = prints(*read(path)); bad = [k for k in was if now.get(k) != was[k]]; print('%s: %d clips (%d new), %d old clips and meshes as they were, changed: %s, %d KB' % (os.path.basename(path), len(j['animations']), len(got), len(was) - len(bad), bad or 'none', os.path.getsize(path) // 1024))
if __name__ == '__main__':
    for s in 'mf': add(os.path.join(ROOT, 'out', 'game', 'models', 'hero', 'hero_%s.glb' % s), os.path.join(sys.argv[1], 'hero_%s.glb' % s), sys.argv[2:])
