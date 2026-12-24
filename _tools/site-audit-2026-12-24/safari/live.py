import subprocess,glob,random
from concurrent.futures import ThreadPoolExecutor as T
def g(f):
    u='https://themedicogroup.com/'+f.replace('index.html','')+'?v='+str(random.random())
    b=subprocess.run(['curl','-s','--retry','3',u],capture_output=True).stdout
    return f,b==open(f,'rb').read()
fs=[f for f in glob.glob('**/index.html',recursive=True) if not f.startswith('_')]+['align-fixes.css']+glob.glob('img/2026/12/photo-fix/*')
with T(8) as e: r=list(e.map(g,fs))
print(len(r),'not matching:',[f for f,o in r if not o])
