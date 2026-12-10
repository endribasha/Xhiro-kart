#!/usr/bin/env python3
"""Ricomprime le texture di uno o più kart .glb (WebP, lato max 1024, qualità 80) senza toccare la geometria.
Riscrive il file solo se diventa più leggero.
Uso: python3 tools/kart/slimtex.py assets/04-game/karts/genti.glb [altri.glb ...] [--size 1024] [--q 80]
"""
import json,struct,io,base64,re,sys
from PIL import Image
def rebuild(d, size, q):
    jl=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+jl]); bo=20+jl+8
    blen=struct.unpack('<I',d[20+jl:24+jl])[0]; B=d[bo:bo+blen]
    repl={}
    for im in J.get('images',[]):
        bv=J['bufferViews'][im['bufferView']]; o=bv.get('byteOffset',0); b=B[o:o+bv['byteLength']]
        I=Image.open(io.BytesIO(b)).convert('RGB')
        if I.size[0]>size: I=I.resize((size,size),Image.LANCZOS)
        out=io.BytesIO(); I.save(out,'WEBP',quality=q,method=6); nb=out.getvalue()
        if len(nb)<len(b): repl[im['bufferView']]=nb; im['mimeType']='image/webp'
    # splice: replace image ranges in place, shift later offsets (keeps shared/interleaved views intact)
    edits=sorted((J['bufferViews'][i].get('byteOffset',0), J['bufferViews'][i]['byteLength'], i, nb) for i,nb in repl.items())
    nbuf=bytearray(); cur=0; shifts=[]
    for o,l,i,nb in edits:
        nbuf+=B[cur:o]; newo=len(nbuf); pad=(-len(nb))%4; nbuf+=nb+b'\0'*pad
        shifts.append((o,l,newo-o,len(nb)+pad-l,i,len(nb))); cur=o+l
    nbuf+=B[cur:]
    for k,bv in enumerate(J['bufferViews']):
        o=bv.get('byteOffset',0); hit=[x for x in shifts if x[4]==k]
        if hit: bv['byteOffset']=o+hit[0][2]; bv['byteLength']=hit[0][5]; continue
        d=sum(x[3] for x in shifts if x[0]+x[1]<=o)
        bv['byteOffset']=o+d
    while len(nbuf)%4: nbuf.append(0)
    J['buffers'][0]['byteLength']=len(nbuf)
    js=json.dumps(J,separators=(',',':')).encode();
    while len(js)%4: js+=b' '
    body=struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(nbuf),0x004E4942)+bytes(nbuf)
    return b'glTF'+struct.pack('<II',2,12+len(body))+body
import argparse, os
ap=argparse.ArgumentParser(); ap.add_argument('files',nargs='+'); ap.add_argument('--size',type=int,default=1024); ap.add_argument('--q',type=int,default=80)
a=ap.parse_args()
for f in a.files:
    d=open(f,'rb').read(); nd=rebuild(d,a.size,a.q)
    if len(nd)<len(d): open(f,'wb').write(nd); print(f, len(d)//1024,'->',len(nd)//1024,'KiB')
    else: print(f,'invariato')
