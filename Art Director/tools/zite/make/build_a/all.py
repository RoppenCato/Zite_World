"""Several scripts in one sitting (Blender's seats are few):  python tools/zite/bl.py tools/zite/make/build_a/all.py hearthglade props:chest,herb_1 millbrook [out=work/build_a/t: there, in folders by place]"""
import importlib, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import craft
A = craft.args(); O = next((q[4:] for q in A if q.startswith('out=')), None)
for q in A:
    if '=' in q: continue
    m, _, n = q.partition(':'); importlib.import_module(m); craft.build(m, craft.FOLDER[m], n.split(',') if n else (), O and O + '/' + m)
