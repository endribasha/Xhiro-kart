# Rifà i kart dai GLB Meshy originali (3 alla volta). Serve bpy (pip install bpy) e i GLB in una cartella.
# uso: python3 tools/kart/meshy2kart/run.py <cartella GLB Meshy> <cartella uscita> [id ...]
# Per ogni id scrive <id>_raw.glb, <id>_tex.png, <id>_meta.json. Poi: vedi README.md (wrapkart.mjs).
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));src,out=sys.argv[1],sys.argv[2];ids=sys.argv[3:]
P={k:v for k,v in json.load(open(os.path.join(H,'piloti.json'))).items() if not k.startswith('_')}
os.makedirs(out,exist_ok=True)
def run(id):
    c=dict(P[id]);f=c.pop('file')
    cfg=dict(src=os.path.join(src,f+'.glb'),out=os.path.join(out,id),**c)
    r=subprocess.run([sys.executable,os.path.join(H,'build.py'),json.dumps(cfg)],capture_output=True,text=True)
    keep=[l for l in (r.stdout+r.stderr).splitlines() if l.startswith(('isole','area','ruote','fatto','Traceback','  File','Error','RuntimeError','ValueError'))]
    return id+'\n  '+'\n  '.join(keep[-8:])
with ThreadPoolExecutor(3) as ex:
    for s in ex.map(run,ids or list(P)): print(s,flush=True)
