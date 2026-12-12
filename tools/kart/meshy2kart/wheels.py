# Ruote di un kart dai punti a terra: centro z = centro dell'impronta, raggio dal cerchio più completo.
# Serve quando build.py sbaglia le ruote (è successo con Mamica e Ollga). Legge un *_raw.glb di build.py.
# uso: python3 tools/kart/meshy2kart/wheels.py <kart_raw.glb> [...]
import sys,json,struct,numpy as np
def positions(path):
    b=open(path,'rb').read();jl=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+jl]);bin0=20+jl+8
    out=[]
    for m in j['meshes']:
        for p in m['primitives']:
            a=j['accessors'][p['attributes']['POSITION']];bv=j['bufferViews'][a['bufferView']]
            o=bin0+bv.get('byteOffset',0)+a.get('byteOffset',0);n=a['count']
            if bv.get('byteStride',12)==12: out.append(np.frombuffer(b[o:o+n*12],dtype='<f4').reshape(n,3))
    return np.vstack(out)
def find(V):
    g=V[V[:,1]<0.025];res=[]
    for fr in (True,False):
        for sx in (1,-1):
            P0=g[(np.sign(g[:,0])==sx)&((g[:,2]>0)==fr)]
            if len(P0)<3: continue
            xc=float(np.median(P0[:,0]));zc=float((P0[:,2].min()+P0[:,2].max())/2)
            hx=max(.03,(np.percentile(P0[:,0],95)-np.percentile(P0[:,0],5))/2)
            S=V[(np.abs(V[:,0]-xc)<hx*1.1)&(np.abs(V[:,2]-zc)<0.4)&(V[:,1]<0.7)];P=S[:,[2,1]]
            best=(0,None,0)
            for r in np.arange(0.10,0.40,0.0025):
                d=np.hypot(P[:,0]-zc,P[:,1]-r);inl=(np.abs(d-r)<0.008)
                ang=np.arctan2(P[inl,1]-r,P[inl,0]-zc);cov=len(np.unique(np.floor((ang+np.pi)/(2*np.pi)*24)))
                sc=cov*1000+inl.sum()
                if sc>best[0]: best=(sc,r,cov)
            res.append({'x':round(xc,4),'z':round(zc,4),'r':round(float(best[1]),4),'cy':round(float(best[1]),4),'front':fr,'cov':best[2]})
    return res
if __name__=='__main__':
    for f in sys.argv[1:]: print(f,json.dumps(find(positions(f))))
