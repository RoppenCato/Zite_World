"""which special blows of the game (minds.json) find no movement of their own, or play another though their own is there; and which effects find no bone to start from:
    python tools/zite/see/blows.py          reads out/game/models/mobs and bosses, and the game's data; changes nothing"""
import glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..')); AD = os.path.abspath(os.path.join(H, '..', '..', '..'))
from glb import Glb
M = json.load(open(os.path.join(AD, '..', 'Game Developer', 'game', 'data', 'minds.json'), encoding='utf8')); O = os.path.join(AD, 'out', 'game', 'models')
SPOT = {'hand_r': 'hand_r HandR RightHand hand.R claw_r arm_r handR hand1R clawR haR hR mitR foreR'.split(), 'weapon': 'tip weapon hand_r RightHand HandR handR hand1R wand clawR haR hR mitR sting'.split(), 'mouth': 'mouth jaw Jaw head Head mouth_a jawL'.split(), 'chest': 'chest Spine2 spine2 body'.split()}
for k, m in M.items():
    if not isinstance(m, dict) or 'specials' not in m: continue
    f = next((p for p in (os.path.join(O, d, k + '.glb') for d in ('mobs', 'bosses')) if os.path.exists(p)), None)
    if not f: print('%-18s no file yet' % k); continue
    g = Glb(f); c = {a['name'] for a in g.j.get('animations', [])}; n = {x.get('name', '') for x in g.j['nodes']}; o = []
    for s in m['specials']:
        i, a = s.get('id'), s.get('anim')
        if a and a not in c: o.append('%s asks for "%s", not there' % (i, a))
        elif a and a != i and i in c: o.append('%s plays "%s" though "%s" is there' % (i, a, i))
        elif not a and i not in c: o.append('%s has none of its own (there are: %s)' % (i, ' '.join(sorted(c - {'idle', 'walk', 'run', 'hit', 'death'}))))
    if 'walk' in c and not ('tail1' in n and 'mouth' in n): o += ['no bone for %s' % w for w, L in SPOT.items() if not n & set(L) and w in ('mouth', 'chest')]
    if o: print('%-18s %s' % (k, '; '.join(o)))
