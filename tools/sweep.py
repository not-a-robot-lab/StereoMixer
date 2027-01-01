# Tries many orientations and row orders and keeps the shortest complete routing. usage: sweep.py folder runs workers outfolder track
import sys,os,re,random,shutil,subprocess,json
from concurrent.futures import ThreadPoolExecutor
D,RUNS,WK=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);src=open(D+'/design.py').read();OUT=sys.argv[4]
add=re.compile(r"add\('(\w+)',(R8|C8|C12|SOD|S23|SO8),('.*?'),(\{.*?\}),([\w\[\].]+),([\w\[\].]+?)(?:,(\d+))?(,False)?\)")
GR=[['R101','C101','R109'],['R102','C102','R110'],['R105','R103','C107'],['R106','R104','C108'],['R111','C105','R107'],['R112','C106','R108']] if 'main' in D else []
def variant(i):
    rnd=random.Random(i*7+1+int(os.environ.get('SEED','0')));pos={m[1]:(m[5],m[6]) for m in add.finditer(src)}
    if i:
        for g in GR:
            p=[pos[r] for r in g]
            if rnd.random()<float(os.environ.get('PS','.6')):
                a,b=rnd.sample(range(len(g)),2);p[a],p[b]=p[b],p[a]
            for r,q in zip(g,p):pos[r]=q
    def sub(m):
        a=(int(m[7] or 0)+(180 if rnd.random()<float(os.environ.get('PF','.5')) else 0))%360 if i else int(m[7] or 0)
        return f"add('{m[1]}',{m[2]},{m[3]},{m[4]},{pos[m[1]][0]},{pos[m[1]][1]},{a}{m[8] or ''})"
    return add.sub(sub,src)
TW=sys.argv[5]
def run(i):
    w=f'/tmp/sw_{os.path.basename(D)}_{i}';shutil.rmtree(w,ignore_errors=True);shutil.copytree(D,w);open(w+'/design.py','w').write(variant(i));env=dict(os.environ,TMPD=w)
    q=subprocess.run(['python3','build.py'],cwd=w,env=env,capture_output=True,text=True)
    if not os.path.exists(w+'/placed.kicad_pcb'):print(i,q.stderr[-300:]);return 9e9,i,w
    try:o=subprocess.run(['python3','router/autoroute.py',w+'/placed.kicad_pcb',w+'/route.txt',TW,os.environ.get('CL','.25'),'.4','.3',str(i+1)],capture_output=True,text=True,timeout=150).stdout.split()
    except subprocess.TimeoutExpired:print(i,'timeout',flush=True);return 9e9,i,w
    v=[float(x) for x in o[1:]];k=(v[0]+v[1]*50)*1000+v[3]+8*v[4];print(i,v,round(k),flush=True);return k,i,w
T0=__import__('time').time()
with ThreadPoolExecutor(WK) as ex:res=sorted(ex.map(lambda i:run(i) if __import__('time').time()-T0<float(os.environ.get('TMAX','400')) else (9e9,i,''),range(RUNS)))
k,i,w=res[0];print('best',[(round(a),b) for a,b,_ in res[:4]]);os.makedirs(OUT,exist_ok=True)
for f in('design.py','route.txt','placed.kicad_pcb'):shutil.copy(f'{w}/{f}',OUT)
