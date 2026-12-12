# Copia le misure (extras: len, h, w, ruote) di un kart già nel gioco in un meta.json per wrapkart.mjs.
# Così un kart rifatto tiene le ruote già corrette a mano. uso: python3 tools/kart/meshy2kart/extras.py <kart.glb> <meta.json>
import sys,json,struct
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n])
ex=[nd['extras'] for nd in j['nodes'] if nd.get('extras')][0]
json.dump({'extras':ex},open(sys.argv[2],'w'));print(json.dumps(ex['motion']['wheels']))
