"""Paints the icons and lays them on sheets.
    python make.py ab            all of abilities.py          (ab talents goods ... : the modules below)
    python make.py w_charge m_blink          named ones        out=<folder> elsewhere than out/game/ui/icons
    python make.py sheet <name> <ids or a module>       work/icons/sheet_<name>.png: 128 and, beside it, 40 pixels"""
import sys, os, time, math, importlib
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MODS = dict(r3='round3', ab='abilities', tal='talents', goods='goods', auras='auras', items='items', bags='bags')
def load():
    o = {}
    for m in MODS.values():
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m + '.py')): o.update({k: (m, v) for k, v in importlib.import_module(m).ICONS.items() if k not in o})
    return o
def one(a):
    n, out = a; t = time.time(); all_ = load(); f = all_[n][1]
    try: r = f(n) if getattr(f, 'named', False) else f(); (r.done(**getattr(r, 'last', {})) if hasattr(r, 'done') else r).save(os.path.join(out, n + '.png')); return n, None, time.time() - t
    except Exception as e: import traceback; return n, ' / '.join(l.strip() for l in traceback.format_exc().splitlines()[-4:]), time.time() - t
def same(out):
    import shutil
    from auras import SAME
    for k, v in SAME.items():
        if os.path.exists(os.path.join(out, v + '.png')): shutil.copyfile(os.path.join(out, v + '.png'), os.path.join(out, k + '.png'))
def ids(a):
    all_ = load(); o = []
    for q in a: o += [k for k, (m, _) in all_.items() if m == MODS.get(q)] if q in MODS else [q]
    return o, all_
def sheet(name, L, src=None, cols=None):
    from paint import OUT, WORK
    from PIL import Image, ImageDraw, ImageFont
    src = src or OUT; cols = cols or 10; cw, ch = 128 + 6 + 40 + 8, 128 + 20; w = Image.new('RGB', (cols * cw, math.ceil(len(L) / cols) * ch), (26, 24, 34)); d = ImageDraw.Draw(w); f = ImageFont.truetype('arial.ttf', 12)
    for i, n in enumerate(L):
        x, y = i % cols * cw, i // cols * ch; q = os.path.join(src, n + '.png'); d.text((x + 2, y + 131), n, (235, 230, 245), f)
        if os.path.exists(q): im = Image.open(q).convert('RGB'); w.paste(im, (x, y)); w.paste(im.resize((40, 40), Image.LANCZOS), (x + 134, y + 4))
        else: d.text((x + 40, y + 50), '?', (255, 80, 80), f)
    o = os.path.join(WORK, 'sheet_%s.png' % name); w.save(o); print(o, w.size); return o
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if '=' not in q]; K = dict(q.split('=', 1) for q in sys.argv[1:] if '=' in q)
    if a[0] == 'sheet': L, _ = ids(a[2:]); sheet(a[1], L, K.get('src'), int(K.get('cols', 10))); sys.exit()
    from paint import OUT
    out = K.get('out', OUT); os.makedirs(out, exist_ok=True); L, all_ = ids(a); bad = [n for n in L if n not in all_]
    if bad: print('nobody paints:', bad)
    L = [n for n in L if n in all_]; t = time.time()
    with ProcessPoolExecutor(int(K.get('n', 8))) as ex: R = list(ex.map(one, [(n, out) for n in L]))
    for n, e, s in R:
        if e: print('FAULT', n, '|', e[:400])
    same(out); print(len([1 for r in R if not r[1]]), 'painted, %.0f s' % (time.time() - t))
    if K.get('sheet'): sheet(K['sheet'], L, out, int(K.get('cols', 10)))
