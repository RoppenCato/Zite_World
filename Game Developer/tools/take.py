"""Takes what the studios have delivered into the game: everything under their out/game that is newer or not there yet. Called by tools/take.sh; LIST=1 only says what would come."""
import filecmp, os, shutil
from pathlib import Path

here = Path(__file__).resolve().parent.parent
game = here / 'game'
only_list = bool(os.environ.get('LIST'))
n = 0
for studio in ('Art Director', 'Sound Director'):
    src = here.parent / studio / 'out' / 'game'
    if not src.is_dir():
        continue
    for f in sorted(src.rglob('*')):
        if not f.is_file() or f.suffix in ('.blend', '.wav', '.import', '.tmp', '.blend1'):
            continue
        to = game / f.relative_to(src)
        if to.exists() and to.stat().st_size == f.stat().st_size and filecmp.cmp(f, to, shallow=False):
            continue
        n += 1
        print('TAKE:', f.relative_to(src).as_posix())
        if not only_list:
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, to)
# the hero and his armour are brought in by a script of our own (models/import.gd): each says so in its .import, a copy of tools/figure.import
paper = (here / 'tools' / 'figure.import').read_text(encoding='utf8')
if not only_list:
    for f in [*(game / 'models' / 'hero').glob('*.glb'), *(game / 'models' / 'armor').glob('*.glb')]:
        at = f.with_name(f.name + '.import')
        if not at.exists():
            at.write_text(paper.replace('res://models/hero.glb', 'res://' + f.relative_to(game).as_posix()), encoding='utf8', newline='\n')
print('TAKE:', n, 'files')
