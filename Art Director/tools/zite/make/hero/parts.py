"""The hero's finished parts, to take without modelling them anew (export.py writes them to work/hero/parts/).
    from parts import kept, folk
    s, W = kept('m', 'hair_3'); m.add('hair_3', s, W)          # a finished Skin (do NOT finish() it again) and its weights for the bones of body.hero(sex)
    folk(m, face=2, hair=3, beard=1)                            # body, face, eyes, iris, brows, hair, beard added to the rig at once; body=False leaves the body out
    folk(m, face=2, hair=3, skin='#c5a483', tone='#5b3d39', eye='#55ad5c')      # the same with the colours burnt in (the game then dyes nothing); tones: out/game/models/hero/colours.json, "multiply"
Names: m and f: body, under, face_1..4, eyes_1..4, iris_1..4, brows_1..4, hair_1..6; m only: beard_1..4. The rig must be body.hero('m') or body.hero('f') (every face, hair and beard of one sex fits every other of it). Hair of the one sex on the other: 5 to 10 mm off, look at it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *
KEEP = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')), 'work', 'hero', 'parts'); os.makedirs(KEEP, exist_ok=True)
def there(sex, n): return os.path.exists(os.path.join(KEEP, '%s_%s.npz' % (sex, n)))
def keep(sex, n, s, W): s.n is None and s.normals(); np.savez_compressed(os.path.join(KEEP, '%s_%s.npz' % (sex, n)), p=s.p, f=s.f, c=s.c, a=s.a, w=s.w, k=s.k, n=s.n, W=W.astype(np.float32))
def kept(sex, n):
    z = np.load(os.path.join(KEEP, '%s_%s.npz' % (sex, n))); s = Skin(z['p'], z['f']); s.c, s.a, s.w, s.k, s.n = z['c'], z['a'], z['w'], z['k'], z['n']; return s, z['W'].astype(float)
def _lit(c): return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
def _seen(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def folk(m, face=1, hair=1, beard=0, body=True, under=False, skin=None, tone=None, eye=None):
    N = (['body'] if body else []) + (['under'] if under else []) + ['%s_%d' % (k, face) for k in ('face', 'eyes', 'iris', 'brows')] + (['hair_%d' % hair] if hair else []) + (['beard_%d' % beard] if beard else [])
    for n in N:
        s, W = kept(m.sex, n); d = {'body': skin, 'face': skin, 'iris': eye, 'brow': tone, 'hair': tone, 'bear': tone}.get(n[:4])
        if d: s.c = _seen(_lit(s.c) * _lit(np.array([int(d.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)])))      # the game multiplies light, not paint
        m.add(n, s, W)
    return N
