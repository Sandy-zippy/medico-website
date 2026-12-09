"""Re-installs the shared banner styles (lib.CSS) on every page that has them, after a change to lib.py. Idempotent."""
import glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
os.chdir(os.path.join(HERE, '..', '..'))
from lib import CSS
for p in glob.glob('**/index.html', recursive=True):
    if p.startswith(('_tools', 'marketing/')):
        continue
    s0 = open(p, encoding='utf-8').read()
    if 'id="zs-real-css"' not in s0:
        continue
    s = re.sub(r'<style id="zs-real-css">.*?</style>', lambda m: CSS, s0, count=1, flags=re.S)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); print(p)
