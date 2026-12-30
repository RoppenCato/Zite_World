"""Sheets of the second half: python see2.py out.png id,id [try] [key=value of ../folk/see.py]      each: from before, aside, behind, large"""
import subprocess, sys, os
H = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[1:]; d = 'work/folk2/try' if 'try' in a else 'out/game/models/folk'; a = [q for q in a if q != 'try']
sys.exit(subprocess.call([sys.executable, os.path.join(H, '..', 'folk', 'see.py'), *a, 'dir=' + d]))
