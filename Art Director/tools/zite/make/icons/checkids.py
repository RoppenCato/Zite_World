"""Are all icons there that the game's data ask for, are they 128 x 128, and which two are hard to tell apart at 40 pixels?   python checkids.py <the game's data folder>"""
import sys, os, json, re
import numpy as np
from PIL import Image
from paint import OUT
D = sys.argv[1]; J = lambda n: json.load(open(os.path.join(D, n + '.json'), encoding='utf8')); want = set()
def walk(o, f):
    if isinstance(o, dict):
        for k, v in o.items(): f(k, v); walk(v, f)
    elif isinstance(o, list): [(f(v['id'] if isinstance(v, dict) and 'id' in v else '', v), walk(v, f)) for v in o]
for n in ('abilities', 'talents', 'trinkets', 'goods'):
    if not os.path.exists(os.path.join(D, n + '.json')): print('no', n); continue
    j = J(n); before = len(want); walk(j, lambda k, v: want.add(v['icon'] if v.get('icon') else k.split('/')[-1]) if isinstance(v, dict) and v.get('name') else None); print(n, len(want) - before)
q = os.path.join(D, 'quests.json'); want |= set(re.findall(r'"(quest_[a-z_0-9]+)"', open(q, encoding='utf8').read())) if os.path.exists(q) else set(); want -= {'full', 'quest_board'}
have = {f[:-4] for f in os.listdir(OUT) if f.endswith('.png')}; print(len(have), 'icons; missing:', sorted(want - have)); bad = [n for n in have if Image.open(os.path.join(OUT, n + '.png')).size != (128, 128)]; print('wrong size:', bad)
L = sorted(have); A = np.stack([np.asarray(Image.open(os.path.join(OUT, n + '.png')).convert('RGB').resize((20, 20), Image.LANCZOS), np.float32).ravel() for n in L]); R = []
for i in range(len(L)): d = np.sqrt(((A[i + 1:] - A[i]) ** 2).mean(1)); R += [(float(v), L[i], L[i + 1 + k]) for k, v in enumerate(d) if v < 34]
same = [r for r in R if r[0] < 1.0]; print(len(same), 'pairs are the same picture under two names'); print('near:', [(round(a), b, c) for a, b, c in sorted(R) if a >= 1.0][:40]); print('MB', round(sum(os.path.getsize(os.path.join(OUT, n + '.png')) for n in have) / 1e6, 1))
