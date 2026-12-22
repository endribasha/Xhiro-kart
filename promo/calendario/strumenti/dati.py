"""Dati del calendario Instagram di Xhiro Kart: piloti, citta, oggetti, date, prompt."""
import re, os
QUI = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(QUI, '..', '..', 'poster', 'kit-tutti-i-personaggi')

# id: nome, chi (riga sotto il nome), bio, super, descr super, citta di sfondo, domanda storia, hashtag, colori, nota/da verificare
P = {
'kulshedra': ("Kuçedra","Përbindëshi i përrallave","Dragua me shumë koka i përrallave shqiptare. Sjell stuhi dhe thatësirë, dhe vetëm Drangue ia del ta mundë.","Zjarr!","Tre koka nxjerrin zjarr mbi ata që janë përpara.","berat","Kush e mund Kuçedrën?","mitologjishqiptare",("#1f6b3a","#ff8a3d")),
'drangue': ("Drangue","Heroi me krahë","Heroi i legjendave shqiptare, i lindur me krahë. Lufton Kuçedrën me rrufe për të mbrojtur njerëzit.","Rrufeja!","Godet me rrufe deri në tre karte përpara tij.","pogradec","Drangue apo Kuçedra?","mitologjishqiptare",("#2456b8","#ffc93c")),
'zana': ("Zana","Zana e malit","Zana e bjeshkëve në këngët e kreshnikëve. Jeton në male, pranë burimeve, dhe u jep forcë trimave.","Fluturim!","Fluturon për 3 sekonda mbi pengesa dhe kurthe.","theth","A i beson zanat e malit?","mitologjishqiptare",("#3a8f55","#f2b8e0")),
'boletini': ("Isa Boletini","Trimi nga Boletini","Luftëtar nga Kosova (1864–1916), një nga prijësit e kryengritjeve shqiptare të viteve 1910–1912.","Pushka!","Tre të shtëna në vijë të drejtë: kartet e para që gjejnë, rrotullohen.","prizren","Kush i shpëton Isës?","kosova",("#7a2a1e","#f4e3c2")),
'skenderbeu': ("Skënderbeu","Heroi kombëtar","Gjergj Kastrioti (1405–1468). Më 1444 mblodhi princat shqiptarë në Lezhë dhe mbrojti Krujën për 25 vjet.","Sulmi!","I pathyeshëm dhe shumë i shpejtë për 3 sekonda: rrëzon këdo që prek.","kruje","Kush e mund Skënderbeun?","skenderbeu",("#b3141a","#ffc93c")),
'mamica': ("Mamica","Motra e Skënderbeut","Mamica Kastrioti, motra e vogël e Skënderbeut. Në shekullin XV u martua me Muzakë Topinë, princ shqiptar.","Shpata!","Një rrotullim shpate: godet kë është anash ose menjëherë pas saj.","kruje","Mamica apo Skënderbeu?","skenderbeu",("#a3121b","#e8c56a")),
'alipasha': ("Ali Pashë","Luani i Janinës","Ali Pashë Tepelena, sundimtari i fuqishëm i Janinës në fund të shekullit XVIII dhe në fillim të shekullit XIX.","Ulërima e luanit!","I bën të rrëshqasin të gjithë ata që i rrinë afër.","gjirokaster","Kush guxon t'i afrohet luanit?","historiashqiptare",("#8a1420","#e8b23a")),
'genti': ("Genti","Mbreti ilir","Mbreti i fundit i njohur i ilirëve, me kryeqytet Shkodrën (shekulli II para Krishtit). Sipas Plinit, bima gencianë e ka marrë emrin prej tij.","Shiu i gencianës!","Lë pas vetes një varg ilaçesh gjenciane.","shkoder","E dije se nga e ka emrin genciana?","iliret",("#5a2f8f","#ffc93c")),
'qemali': ("Ismail Qemali","Burrështeti i Vlorës","Më 28 Nëntor 1912 shpalli në Vlorë pavarësinë e Shqipërisë dhe drejtoi qeverinë e parë.","Pavarësia!","Çlirohet nga çdo efekt dhe niset me turbo; flamuri largon kë i rri ngjitur.","vlore","Kush e ndal Ismail Qemalin?","vlora",("#23232b","#e41e20")),
'jovanbregu': ("Jovan Bregu","Shpirti i «Pallatit 176»","Personazhi i komedisë «Pallati 176»: ka gjithmonë një batutë gati, edhe në garë.","Pallati 176!","Tregon një shaka: kush i rri afër shpërthen së qeshuri dhe rrëshqet për 2 sekonda.","tirana","Cila është batuta jote e preferuar?","humorshqip",("#b9571f","#ffe2ad")),
'ollga': ("Teto Ollga","Zonja nga qyteti","Personazhi i filmit «Zonja nga qyteti» (1976): zonja që shkon të jetojë në fshat dhe në fund i bën të gjithë për vete.","Zonja nga qyteti!","Turbo i gjatë dhe një mburojë: goditja e parë nuk e ndal.","pogradec","Kush e ka një Teto Ollgë në shtëpi?","filmshqiptar",("#7a1f2b","#f1dcae")),
'bukura': ("E Bukura e Dheut","Mbretëresha e përrallave","Figura më e bukur e përrallave shqiptare. Ka fuqi magjike dhe jeton në botën nën tokë.","Magjia e Dheut!","Fluturon për 3 sekonda dhe verbon kë i rri afër.","berat","Cila ishte përralla jote e preferuar?","perralla",("#1f6b34","#e8c56a")),
'babatomor': ("Baba Tomor","Plaku i malit","Shpirti i malit të Tomorrit, pranë Beratit. Gojëdhëna e tregon si plak me mjekër të bardhë, me shqiponjat rreth tij.","Orteku!","Një top bore gjigant rrokulliset mbrapa mbi ndjekësit.","berat","Je ngjitur ndonjëherë në Tomorr?","tomorri",("#4d6277","#dff1fb")),
'kostandini': ("Kostandini","Ai që mbajti besën","Vëllai i baladës «Kostandini dhe Doruntina». I dha nënës besën se do t'ia sillte motrën në shtëpi, dhe e mbajti edhe pas vdekjes.","Besa!","Fantazmë për 4 sekonda: kalon nëpër karte dhe kurthe, pastaj turbo.","gjirokaster","Çfarë është besa për ty?","besa",("#1d2c44","#9fd4ee")),
'teuta': ("Teuta","Mbretëresha ilire","Mbretëresha e ilirëve në shekullin III para Krishtit. Anijet e saj lundronin në Adriatik, dhe ajo i doli përballë edhe Romës.","Abordazh!","I vjedh objektin kartit më të afërt.","durres","Teuta apo Skënderbeu?","iliret",("#1f4f9c","#ffc93c")),
'tereza': ("Nënë Tereza","Nëna e të varfërve","Anjezë Gonxhe Bojaxhiu (1910–1997), shqiptare e lindur në Shkup. Ua kushtoi jetën të varfërve. Çmimi Nobel për Paqen, 1979.","Drita!","Një rreze drite verbon kartet përpara: ngadalësohen për 2 sekonda.","tirana","Çfarë mirësie ke bërë sot?","nenetereza",("#2b6fd6","#ffffff")),
'nora': ("Nora e Kelmendit","Trimëresha e Malësisë","Heroina e një legjende të shekullit XVII. E bukur dhe trime, nuk iu nënshtrua pashait që donte ta merrte me zor.","Bukuria!","Kush i rri afër kthehet ta shohë dhe rrëshqet për 2 sekonda.","theth","Kujt do t'ia kushtoje këtë garë?","malesia",("#8f1420","#ffc9d6")),
'shote': ("Shote Galica","Trimëresha e Drenicës","Qerime Radisheva (1895–1927), luftëtare nga Drenica, krah burrit të saj, Azem Galicës. Heroinë e Popullit.","Kalorësja!","Sulm me galop: turbo, dhe kush preket del nga rruga.","prizren","Kush është gruaja më trime që njeh?","kosova",("#8a6a1f","#ffffff")),
}
COP = {'theth':0,'prizren':0,'shkoder':0,'kruje':0,'tirana':1,'durres':1,'pogradec':1,'berat':1,'vlore':2,'gjirokaster':2,'ksamil':2,'gumenica':2}
KUPA = ["Kupa e Rozafës","Kupa e Shqiponjës","Kupa e Detit"]
# id: nome, "ne ...", tagline, punti, foto, domanda, hashtag, piloti, colore
C = {
'theth': ("Theth","në Theth","Mëngjes vere në Alpe",["Livadhe, maja me borë dhe lumi Shala","Dhi që kalojnë rrugën e dheut","Kërcim përpara ujëvarës së Grunasit","Në xhiron e fundit zbret stuhia"],[0,1,3],"Ke qenë ndonjëherë në Theth?","theth",("zana","nora"),"#2f7a3a",50),
'shkoder': ("Shkodër","në Shkodër","Qyteti buzë liqenit nën borë",["Rrugë këmbësorësh plot biçikleta","Traget në grykën e Kirit","Kërcim nga Ura e Mesit","Akull, burra bore dhe stuhi në fund"],[4,0,1],"Kush është nga Shkodra?","shkoder",("genti","shote"),"#5a5fa8",40),
'kruje': ("Krujë","në Krujë","Kalaja e Skënderbeut në mjegull",["Kthesa malore me gurë që rrokullisen","Pazari i ngushtë, përpjetë","Kalaja nën rrethim","Kërcim nga porta mbi çatitë"],[3,5,1],"Kush e mund Skënderbeun në shtëpinë e tij?","kruja",("skenderbeu","mamica"),"#4d6b5d",12),
'gjirokaster': ("Gjirokastër","në Gjirokastër","Qyteti i gurtë nën shi",["Ngjitje mes kullave të gurta","Galeria e kalasë, mes topave dhe tankeve","Tarraca nën krahun e aeroplanit","Shkallët e pazarit dhe pellgjet"],[4,1,6],"Kush di të vozisë në kalldrëm?","gjirokastra",("alipasha","kostandini"),"#475a6b",32),
'vlore': ("Vlorë","në Vlorë","Nata e 28 Nëntorit",["Fishekzjarre mbi Monumentin","Kërcim nga shëtitorja në plazh","Flamingot e Nartës ngrihen kur kalon","Ura e Zvërnecit pa parmakë"],[0,4,5],"Kush e feston 28 Nëntorin në Vlorë?","vlora",("qemali","teuta"),"#1b2f86",68),
'tirana': ("Tirana","në Tiranë","Kryeqyteti natën",["Bulevardi i ndriçuar","Xhiro në sheshin Skënderbej","Rrugicat e Bllokut dhe trafiku","Kërcim nga Piramida"],[2,3,5],"Më keq trafiku në lojë apo ai i vërtetë?","tirana",("jovanbregu","ollga"),"#1b3a7a",76),
'pogradec': ("Pogradec","në Pogradec","Liqeni i Ohrit në erë",["Erë me shtëllunga: shiko gjethet","Porti i peshkatarëve","Tre kërcime mbi kanalet e Drilonit","Në fund mjellmat ngrihen fluturim"],[1,5,3],"Koran apo kafe buzë liqenit?","pogradec",("ollga","drangue"),"#1f6f8f",62),
'berat': ("Berat","në Berat","Qyteti i një mbi një dritareve",["Buzë lumit, pastaj lart në kala","Kërcim nga muret","Rrugicë mes shtëpive të bardha","Tomorri të shikon gjithë garën"],[0,6,1],"Sa dritare ka Berati?","berat",("bukura","babatomor"),"#a8541f",72),
'durres': ("Durrës","në Durrës","Deti në perëndim",["Shëtitorja e Vollgës","Xhiro në amfiteatrin romak","Kërcim nga kodra","Shkurtore në rërë"],[6,2,5],"Durrësi: në perëndim apo në mëngjes?","durres",("teuta","genti"),"#b5432a",46),
'ksamil': ("Ksamil","në Ksamil","Mesditë gushti në detin e kaltër",["Shëtitore me bare dhe çadra","Karroca misri që kalojnë rrugën","Tre kërcime nga një ishull te tjetri","Në xhiron e fundit, perëndimi"],[2,0,3],"Me kë do të shkosh në Ksamil?","ksamil",("kulshedra","zana"),"#0f86a8",42),
'gumenica': ("Gumenica","në Gumenicë","Shirok dhe festë në Çamëri",["Fshati i gurtë me valle çame","Shëtitorja dhe gadishulli i Drepanos","Rërë në rrugë dhe kërcim nga duna","Xhiro rreth farit"],[3,0,6],"Kush di të kërcejë vallen çame?","cameria",("alipasha","bukura"),"#a8701f",66),
'prizren': ("Prizren","në Prizren","Mbrëmje vjeshte mbi Lumbardh",["Sheshi Shadërvan","Ura e ngushtë e gurit","Xhamia e Sinan Pashës","Ngjitje në kala, zbritje me kthesa"],[0,3,2],"Kush është nga Prizreni?","prizren",("shote","boletini"),"#a8431f",22),
'beratnata': ("Berati në mesnatë","në Berat, në mesnatë","Hënë e plotë mbi një mijë e një dritare",["Hënë e plotë mbi kala","Mjegull mbi lumë","Dritaret ndizen kur kalon ti","Në xhiron e fundit hëna bëhet e gjelbër"],[6,3,4],"Kush guxon të garojë në mesnatë?","berat",("kostandini","bukura"),"#1c2450",14),
'pogradecstuhi': ("Pogradeci në stuhi","në Pogradec, në stuhi","Sfida e Kuçedrës",["Kuçedra garon gjithmonë me ty","Dallgë mbi breg, flakë mbi rrugë","Erë me shtëllunga","Në xhiron e fundit furtuna forcohet"],[5,1,3],"Kush e mund Kuçedrën në stuhi?","pogradec",("kulshedra","drangue"),"#3a2f4a",58),
}
# id: nome, file, riga breve, cosa fa, consiglio, nella vita, domanda, colori, pilota, hashtag
O = {
'qeleshe': ("Qeleshja","qeleshe","Kutia e surprizave","Kalo mbi një qeleshe në rrugë dhe merr një objekt të rastësishëm.","Sa më mbrapa je, aq më të forta janë objektet që gjen.","Qeleshja, ose plisi, është kapela e bardhë prej leshi e veshjes tradicionale shqiptare.","Çfarë objekti do ta gjesh i pari?",("#b3141a","#e8353b"),"drangue","veshjakombetare"),
'byrek': ("Byreku","byrek","Karburanti i superfuqisë","Mblidh 10 byrekë dhe superfuqia jote është gati.","Mos e përdor menjëherë: ruaje për xhiron e fundit.","Me spinaq, me gjizë apo me mish: çdo shtëpi ka recetën e vet.","Me spinaq, me gjizë apo me mish?",("#c4571a","#f08a2c"),"kulshedra","byrek"),
'topa': ("Topa e borës","snow","Vetëm në Shkodër","Top bore përpara: ngrin për një çast kë godet.","Ka vetëm në pistën e Shkodrës. Hidhe në rrugë të drejtë.","Në lojë Shkodra është nën borë, me burra bore dhe akull në rrugë.","Kush bën luftën e parë me topa bore?",("#2b6cb0","#6cb4ee"),"babatomor","shkoder"),
'shqiponja': ("Shqiponja","eagle","Nuk harron askënd","Ndjek kë është përpara teje, derisa ta kapë.","Mburoja jote: hudhra ose opinga.","Shqiponja dykrenare është në flamurin tonë.","Kë do të ndiqje i pari?",("#8f1014","#d42a2a"),"skenderbeu","shqiponja"),
'vaj': ("Vaj ulliri","oil","Rrëshqitje e garantuar","Lë një pellg vaji pas teje: kush kalon sipër, rrotullohet.","Lëre në dalje të kthesës, ku nuk duket.","Vaji i ullirit nuk mungon në asnjë kuzhinë shqiptare.","Kujt ia lë vajin në rrugë?",("#5f7a17","#a3bf33"),"teuta","ulliri"),
'syri': ("Syri i keq","syri","Gjen gjithmonë të parin","Fluturon drejt te i pari, kudo që të jesh.","E gjen kur je i katërti ose më mbrapa. Kush ka hudhër, ta kthen!","«Mos ma merr mësysh!» Prandaj syri blu varet në shtëpi dhe në makinë.","Kush të ka marrë mësysh sot?",("#16357f","#2f78d6"),"genti","syriikeq"),
'furgoni': ("Furgoni","van","Hip, ka vend!","Hip në furgon: të çon përpara vetë për 3 sekonda, i pathyeshëm.","E gjen kur je i katërti ose më mbrapa. Nuk ka frikë as nga bari.","Furgoni i vërtetë niset kur mbushet. Ky niset menjëherë!","Sa veta hynin në furgon?",("#1d5fa8","#3fa7ff"),"jovanbregu","furgon"),
'hudhra': ("Hudhra","doll","Mburoja e gjyshes","Të mbron nga një goditje dhe ia kthen syrin e keq dërguesit.","Mbaje kur je i pari: aty të duhet më shumë.","Në besimet popullore, hudhra e largon syrin e keq.","A ka hudhër te dera e gjyshes?",("#6b3a78","#b07ac0"),"nora","tradita"),
'pika': ("Pika e zezë","drop","Të raftë pika!","Një pikë e zezë bie mbi kë është përpara teje.","Prit: përdore pak para kthesës.","E kanë thënë të gjitha gjyshet, të paktën një herë.","Kush ta thoshte më shpesh?",("#2a2a33","#5b5b70"),"kostandini","humorshqip"),
'shalqiri': ("Shalqiri","melon","Rrokulliset dhe s'ndalet","Rrokulliset përpara dhe kërcen në anë: kush e merr, rrotullohet.","Në rrugë të ngushta kërcen më shumë.","Vera shqiptare pa shalqi? S'është verë!","E ha me djathë?",("#1f7a34","#54b84a"),"ollga","vera"),
'kafe': ("Kafe turke","kafe","Tre gota, tre turbo","Tre turbo: prek OBJEKT për secilin.","Një në dalje të kthesës, një në rrugë të drejtë, një për fund.","Kafeja piqet në xhezve dhe pihet avash. Në garë, aspak avash!","Pa sheqer, e mesme apo e ëmbël?",("#6b3a1c","#b8733a"),"qemali","kafe"),
'opinga': ("Opinga","shoe","Shqelm nga pas","Opinga pas teje largon me shqelm objektin e parë që të vjen nga pas.","Zgjat 14 sekonda: merre kur ke ndjekës afër.","Opinga është këpuca tradicionale prej lëkure e veshjes popullore.","Kujt do t'i jepje një shqelm me opingë?",("#7a3c1a","#c9793c"),"boletini","veshjakombetare"),
'bunker': ("Bunkeri","bunker","Rruga mbyllet këtu","Një bunker betoni del pas teje dhe i bllokon rrugën ndjekësit.","Lëre në rrugicat e ngushta: s'ka nga të kalojnë.","Mijëra bunkerë u ndërtuan në Shqipëri gjatë komunizmit. Shumë janë ende aty.","Ka një bunker afër shtëpisë tënde?",("#4f5a3a","#8f9a68"),"mamica","bunker"),
}

# ---------- date (45 giorni, dal 7 gennaio al 20 febbraio 2027) ----------
D = {}
def met(tipo, coppie):
    for d, i in coppie: D[d] = (tipo, i)
g = lambda n: f'2027-01-{n:02d}'; f = lambda n: f'2027-02-{n:02d}'
met('Pilota', [(g(7),'kulshedra'),(g(10),'drangue'),(g(11),'zana'),(g(14),'boletini'),(g(17),'skenderbeu'),(g(18),'mamica'),(g(21),'alipasha'),(g(24),'genti'),(g(25),'qemali'),(g(28),'jovanbregu'),(g(31),'ollga'),(f(1),'bukura'),(f(4),'babatomor'),(f(7),'kostandini'),(f(8),'teuta'),(f(11),'tereza'),(f(14),'nora'),(f(15),'shote')])
met('Città', [(g(9),'theth'),(g(13),'shkoder'),(g(16),'kruje'),(g(20),'gjirokaster'),(g(23),'vlore'),(g(27),'tirana'),(g(30),'pogradec'),(f(3),'berat'),(f(6),'durres'),(f(10),'ksamil'),(f(13),'gumenica'),(f(17),'prizren')])
met('Oggetto', [(g(8),'qeleshe'),(g(12),'byrek'),(g(15),'topa'),(g(19),'shqiponja'),(g(22),'vaj'),(g(26),'syri'),(g(29),'furgoni'),(f(2),'hudhra'),(f(5),'pika'),(f(9),'shalqiri'),(f(12),'kafe'),(f(16),'opinga'),(f(18),'bunker')])
met('Città', [(f(19),'beratnata'),(f(20),'pogradecstuhi')])

# ---------- prompt per ChatGPT (inglese) ----------
DES = {}; NUM = {}
_t = open(os.path.join(KIT, 'PERSONAGGI.txt'), encoding='utf8').read()
_nn = sorted(x[:-4] for x in os.listdir(os.path.join(KIT, 'personaggi')) if '3-lati' not in x)
_blocchi = re.split(r'\n(?=\d\d [A-ZËÇ])', _t)
for x in _nn:
    n, i = x.split('-'); NUM[i] = x
    b = next(b for b in _blocchi if b.startswith(n + ' ')); DES[i] = b.split('\n')[1].strip()
LUOGO = {
'theth':"the Albanian Alps in Theth on a bright summer morning: jagged grey peaks with snow, green meadows, a tall waterfall and an old stone tower house",
'shkoder':"Shkodër in winter: Rozafa castle on its snowy hill, the lake and the Alps far away, soft pink winter light, snowflakes in the air",
'kruje':"Krujë: Skanderbeg's castle with its stone tower on the cliff, the old bazaar with wooden shops, steep green mountains with drifting morning fog and golden light breaking through",
'gjirokaster':"Gjirokastër: tall stone tower houses with grey slate roofs and warm lit windows, the big castle with its clock tower on the hill, dramatic clouds after the rain",
'vlore':"Vlorë at night on 28 November: the bronze Independence Monument, palm trees, the bay, colorful fireworks filling the sky",
'tirana':"Tirana at night: the Et'hem Bey Mosque, the tall stone Clock Tower, the Skanderbeg equestrian statue, the Pyramid with colored lights, Dajti mountain behind",
'pogradec':"the shore of Lake Ohrid in Pogradec at sunset: calm lake far behind, mountains, willow trees bending in the wind, warm promenade lamps",
'berat':"Berat: white Ottoman houses with many windows climbing the hill, the castle on top, the old stone bridge, golden sunset light",
'durres':"Durrës at sunset: the Venetian Tower, the Roman amphitheatre walls, tall palm trees, the seafront and an orange and purple sky",
'ksamil':"Ksamil on a bright August day: turquoise sea with small green islands in the distance, white sand, straw umbrellas, olive trees",
'gumenica':"a stone village on the Ionian coast in Çamëria: old stone houses, olive trees, a red and white lighthouse, warm golden hazy air",
'prizren':"Prizren in autumn: the Sinan Pasha Mosque with its tall minaret, the old stone bridge, the fortress on the hill, orange trees and a pink evening sky",
'beratnata':"Berat at midnight: huge full moon, white Ottoman houses with a thousand warm lit windows on the hill, the castle on top, the old stone bridge, thin fog over the river in the distance",
'pogradecstuhi':"the shore of Lake Ohrid in Pogradec during a dramatic storm at dusk: dark clouds with orange light at the horizon, high waves far away on the lake, willow trees bending in the wind, mountains behind"}
STRADA = {'theth':"dry gravel and grass, with small stones and a little dust",'shkoder':"packed snow with sparkling powder",'ksamil':"dry pale stone tiles with a little sand",'gumenica':"dry dusty stone with a little golden sand"}
SP = {
'kulshedra':"KUÇEDRA races at full speed, her three heads roaring playfully and breathing three spiraling streams of bright orange fire forward and to the sides, lighting up the whole street",
'drangue':"DRANGUE has just jumped off a ramp, small white wings wide open, one fist raised while golden lightning from his little storm cloud strikes the road beside him",
'zana':"ZANA flies one meter above the road in her leafy kart, surrounded by a spiral of glowing petals, butterflies and green light, smiling calmly",
'boletini':"ISA BOLETINI leans forward with a fierce proud look while three bright golden streaks of light shoot straight ahead from the brass pipes of his kart (streaks of light, no weapon visible)",
'skenderbeu':"SKËNDERBEU charges straight at the camera like a comet, wrapped in a red and golden shield of energy shaped like a double-headed eagle with open wings",
'mamica':"MAMICA drifts sideways in a tight curve while a glowing golden ring of light, the trail of her sword emblem, spins all around her kart",
'alipasha':"ALI PASHË speeds ahead while a huge translucent golden lion made of light roars out from the lion head of his kart, the shockwave bending the flags around",
'genti':"GENTI laughs and looks back over his shoulder while a fan of glowing blue and violet potion bottles and gentian flowers flies out behind his golden kart",
'qemali':"ISMAIL QEMALI drives his vintage kart with calm dignity, the big red flag with the black double-headed eagle waving wide behind him, a burst of red and golden light pushing him forward",
'jovanbregu':"JOVAN BREGU laughs out loud in his little house-kart, one hand on the wheel and the other telling a story, colorful laughing masks made of light and confetti bouncing around him",
'ollga':"TETO OLLGA speeds in her sofa-kart, chin up and very elegant, protected by a round translucent golden shield, turbo flames behind her",
'bukura':"E BUKURA E DHEUT is lifted slightly above the ground by a swirling vortex of glowing green and golden leaves, one hand raised casting her spell",
'babatomor':"BABA TOMOR slides majestically on his stone-and-ice sled, calm and powerful, while a giant glowing snowball rolls away behind him and his golden eagle spreads its wings on his shoulder",
'kostandini':"KOSTANDINI gallops on his night-blue horse-kart, half transparent and glowing pale blue like a ghost, leaving a long trail of blue mist and light",
'teuta':"TEUTA steers her ship-kart with a brave smile, the striped sail full of wind, a glowing golden rope hook of light flying toward the camera",
'tereza':"NËNË TEREZA drives gently with a warm smile while a wide beam of soft golden-white light opens from her white kart and lights the whole square; peaceful, respectful, full of hope",
'nora':"NORA E KELMENDIT races with a brave smile, a storm of red and white rose petals and soft pink light swirling around her wooden kart",
'shote':"SHOTE GALICA gallops ahead on her white horse-kart, hair in the wind, a glowing golden horse made of light running beside her"}
SC = {
'theth':"race side by side out of a jump, both slightly in the air, a few curious goats watching from behind a wooden fence",
'shkoder':"drift through a snowy curve below the castle, a cheerful snowman standing safely behind the barrier",
'kruje':"race wheel to wheel through the castle gate, brother and sister smiling at each other with friendly rivalry",
'gjirokaster':"race down the cobbled bazaar street between the tower houses, golden lion light against pale blue ghost light",
'vlore':"race side by side under the fireworks in front of the Independence Monument",
'tirana':"race around Skanderbeg Square, he is laughing and she looks at him with a raised eyebrow",
'pogradec':"race along the lake promenade, she is ahead and very proud, he follows with small lightning sparks",
'berat':"race up the cobbled street toward the castle, green magic leaves on one side and sparkling snow dust on the other",
'durres':"race along the seafront avenue between the palm trees, two Illyrian rulers side by side",
'ksamil':"jump over a wooden ramp near the beach, a friendly dragon and a mountain fairy both laughing",
'gumenica':"race through the stone village during a feast, villagers in traditional costumes dancing in a line in the background",
'prizren':"race over the square near the old stone bridge, proud and determined, wheel to wheel",
'beratnata':"race down the cobbled street in the moonlight, pale blue ghost light against green and golden magic leaves",
'pogradecstuhi':"fight the final duel on the lake promenade, orange dragon fire against golden lightning"}
OG = {
'qeleshe':("a giant glowing white felt qeleshe cap floats in the center of the road like a magic surprise box, golden light and question-like sparkles bursting from it","drives toward it reaching out one hand"),
'byrek':("ten golden crispy triangular byrek slices float in a spiral around the kart, glowing like precious coins, flakes and warm steam in the air","drives through them with a huge happy smile, power building up in golden light"),
'topa':("a big sparkling snowball flies toward the camera, leaving a trail of ice crystals","has just thrown it, laughing kindly"),
'shqiponja':("a majestic dark eagle with wide wings flies low over the road toward the camera, wings lit by golden light","follows behind the eagle pointing forward"),
'vaj':("a shiny golden puddle of olive oil spreads on the road next to a green olive oil bottle, reflecting the lamps, with a few olives and leaves around","drives away from it looking back with a clever smile, while another empty kart track curves around the puddle"),
'syri':("a big glowing blue evil-eye amulet, round, with dark blue, white and light blue circles, flies like a comet through the sky","launches it with one arm forward, blue light on the face"),
'furgoni':("a big white old minibus with a red and blue stripe and colorful suitcases on the roof rushes ahead like a rocket, turbo flames behind it, an open side door","leans out of the window of the minibus waving and laughing"),
'hudhra':("a giant glowing garlic bulb forms a round translucent golden shield around the kart, a blue evil-eye amulet bounces off the shield with a flash","smiles safely inside the shield"),
'pika':("a giant shiny black drop hangs in the night sky above the road, about to fall, with a soft violet glow around it","looks up at it with wide eyes, comic and friendly"),
'shalqiri':("a giant striped watermelon rolls fast down the street toward the camera, bouncing, with small pieces of red pulp and black seeds flying","drives behind it laughing"),
'kafe':("three small steaming cups of Turkish coffee and a copper xhezve float around the kart, the steam turning into three golden turbo trails","speeds ahead with bright wide-awake eyes"),
'opinga':("a giant traditional Albanian leather opinga shoe with a curled toe and a black pompon kicks a flying watermelon far away in a burst of stars","looks back over the shoulder and smiles proudly"),
'bunker':("a grey dome-shaped concrete bunker with narrow slits pops up from the road with dust and small stones, blocking the whole street","drives away in front of it with a victorious smile")}
RIF_OGG = {'syri':'berat','pika':'gjirokaster','topa':'shkoder','byrek':'berat','qeleshe':'kruje','shqiponja':'kruje','vaj':'durres','furgoni':'tirana','hudhra':'theth','shalqiri':'pogradec','kafe':'vlore','opinga':'prizren','bunker':'gjirokaster'}
STILE = {'theth':4,'shkoder':4,'kruje':5,'gjirokaster':2,'vlore':5,'tirana':1,'pogradec':4,'berat':2,'durres':4,'ksamil':4,'gumenica':4,'prizren':1,'beratnata':2,'pogradecstuhi':4}

# Teto Ollga: nuovo aspetto scelto da Endri il 22/12 (bigodini). I riferimenti sono le sue illustrazioni, non il 3D (vedi riferimenti.py)
DES['ollga'] = "TETO OLLGA: a proud, slightly snobbish city lady in her sixties with short grey-brown hair in dark metal hair curlers, black-framed glasses low on her nose and a dark brown dress with small red and orange flowers and a white collar, driving a cream, gold and dark red go-kart like an old-fashioned sofa with red-and-cream striped cushions and embroidered roses."
SECONDA = {'ollga': ', ritratto'}  # etichetta della seconda immagine, dove non è la vista da 3 lati

def prompt(tipo, i):
    """restituisce (testo, riferimenti[(file, etichetta)])"""
    if tipo == 'Pilota': pil, citta = [i], P[i][5]
    elif tipo == 'Città': pil, citta = list(C[i][7]), i
    else: pil, citta = [O[i][8]], RIF_OGG[i]
    rif = []; righe = []; n = 0
    for x in pil:
        nome = P[x][0]; rif.append((f'rif/{NUM[x]}.jpg', nome + ', davanti')); n += 1; a = n
        if tipo != 'Oggetto': rif.append((f'rif/{NUM[x]}-3-lati.jpg', nome + SECONDA.get(x, ', 3 lati'))); n += 1; q = f'images {a} and {n}'
        else: q = f'image {a}'
        nm, de = DES[x].split(': ', 1); righe.append(f'- {nm} ({q}): {de}')
    if tipo == 'Oggetto': rif.append((f'rif/oggetto-{i}.jpg', O[i][0])); n += 1; righe.append(f'- THE OBJECT (image {n}): keep its shape and colors, but make it richer, more detailed and realistic in the same film style.')
    rif.append((f'rif/citta-{citta}.jpg', C[citta][0] + ', luogo')); n += 1; lu = n
    rif.append((f'rif/stile-{STILE[citta]}.jpg', 'Stile')); n += 1; st = n
    nomi = [DES[x].split(':')[0] for x in pil]
    if tipo == 'Pilota': sc = SP[i] + '. The kart comes toward the camera, alone in the foreground, big and clear; two or three other karts are small and blurred far behind.'
    elif tipo == 'Città': sc = f'{nomi[0]} and {nomi[1]} {SC[i]}. Their karts are big in the foreground, coming toward the camera.'
    else: sc = OG[i][0] + f'. It is the hero of the image, large and in the center. {nomi[0]} {OG[i][1]}.'
    t = f"""Create a vertical 9:16 movie poster image, in the same style, quality and color richness as image {st} (image {st} is only a style reference: do not copy its characters, place or composition).

Use the other uploaded images as exact references. Keep every character, face, outfit and kart exactly as in the references, same proportions and colors:
{chr(10).join(righe)}

Scene: {sc} Wheels spinning with motion blur. Under the karts: {STRADA.get(citta, 'dry reflective stone tiles with sparks and a little dust')}. The road is dry: no water, no splashes, no puddles of water.

Background: {LUOGO[citta]}. Image {lu} is a painting of this place: use it for the buildings and the landscape, not for the drawing style. A cheering crowd behind barriers on both sides, arms raised, clapping, waving red Albanian flags and scarves. Nobody is holding a phone. No drones in the sky.

Camera: low dynamic angle, 24mm lens, main subject large in the lower half of the frame.
Light: rich cinematic light, warm glow, rim light on the characters, light haze.
Style: high-end 3D animated movie still (Pixar-like), vibrant, high detail, epic and joyful, family friendly.
Composition: keep faces, karts and the main object inside the central 4:5 area, so the image can also be cropped for the feed; leave the top fifth as calm sky.
Do NOT add any text, letters, numbers, logos or watermarks."""
    if 'tereza' in pil: t += '\nShow Nënë Tereza with dignity and respect: no falls, no jokes.'
    if 'babatomor' in pil: t += '\nBaba Tomor is a respected sacred figure: calm and majestic, never funny.'
    return t, rif

# ---------- didascalie (albanese) ----------
def didascalia(tipo, i):
    if tipo == 'Pilota':
        p = P[i]; fuqi = f"Superfuqia: «{p[3]}» {p[4]}"
        pag = {'skenderbeu':"\nE sfidon falas në Krujë, pasi fiton Kupën e Rozafës.",'teuta':"\nE sfidon falas në Durrës, pasi fiton Kupën e Shqiponjës.",'qemali':"\nE sfidon falas në Vlorë, pasi fiton Kupën e Detit."}.get(i,'')
        return f"Njihuni me pilotin: {p[0]}.\n\n{p[2]}\n\n{fuqi}{pag}\n\n{p[6]} Shkruaje 👇\nLuaj falas, link në bio.\n\n#xhirokart #shqiperia #{p[7]}"
    if tipo == 'Città':
        c = C[i]; boss = {'kruje':"\nFito kupën dhe këtu të pret Skënderbeu.",'durres':"\nFito kupën dhe këtu të pret Teuta.",'vlore':"\nFito kupën dhe këtu të pret Ismail Qemali."}.get(i,'')
        return f"Sot garojmë {c[1]}. {c[2]}.\n\n" + '\n'.join('🏁 '+x for x in c[3]) + f"\n\n{KUPA[COP[i]] + '.' if i in COP else 'Pistë e re, e hapur për të gjithë!'}{boss}\n\n{c[5]} Shkruaje 👇\nLuaj falas, link në bio.\n\n#xhirokart #shqiperia #{c[6]}".replace('#shqiperia #prizren','#kosova #prizren')
    o = O[i]
    return f"{o[0]}: {o[2][0].lower()+o[2][1:]}.\n\n{o[3]}\n\n💡 {o[4]}\n\n{o[5]}\n\n{o[6]} 👇\nLuaj falas, link në bio.\n\n#xhirokart #lojeshqip #{o[9]}"
def alt(tipo, i):
    if tipo == 'Pilota': return f"{P[i][0]}, pilot i lojës Xhiro Kart, në kartin e vet. Në sfond, {C[P[i][5]][0]}. Slajdi i dytë tregon kush është dhe superfuqinë «{P[i][3]}»."
    if tipo == 'Città': a, b = C[i][7]; return f"Pista e lojës Xhiro Kart {C[i][1]}: qyteti i vizatuar, me kartet e {'dy pilotëve'}: {P[a][0]} dhe {P[b][0]}. Slajdi i dytë tregon tri pamje nga loja."
    return f"{O[i][0]}, objekt i lojës Xhiro Kart, i madh në qendër. Slajdi i dytë shpjegon çfarë bën në garë."


# --- Ritratti illustrati per la scelta del pilota nel gioco (18 immagini quadrate, stesso taglio)
ARIA={'kulshedra':'fierce and playful, small flames between her teeth','drangue':'brave smile, little lightning sparks around him','zana':'calm and magical, soft glowing light around her','boletini':'proud and steady look, chin up','skenderbeu':'heroic and determined, looking straight ahead','mamica':'confident smile, one eyebrow slightly raised','alipasha':'sly, proud smile','genti':'warm, cheerful laugh','qemali':'wise, proud smile','jovanbregu':'telling a joke, laughing with bright eyes','ollga':'elegant and a little snobbish, one eyebrow raised','bukura':'magical, serene smile, tiny golden leaves floating around her','babatomor':'calm, wise and dignified, light snowflakes around him','kostandini':'mysterious and loyal, pale blue ghost light','teuta':'fearless queen, wind in her hair','tereza':'gentle, kind and dignified smile, soft warm light','nora':'brave smile, head held high','shote':'determined and brave look'}
# sfondi diversi dal rosso: troppi piloti rossi si confonderebbero nella griglia
SFONDO={'mamica':'warm golden yellow (#d9952b)','ollga':'turquoise (#1f8a8c)','nora':'sky blue (#3f86c9)','tereza':'soft royal blue (#2b62c4)','shote':'olive gold (#8a6b1a)','drangue':'electric blue (#2350b0)'}
def prompt_scelta(i):
    a=SFONDO.get(i,P[i][8][0])
    t=f"""Create a square 1:1 character portrait for the driver selection screen of a kart racing game, in the same style, quality and color richness as image 3 (image 3 is only a style reference: do not copy its characters, place or composition).

Use images 1 and 2 as exact references for the character: same face, hair, hat, outfit and colors.
Character: {DES[i].split(', driving')[0].rstrip('.')}.{' Always shown with respect.' if i=='tereza' else ''}

Show only the head, shoulders and upper chest. No kart, no steering wheel, no hands in front of the face.
Expression: {ARIA[i]}.
Pose: body turned slightly to the left, face toward the camera.
Framing, the same for all 18 portraits: head centered, eyes a little above the middle of the image, the head with its hat fills about 65% of the height, nothing important cut off, small margin on top.
Background: simple soft sunburst rays in {a}, a bit lighter behind the head, no landscape, no objects, no frame.
Light: rich cinematic light from the upper left, warm rim light on hair and shoulders, bright eyes.
Style: high-end 3D animated movie still (Pixar-like), vibrant, high detail, clean silhouette that stays readable at 90 pixels, family friendly.
Do NOT add any text, letters, numbers, logos, borders or watermarks."""
    n=NUM[i]
    return t,[(f'rif/{n}.jpg',P[i][0]+', davanti'),(f'rif/{n}-3-lati.jpg',P[i][0]+SECONDA.get(i, ', 3 lati')),('rif/stile-5.jpg','Stile')]
