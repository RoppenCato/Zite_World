"""A drop made ready:  python tools/zite/drop.py <name> <part of a path> [...]      e.g. drop.py 01-first-valley nature/sunblossom town/hearthglade mobs/green_slime
Lays contact sheets of those models into out/<name>/sheet_*.png (at most 24 on one, seen as in the game: from before, aside and a little above), and out/<name>/list.md with triangles, size, movements and their seconds.
Nothing is judged by it: look at the sheets. NOTES.md is written by hand."""
import json, os, struct, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AD = os.path.abspath(os.path.join(HERE, '..', '..')); M = os.path.join(AD, 'out', 'game', 'models')
def read(p): b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), len(b)
def line(p):
    j, size = read(p); a = j['accessors']; t = sum(a[q['indices']]['count'] // 3 for m in j['meshes'] for q in m['primitives']); lo, hi = [9e9] * 3, [-9e9] * 3
    for n in j['nodes']:
        if 'mesh' not in n: continue
        o = n.get('translation', [0, 0, 0])
        for q in j['meshes'][n['mesh']]['primitives']: c = a[q['attributes']['POSITION']]; lo = [min(lo[i], c['min'][i] + o[i]) for i in range(3)]; hi = [max(hi[i], c['max'][i] + o[i]) for i in range(3)]
    mv = ' '.join('%s %.2f' % (c['name'], max(a[s['input']]['max'][0] for s in c['samplers'])) for c in j.get('animations', [])); ms = [m['name'] for m in j['meshes']]
    return '| `%s` | %d | %.1f x %.1f x %.1f | %d | %s | %s |' % (os.path.relpath(p, M).replace('\\', '/')[:-4], t, hi[0] - lo[0], hi[2] - lo[2], hi[1] - lo[1], size // 1024, ' '.join(ms) if len(ms) > 1 else '', mv)
def main(name, ask):
    out = os.path.join(AD, 'out', name); os.makedirs(out, exist_ok=True); G = {}
    for d, _, fs in os.walk(M):
        for f in sorted(fs):
            p = os.path.join(d, f); r = os.path.relpath(p, M).replace('\\', '/')
            if f.endswith('.glb') and any(q in r for q in ask): G.setdefault(os.path.dirname(r), []).append(p)
    L = ['| Model | Triangles | Wide x deep x high (m) | KB | Meshes | Movements (seconds) |', '| --- | --- | --- | --- | --- | --- |']; jobs = []
    for g, P in sorted(G.items()):
        L += [line(p) for p in P]
        for i in range(0, len(P), 24): Q = P[i:i + 24]; jobs.append([sys.executable, os.path.join(HERE, 'look.py'), 'pieces', *Q, os.path.join(out, 'sheet_%s%s.png' % (g.replace('/', '_'), '_%d' % (i // 24 + 1) if len(P) > 24 else '')), 'cols=%d' % min(6, max(3, len(Q))), 'cell=310x290', 'view=-35:12'] + (['clip=idle'] if g.split('/')[0] in ('mobs', 'bosses', 'folk', 'mounts') else []) + (['lift=1', 'view=-20:6'] if g == 'weapons' else []))
    open(os.path.join(out, 'list.md'), 'w', encoding='utf8', newline='\n').write('\n'.join(L) + '\n'); R = []
    for j in jobs:      # two at once: look.py keeps to two places anyway
        R.append(subprocess.Popen(j, cwd=AD))
        if len(R) >= 2: R.pop(0).wait()
    [r.wait() for r in R]; print(len(L) - 2, 'models,', len(jobs), 'sheets in', out)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:]) if len(sys.argv) > 2 else sys.exit(__doc__)
