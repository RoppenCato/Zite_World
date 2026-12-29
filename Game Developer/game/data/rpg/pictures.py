"""The bag's pictures of the kit's weapons and shields, made out of the shapes he really carries (arms.json), so that a tile and his arm show the same thing.
    python game/data/rpg/pictures.py [shield_plain ...]        all of them, or a few; game/ui/icon/arm_<shape>.png.  Then sh tools/check.sh, which takes them in."""
import json, os, runpy, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, '..', '..', '..', 'tools', 'ui', 'shape_icons.py')
arms = json.load(open(os.path.join(HERE, 'arms.json'), encoding='utf8'))['arms']
all_ = sys.argv[1:] or sorted({s for a in arms.values() for s in a['shapes']})
run = subprocess.run
subprocess.run = lambda a, **k: run(a + ['file=res://data/rpg/idea.json'], **k)      # with the kit on, for only then its own shapes are known
sys.argv = [TOOL] + [f'{s}=arm_{s}' for s in all_]
runpy.run_path(TOOL, run_name='__main__')
