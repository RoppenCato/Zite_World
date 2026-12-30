"""Pictures from the running game, silent and out of sight, on one sheet. Changes nothing in the game's folder.
    python tools/zite/see/ingame.py <name> bosses king_gloop vyrathax ...        he runs into the lair, two pictures of each
    python tools/zite/see/ingame.py <name> mobs wild_boar:7 harpy ...            the creature before him where he stands (:metres)
    python tools/zite/see/ingame.py <name> play "words; snap a; snap b"          anything (game/src/shot.gd says the words)
    python tools/zite/see/ingame.py <name> looks "a:x,z,yaw,pitch,far/b:..."
    python tools/zite/see/ingame.py sync                                         a copy of the game in work/play with this studio's out/game laid over it; MINE=1 before a command takes the pictures there
More: W=640 H=400 COLS=3 T=280 before it; what stands last and has a '=' goes to the game as it is (clock=22 hud=0).
Pictures in work/game/<name>/, the sheet in work/game/<name>.png"""
import os, subprocess, sys, glob
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); AD = os.path.abspath(os.path.join(HERE, '..', '..', '..')); GD = os.environ.get('FROM') or os.path.join(os.path.dirname(AD), 'Game Developer')      # FROM: another checkout's Game Developer folder, COPY: the name of its copy in work/
PLAY = os.path.join(AD, 'work', os.environ.get('COPY', 'play')); sh = r'C:\Program Files\Git\bin\sh.exe'; sh = sh if os.path.exists(sh) else 'sh'
if sys.argv[1] == 'sync':
    import shutil
    for d in ('game', 'tools'): r = subprocess.run(['robocopy', os.path.join(GD, d), os.path.join(PLAY, d), '/MIR', '/NFL', '/NDL', '/NJH', '/NP', '/R:1', '/W:1'], capture_output=True, text=True, errors='replace'); print(d, 'copied' if r.returncode < 8 else r.stdout[-600:])
    n = 0; O = os.path.join(AD, 'out', 'game')
    for q, _, F in os.walk(O):
        for f in F:
            x = os.path.join(q, f); y = os.path.join(PLAY, 'game', os.path.relpath(x, O))
            if not os.path.exists(y) or open(x, 'rb').read() != open(y, 'rb').read(): os.makedirs(os.path.dirname(y), exist_ok=True); shutil.copyfile(x, y); n += 1; print('  newer here:', os.path.relpath(x, O)) if n <= 40 else None
    # the game's own step (its tools/take.py): the hero and what he wears come in by a script, each says so in its .import
    paper = open(os.path.join(PLAY, 'tools', 'figure.import'), encoding='utf8').read()
    for f in glob.glob(os.path.join(PLAY, 'game', 'models', 'hero', '*.glb')) + glob.glob(os.path.join(PLAY, 'game', 'models', 'armor', '*.glb')):
        if not os.path.exists(f + '.import') or 'models/import.gd' not in open(f + '.import', encoding='utf8').read(): open(f + '.import', 'w', encoding='utf8', newline='\n').write(paper.replace('res://models/hero.glb', 'res://' + os.path.relpath(f, os.path.join(PLAY, 'game')).replace(os.sep, '/')))
    # two words of this studio's for the camera, only in the copy: pet <model> <clip> <left,up,fore> [time] [turn] [mesh to hide]: a model before him; made <tier> [one]: he wears what hands made
    f = os.path.join(PLAY, 'game', 'src', 'shot.gd'); q = open(f, encoding='utf8').read(); a = '\t\t"hud": Ui.it.hud.unseen'
    if '"pet":' not in q and a in q:
        w = '''"pet":
\tvar n: Node3D = load("res://models/" + x + ".glb").instantiate()
\tmain.add_child(n)
\tvar o := w[3].split_floats(",")
\tn.global_position = _before(o[2], o[0]) + Vector3(0, o[1], 0)
\tn.rotation.y = main.view.yaw + deg_to_rad(float(w[5]) if w.size() > 5 else 0.0)
\tfor m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
\t\tm.material_override = Look.mat("figure" if x.begins_with("pets") else "built")
\t\tif w.size() > 6 and m.name == w[6]: m.visible = false
\tvar ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
\tif ap and ap.has_animation(w[2]):
\t\tap.play(w[2])
\t\tap.seek(float(w[4]) if w.size() > 4 else 0.0, true)
\t\tif w.size() > 4: ap.pause()
"made":
\tvar two := not "one" in w
\tfor s: String in ["head", "shoulders", "chest", "hands", "legs", "feet"]: Sheet.gear[s] = Items.make("made_%s_%s_%02d" % [Sheet.cls, s, int(x)])
\tSheet.gear.weapon = Items.make("made_%s_%02d" % [("greatsword" if two else "sword") if Sheet.cls == "warrior" else ("staff" if two else "wand"), int(x)])
\tif two: Sheet.gear.erase("offhand")
\telse: Sheet.gear.offhand = Items.make("made_%s_%02d" % ["shield" if Sheet.cls == "warrior" else "orb", int(x)])
\tfor s: String in Sheet.SLOTS: if Sheet.gear.has(s) or s == "offhand": Bus.it.worn.emit(s, Sheet.gear.get(s, {}))
\tSheet._changed()
'''
        q = q.replace(a, ''.join('\t\t' + l + '\n' for l in w.strip().split('\n')) + a, 1); open(f, 'w', encoding='utf8', newline='\n').write(q)
    r = subprocess.run([sh, '-c', '. tools/godot.sh; "$G" --path game --headless --import 2>&1 | grep -i error | head -5'], cwd=PLAY, capture_output=True, text=True, errors='replace'); print(n, 'files of ours laid over it', r.stdout[-800:]); sys.exit()
if os.environ.get('MINE'): GD = PLAY
name, kind, *a = sys.argv[1:]; extra = [q for q in a if '=' in q and ' ' not in q]; a = [q for q in a if q not in extra]; out = os.path.join(AD, 'work', 'game', name); os.makedirs(out, exist_ok=True)
for f in glob.glob(out + '/*.png'): os.remove(f)
W, H, COLS = int(os.environ.get('W', 640)), int(os.environ.get('H', 400)), int(os.environ.get('COLS', 3))
HERO = os.environ.get('HERO', 'cls warrior; lvl 60; gear 60 epic; learn all'); order = []
if kind == 'bosses':
    w = [HERO, 'hud off', 'secs 1']
    for b in a: w += ['boss ' + b, 'look target', 'secs 2.6', 'look target', 'hold forward', 'secs %s' % os.environ.get('RUN', '1.6'), 'let forward', 'look target', 'secs .4', 'snap %s_a' % b, 'secs 1.6', 'look target', 'secs .2', 'snap %s_b' % b, 'clear']; order += [b + '_a', b + '_b']
    arg = 'play=' + '; '.join(w)
elif kind == 'mobs':
    w = [HERO, 'hud off', os.environ.get('AT', 'tp 80,960'), 'secs 1']
    for b in a:
        b, _, m = b.partition(':'); w += ['clear', 'mob %s %s' % (b, m or 6), 'look target', 'secs .7', 'snap ' + b]; order.append(b)
    arg = 'play=' + '; '.join(w)
elif kind == 'play': arg = 'play=' + a[0]; order = [q.split()[1] for q in a[0].split(';') if q.strip().startswith(('snap ', 'strip '))]
else: arg = 'looks=' + a[0]; order = [q.split(':')[0] for q in a[0].split('/') if q]
r = subprocess.run([sh, 'tools/run.sh', arg, 'out=' + out.replace('\\', '/'), *extra], cwd=GD, env={**os.environ, 'W': str(W), 'H': str(H), 'T': os.environ.get('T', '280')}, capture_output=True, text=True, encoding='utf8', errors='replace')
print('\n'.join(l for l in (r.stdout + r.stderr).split('\n') if '!!' in l or 'BOT' in l or 'ERROR' in l)[:3000])
P = [(o, os.path.join(out, o + '.png')) for o in order]; P = [(o, p) for o, p in P if os.path.exists(p)]; print(len(P), 'of', len(order), 'pictures')
if P:
    per = int(os.environ.get('PER', 9)); F = ImageFont.truetype('arial.ttf', 17)
    for k in range(0, len(P), per):
        q = P[k:k + per]; im = Image.new('RGB', (W * min(COLS, len(q)), H * -(-len(q) // COLS))); d = ImageDraw.Draw(im)
        for i, (o, p) in enumerate(q):
            x, y = i % COLS * W, i // COLS * H; s = Image.open(p).convert('RGB'); im.paste(s if s.size == (W, H) else s.resize((W, H)), (x, y)); d.text((x + 6, y + 4), o, font=F, fill='white', stroke_width=2, stroke_fill='black')
        f = os.path.join(AD, 'work', 'game', name + ('' if len(P) <= per else '_%d' % (k // per + 1)) + '.png'); im.save(f); print('SHEET', f, im.size)
