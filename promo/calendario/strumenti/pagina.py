"""Costruisce index.html del calendario e il kit con prompt e riferimenti. Uso: python3 pagina.py"""
import os,json,shutil,sys
Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,Q);import dati as d
B=os.path.join(Q,'..');ORA='18:30'
def F(f,l,n): return {'f':f,'l':l,'n':n}
def st(i): return f'rif/stile-{i}.jpg'
L=[]
def add(data,tipo,tit,nota,**k): L.append(dict(dict(data=data,tipo=tipo,titolo=tit,nota=nota,stato='pronto',ora=ORA,rif=[],prompt='',img=[],cap='',extra=[]),**k))
add('2026-12-22','Prepara','Prepara i primi poster','Da oggi al 6 gennaio pubblichi poco. Usa questi giorni per creare con ChatGPT i poster della prima settimana (dal 7 gennaio) e le immagini dei piloti sul loro kart. I 18 ritratti per il gioco sono già fatti.',ora='quando vuoi')
E='I poster che mi hai mandato sono schermate piccole: pubblica i tuoi file originali. L\'anteprima qui serve solo a riconoscerlo.'
add('2026-12-23','Poster','Otto piloti a Pogradec',E,img=[F(st(4),'Anteprima','anteprima')],cap='Tetë pilotë, një rrugë buzë liqenit të Pogradecit.\n\nKë zgjedh ti? Shkruaje emrin 👇\nLuaj falas, link në bio.\n\n#xhirokart #lojeshqip #pogradec')
add('2026-12-25','Storia','Auguri di Natale','Facoltativa. Una storia con un tuo poster e questo testo.',stato='facoltativa',cap='Gëzuar Krishtlindjet nga Xhiro Kart! 🎄')
add('2026-12-27','Poster','E Bukura e Dheut a Tirana',E,img=[F(st(1),'Anteprima','anteprima')],cap='Natë në Tiranë. E Bukura e Dheut në mes, Ali Pasha majtas, Nora e Kelmendit djathtas.\n\nKush e kalon e para? 👇\nLuaj falas, link në bio.\n\n#xhirokart #lojeshqip #tirana')
add('2026-12-29','Poster','Nënë Tereza e Drangue a Berat',E,img=[F(st(2),'Anteprima','anteprima')],cap='Berati natën. Nënë Tereza me dritën e saj, Drangue me rrufenë.\n\nMe cilin do të garoje? 👇\nLuaj falas, link në bio.\n\n#xhirokart #lojeshqip #berat')
add('2026-12-31','Storia','Auguri di Capodanno','Facoltativa. Una storia con un tuo poster e questo testo.',stato='facoltativa',cap='Gëzuar Vitin e Ri nga të 18 pilotët e Xhiro Kart! 🎆')
add('2027-01-02','Poster','Teuta contro Skënderbeu',E,img=[F(st(5),'Anteprima','anteprima')],cap='Teuta apo Skënderbeu?\n\nNatë në Tiranë, rrotë më rrotë. Zgjidh anën tënde 👇\nLuaj falas, link në bio.\n\n#xhirokart #lojeshqip #tirana')
add('2027-01-04','Storia','Domanda ai follower','Facoltativa. Una storia con l\'adesivo delle domande.',stato='facoltativa',cap='Cilin pilot do të zgjidhje i pari?')
add('2027-01-06','Poster','Domani si comincia','Annuncia la serie. Un post al giorno, dal 7 gennaio al 20 febbraio, più un meme il martedì e il venerdì.',img=[F('media/nesher.jpg','Immagine del post','feed')],cap='Nesër fillon! 🏁\n\n18 pilotë, 14 pista, 13 objekte. Çdo ditë një post: kush janë, çfarë dinë të bëjnë, ku garojnë.\n\nNa ndiq që të mos humbasësh asnjë. Kë pret më shumë? 👇\nLuaj falas, link në bio.\n\n#xhirokart #lojeshqip #shqiperia')
for data,(t,i) in sorted(d.D.items()):
    p,r=d.prompt(t,i);D={'Pilota':d.P,'Città':d.C,'Oggetto':d.O}[t][i]
    q={'Pilota':D[6],'Città':D[5],'Oggetto':D[6]}[t] if t!='Oggetto' else D[6]
    nota={'Pilota':'Chi è e qual è il suo potere.','Città':'La pista e che cosa si trova correndo.','Oggetto':'A che cosa serve in gara.'}[t]+' Il poster va per primo, tagliato in 4:5. Poi la scheda. La storia esce lo stesso giorno, con l\'adesivo delle domande.'
    s='pronto';ver='';A=t=='Pilota' and os.path.exists(os.path.join(Q,'../../../docs/arte/kart',d.NUM[i]+'.webp'))
    if A: nota='Chi è e qual è il suo potere. La scheda ha già la tua illustrazione, quindi il post può uscire anche solo con quella. Se fai il poster, mettilo per primo, tagliato in 4:5. La storia esce lo stesso giorno, con l\'adesivo delle domande.'
    if i in('beratnata','pogradecstuhi'): s='dopo l\'aggiornamento del gioco';ver='Pubblica solo quando la versione del gioco con questa pista è sul sito.'
    if i in('jovanbregu','ollga'): s='da confermare';ver='Il personaggio viene da un film ('+('«Pallati 176»' if i=='jovanbregu' else '«Zonja nga qyteti»')+'). Prima di promuoverlo controlla di poterlo usare.'
    L.append(dict(data=data,tipo=t,titolo=D[0],nota=nota,stato=s,ver=ver,ora=ORA,rif=[F(f,l,f'riferimento {n+1}') for n,(f,l) in enumerate(r)],prompt=p,
      img=[F(f'media/{i}-2.jpg','Scheda' if A else 'Scheda (dopo il poster)','scheda'),F(f'media/{i}-storia.jpg','Storia','storia')],
      cap=d.didascalia(t,i),extra=[['Testo alternativo'+(' del poster' if A else ''),d.alt(t,i)]]+([['Testo alternativo della scheda',f'{D[0]}, pilot i lojës Xhiro Kart, në kartin e vet. Poshtë shkruhet kush është dhe superfuqia «{D[3]}».']] if A else [])))
# i meme: da soli nei giorni vuoti, alle 12:30 dove c'e' gia' un post
import meme_testi as mt
from PIL import Image
G={p['data']:p for p in L}
for data,(f,tit,cap,alt) in mt.M.items():
    o=os.path.join(Q,'../../meme',f+'.png')
    if os.path.exists(o): Image.open(o).convert('RGB').save(os.path.join(B,'media/meme-'+f[3:]+'.jpg'),quality=92,subsampling=0)
    v=dict(tipo='Meme',titolo=tit,img=[F('media/meme-'+f[3:]+'.jpg','Immagine pronta','meme')],cap=cap+mt.T,extra=[['Testo alternativo',alt]])
    if data in G: G[data]['anche']=dict(v,k=data+'-meme',ora='12:30',nota='Esce a pranzo, prima del post della sera. È già pronto: salva l\'immagine e copia il testo.')
    else: add(data,'Meme',tit,'È già pronto: salva l\'immagine e copia il testo. Condividilo anche nella storia.',**{k:v[k] for k in('img','cap','extra')})
L.sort(key=lambda p:p['data'])
R=[]
for i,n in sorted(d.NUM.items(),key=lambda x:x[1]):
    p,r=d.prompt_scelta(i);R.append(dict(id=i,file=n+'.png',titolo=d.P[i][0],mini=f'rif/{n}.jpg',prompt=p,rif=[F(f,l,f'riferimento {k+1}') for k,(f,l) in enumerate(r)]))
h=open(os.path.join(Q,'modello.html'),encoding='utf8').read()
js=lambda x:json.dumps(x,ensure_ascii=False).replace('<','\\u003c')
h=h.replace('/*POST*/',js(L)).replace('/*RITR*/',js(R));open(os.path.join(B,'index.html'),'w',encoding='utf8').write(h)
for p in L+R:
    for f in p.get('img',[])+p.get('anche',{}).get('img',[])+p['rif']: assert os.path.exists(os.path.join(B,f['f'])),f
# kit: una cartella per poster e una per ritratto
K='/tmp/claude-0/s/671134871394/scratchpad/kit-poster-xhiro-kart';shutil.rmtree(K,ignore_errors=True)
for p in L:
    if not p['prompt']: continue
    D=f"{K}/poster/{p['data']} {p['titolo']}";os.makedirs(D)
    open(D+'/prompt.txt','w',encoding='utf8').write(p['prompt']);open(D+'/didascalia.txt','w',encoding='utf8').write(p['cap'])
    for k,f in enumerate(p['rif']): shutil.copy(os.path.join(B,f['f']),f"{D}/{k+1}-{os.path.basename(f['f'])}")
for p in R:
    D=f"{K}/ritratti-gioco/{p['file'][:-4]}";os.makedirs(D);open(D+'/prompt.txt','w',encoding='utf8').write(p['prompt'])
    for k,f in enumerate(p['rif']): shutil.copy(os.path.join(B,f['f']),f"{D}/{k+1}-{os.path.basename(f['f'])}")
shutil.make_archive(K,'zip',K);print(len(L),'uscite',len(R),'ritratti',os.path.getsize(K+'.zip')>>20,'MiB')
