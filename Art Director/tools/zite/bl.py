"""Runs a script in Blender out of sight, at low priority, and never more than three at once in the whole studio:
    python tools/zite/bl.py my_script.py arg1 arg2          the script finds its arguments with zw.args()
What Blender itself chatters is left out; a fault's lines are shown and the exit code is 1. LIMIT=<seconds> for long ones (300)."""
import os, subprocess, sys, tempfile, time
BL = r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
PLACES = os.path.join(tempfile.gettempdir(), 'zite_ad_places'); HERE = os.path.dirname(os.path.abspath(__file__))
def alive(pid):
    import ctypes
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not h: return False
    c = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(c)); ctypes.windll.kernel32.CloseHandle(h); return c.value == 259
FIRST = (('hero', 'folk', 'props'), ('armor_w', 'mobs_b', 'build_a', 'moves'))  # what the game needs most goes ahead in the queue: 8 and 4 minutes before the rest
def due(script):
    parts = os.path.abspath(script).replace(os.sep, '/').split('/'); return time.time() - next((s for l, s in zip(FIRST, (480, 240)) if any(k in parts for k in l)), 0)
def place(kind='blender', n=3, at=None):
    """waits for one of n places, in the order of `at` (when one's turn is due); gives back the file to remove when done"""
    os.makedirs(PLACES, exist_ok=True); t = time.time(); me = 'wait_%s_%013.2f_%d' % (kind, at or t, os.getpid()); mine = os.path.join(PLACES, me); open(mine, 'w').close()
    try:
        while True:
            q = []
            for w in os.listdir(PLACES):
                if not w.startswith('wait_%s_' % kind): continue
                if w == me or alive(int(w.rsplit('_', 1)[1])): q.append(w)
                else: drop(os.path.join(PLACES, w))
            for i in range(n if not q or min(q) == me else 0):
                f = os.path.join(PLACES, '%s%d' % (kind, i))
                try: h = os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(h, str(os.getpid()).encode()); os.close(h); return f
                except FileExistsError:
                    try:
                        pid = int(open(f).read() or 0)
                        if (pid and not alive(pid)) or time.time() - os.path.getmtime(f) > 3000: os.remove(f)
                    except (OSError, ValueError): pass
                except PermissionError: pass
            if time.time() - t > 2400: sys.exit('no place in 40 minutes')
            time.sleep(.4)
    finally: drop(mine)
def drop(f):
    for _ in range(20):
        try: os.remove(f); return
        except PermissionError: time.sleep(.1)
        except OSError: return
def run(script, args=(), limit=300):
    f = place(at=due(script)); t = time.time()
    try:
        env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONPATH': HERE, 'OMP_NUM_THREADS': '4', 'OPENBLAS_NUM_THREADS': '4'}
        r = subprocess.run([BL, '-b', '--factory-startup', '--python-use-system-env', '--python-exit-code', '1', '-P', os.path.abspath(script), '--', *args], capture_output=True, text=True, encoding='utf8', errors='replace', timeout=limit, env=env, creationflags=0x4000 | 0x08000000)
    except subprocess.TimeoutExpired: print('TOO LONG: over %d s' % limit); return 1
    finally: drop(f)
    skip = ('Blender ', 'Read prefs', 'Warning: ', 'Info: '); out = [l for l in r.stdout.splitlines() if l.strip() and not l.startswith(skip)]; err = [l for l in r.stderr.splitlines() if l.strip()]
    print('\n'.join(out)); 
    if r.returncode or any('Traceback' in l for l in err + out): print('\n'.join(err[-25:])); print('FAILED', r.returncode); return 1
    print('(%.0f s)' % (time.time() - t)); return 0
if __name__ == '__main__': sys.exit(run(sys.argv[1], sys.argv[2:], int(os.environ.get('LIMIT', 300))))
