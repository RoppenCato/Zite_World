"""What is there and what is still missing, against the lists:  python tools/zite/check.py [part of a path ...]     e.g. nature/sunblossom, mobs, weapons, icons
Every name comes from docs/names.md, the game's docs/town-ids.md and docs/design.md. Says also what is wrong with a file: too many triangles, a movement missing, byte normals on a thing with bones, numbers that are none."""
import json, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AD = os.path.join(HERE, '..', '..'); GD = os.path.join(AD, '..', 'Game Developer', 'docs'); OUT = os.path.join(AD, 'out', 'game')
rd = lambda p: open(p, encoding='utf8').read()
def spread(t):
    m = re.fullmatch(r'(\w+?)_([a-z0-9])\.\.([a-z0-9])', t); return [t] if not m else ['%s_%s' % (m[1], chr(c)) for c in range(ord(m[2]), ord(m[3]) + 1)]
def names():
    o = {}; s = rd(os.path.join(AD, 'docs', 'names.md')); part = lambda a, b: s[s.index(a):s.index(b) if b else None]
    def add(root, text, skip=()): 
        for t in re.findall(r'`([^`]+)`', text):
            if re.fullmatch(r'[\w.]+', t) and t not in skip: [o.setdefault(root + '/' + n, 1) for n in spread(t)]
    for sec, root in ((part('## nature/', '## props/'), 'nature'), (part('## town/', '## land/'), 'town')):
        for l in sec.split('\n'):
            m = re.match(r'\| `(\w+)` \|(.*)', l)
            if m: add(root + '/' + m[1], m[2])
    add('props', part('## props/', '## town/').split('\n', 1)[1], ('body', 'lid')); add('land', part('## land/', None), ('crystal', 'heart', 'ring_a', 'ring_b', 'shards'))
    t = rd(os.path.join(GD, 'town-ids.md'))
    for q in re.findall(r'^\| `([\w/]+)`', t, re.M): o.setdefault(q, 1)
    f = os.path.join(GD, 'folk-ids.md')
    if os.path.exists(f):
        t = rd(f); t = t[t.index('## 1.'):t.index('## 2.')]
        for l in re.findall(r'^\| \d\. [^|]+\|([^|]+)\|', t, re.M): [o.setdefault('folk/' + q, 1) for c in re.findall(r'`([^`]+)`', l) for q in c.split()]
        for q in 'herb_1 herb_2 herb_3 notice_board'.split() + re.findall(r'quest/\w+', t): o.setdefault('props/' + q, 1)
    d = rd(os.path.join(GD, 'design.md')); m = d[d.index('## 3. Mobs'):d.index('### Bosses')]; b = d[d.index('### Bosses'):d.index('## 4.')]
    for q in re.findall(r'^\| `(\w+)`', m, re.M): o['mobs/' + q] = 1
    for q in re.findall(r'`(rare_\w+)`', m): o['mobs/' + q] = 1
    for q in re.findall(r'^\| `(\w+)`', b, re.M): o['bosses/' + q] = 1
    for q in set(re.findall(r'`(mount_\w+)`', d)): o['mounts/' + q] = 1
    for k in 'sword axe mace greatsword greataxe greatmace shield staff wand orb'.split():
        for i in range(13): o['weapons/%s_%02d' % (k, i)] = 1
    for i in range(13): o['armor/warrior_%02d' % i] = o['armor/magician_%02d' % i] = 1
    o['hero/hero_m'] = o['hero/hero_f'] = 1; return list(o)
# armor: one file holds his suit and hers (hers is finer since drop 52)
BUDGET = {'hero': 16000, 'armor': 36000, 'weapons': 4200, 'mobs': 13000, 'bosses': 42000, 'folk': 11500, 'mounts': 13000, 'nature': 6500, 'props': 4000, 'town': 14000, 'ruins': 14000, 'land': 42000}
MOVES = {'mobs': 'idle walk run attack attack2 cast hit death', 'bosses': 'idle walk attack attack2 cast hit death', 'folk': 'idle talk work sit', 'mounts': 'idle walk run jump'}
def read(p): b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n])
def broken(p, j):
    """numbers that are none (weights that add up to nothing, a leaf too wide): Godot hangs on them without a word"""
    import numpy as np
    b = open(p, 'rb').read(); b = b[28 + struct.unpack('<I', b[12:16])[0]:]; V = j['bufferViews']; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
    return sum(int((~np.isfinite(np.frombuffer(b, '<f4', a['count'] * N[a['type']], V[a['bufferView']].get('byteOffset', 0) + a.get('byteOffset', 0)))).sum()) for a in j['accessors'] if a['componentType'] == 5126 and 'bufferView' in a and not V[a['bufferView']].get('byteStride'))
def look(p, root):
    j = read(p); a = j['accessors']; t = sum(a[q['indices']]['count'] // 3 for m in j['meshes'] for q in m['primitives']); w = []
    if t > BUDGET.get(root, 99999): w.append('%d triangles (at most %d)' % (t, BUDGET[root]))
    c = {q['name'] for q in j.get('animations', [])}; miss = [q for q in MOVES.get(root, '').split() if q not in c]
    if miss: w.append('no ' + ' '.join(miss))
    if j.get('skins') and any(a[q['attributes']['NORMAL']]['componentType'] != 5126 for m in j['meshes'] for q in m['primitives']): w.append('byte normals on a thing with bones')
    if any('COLOR_0' not in q['attributes'] for m in j['meshes'] for q in m['primitives']): w.append('no colours')
    k = broken(p, j)
    if k: w.append('%d BROKEN NUMBERS: Godot will hang' % k)
    if root == 'mounts' and not any(q.get('name') == 'seat' for q in j['nodes']): w.append('no seat')
    if root == 'weapons' and not any(q.get('name') == 'tip' for q in j['nodes']): w.append('no tip')
    if (p.replace('\\', '/').endswith('/hero_f.glb') or root == 'armor') and 'figure' not in j['asset'].get('extras', {}): w.append('HER FIGURE IS NOT ON IT: python tools/zite/make/hero/figure.py out')
    return w
if __name__ == '__main__':
    want = names(); ask = sys.argv[1:]; have = {os.path.relpath(os.path.join(d, f), os.path.join(OUT, 'models')).replace('\\', '/')[:-4] for d, _, fs in os.walk(os.path.join(OUT, 'models')) for f in fs if f.endswith('.glb')}; G = {}
    for n in want: G.setdefault('/'.join(n.split('/')[:-1]), []).append(n)
    for g, L in G.items():
        if ask and not any(q in n for q in ask for n in L): continue
        miss = [n.split('/')[-1] for n in L if n not in have]; print('%-24s %3d of %3d%s' % (g, len(L) - len(miss), len(L), '' if not miss else '   missing: ' + ' '.join(miss)))
        for n in L:
            if n in have:
                w = look(os.path.join(OUT, 'models', n + '.glb'), g.split('/')[0])
                if w: print('      %s: %s' % (n, '; '.join(w)))
    x = sorted(have - set(want)); x = [q for q in x if not ask or any(a in q for a in ask)]
    if x: print('not on any list:', ' '.join(x))
    print('in all %d of %d models' % (len(set(want) & have), len(want)))
