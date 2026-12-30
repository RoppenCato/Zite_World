"""A rehearsal in plain Python, without Blender: faults and shapes. python tools/zite/make/folk/dry.py first forester_m,miller      writes work/folk/dry/<id>.glb (heads not made yet are a plain ball)"""
import os, sys, importlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', 'armor_m'), os.path.join(H, '..', 'hero'), os.path.join(H, '..', 'weapons'), os.path.join(H, '..', '..')]
sys.dont_write_bytecode = True
import importlib.util
sp = importlib.util.spec_from_file_location('dry_m', os.path.join(H, '..', 'armor_m', 'dry.py')); d = importlib.util.module_from_spec(sp); sp.loader.exec_module(d)
if __name__ == '__main__':
    import run; run.go(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'all', 'dry')
