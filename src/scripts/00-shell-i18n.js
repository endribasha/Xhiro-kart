
/* =====================================================================
   XHIRO KART · livello di configurazione, pagamenti simulati, eventi
   anonimi e lingue (IT / EN / SQ / DE). Caricato prima del gioco.
   ===================================================================== */
var XK = (function () {
  var qs = new URLSearchParams(location.search);
  var LS = function (k, v) {
    try {
      if (v === undefined) { var r = localStorage.getItem("xhiro-" + k); return r === null ? null : JSON.parse(r); }
      localStorage.setItem("xhiro-" + k, JSON.stringify(v));
    } catch (e) { return null; }
  };

  /* ---------- Pagamenti: in questo prototipo NON esiste un pagamento reale.
     PAY_MODE "off"  = build pubblica: i 3 eroi a pagamento sono bloccati ("In arrivo").
     PAY_MODE "demo" = test con utenti (?demo nell'indirizzo): sblocco simulato, gratuito.
     Per Google Play il vero acquisto passerà da Play Billing (Digital Goods API). */
  var dev = function () {
    var d = LS("dev");
    if (!d) { d = (Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2) + Date.now().toString(36)).slice(0, 22); LS("dev", d); }
    return d;
  };
  var PAY_MODE = qs.has("demo") ? "demo" : "off";
  var PAID = ["skenderbeu", "teuta", "qemali"];

  /* ---------- Eventi anonimi: contatori nel browser e, sul sito, statistiche anonime (05-sw.js, /api/xk). */
  function ev(name) {
    var e = LS("ev") || {};
    e[name] = (e[name] || 0) + 1;
    LS("ev", e);
    if (window.__xkT) window.__xkT("ev", { name: name });
  }

  var api = {
    PAY_MODE: PAY_MODE,
    PAID: PAID,
    isPaid: function (id) { return PAID.indexOf(id) >= 0; },
    owned: function (id) { return (LS("owned") || []).indexOf(id) >= 0; },
    locked: function (id) { return api.isPaid(id) && !api.owned(id) && !qs.has("unlock"); },
    buyDemo: function (id) {
      if (PAY_MODE !== "demo") return false;
      var o = LS("owned") || [];
      if (o.indexOf(id) < 0) o.push(id);
      LS("owned", o); ev("pack_demo_" + id);
      return true;
    },
    /* Numero a caso del dispositivo (resta nel browser): un codice vale su un solo dispositivo. */
    /* Codice ricevuto dopo una donazione (lo controlla il sito: /api/xk-codice). Risponde con una Promise {ok, piloti|error}. */
    redeem: function (code) {
      if (!/^https?:$/.test(location.protocol)) return Promise.resolve({ ok: false, error: "Apri il gioco dal sito per usare il codice" });
      return fetch("/api/xk-codice", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ codice: code, dev: dev() }) })
        .then(function (r) { return r.json(); })
        .then(function (r) {
          if (r && r.ok && r.piloti) { var o = LS("owned") || []; r.piloti.forEach(function (id) { if (o.indexOf(id) < 0) o.push(id); }); LS("owned", o); ev("codice_ok"); }
          else ev("codice_no");
          return r || { ok: false, error: "Codice non valido" };
        })
        .catch(function () { return { ok: false, error: "Nessuna connessione: riprova" }; });
    },
    PAYPAL: "https://paypal.me/endribasha/1EUR",
    ev: ev,
    events: function () { return LS("ev") || {}; },
    LOGO: "data:image/svg+xml;base64,__ASSET__00-shell-i18n/other/LOGO.bin__",
    /* Tifosi (12 persone x 2 pose, da Higgsfield) e bandiera: immagini incorporate */
    CROWD: "data:image/webp;base64,__ASSET__00-shell-i18n/images/CROWD.webp__",
    FLAG: "data:image/webp;base64,__ASSET__00-shell-i18n/images/FLAG.webp__",
    /* Tifosi invernali (fogli B e B2) per Shkodër */
    CROWD_WIN: "data:image/webp;base64,__ASSET__00-shell-i18n/images/CROWD_WIN.webp__",
    /* Texture delle superfici (Higgsfield, riparate per la ripetizione) */
    TEX: {"cobble": "data:image/webp;base64,__ASSET__00-shell-i18n/images/cobble.webp__", "slab": "data:image/webp;base64,__ASSET__00-shell-i18n/images/slab.webp__", "sand": "data:image/webp;base64,__ASSET__00-shell-i18n/images/sand.webp__", "arena": "data:image/webp;base64,__ASSET__00-shell-i18n/images/arena.webp__", "tiles": "data:image/webp;base64,__ASSET__00-shell-i18n/images/tiles.webp__", "mosaic": "data:image/webp;base64,__ASSET__00-shell-i18n/images/mosaic.webp__", "steps": "data:image/webp;base64,__ASSET__00-shell-i18n/images/steps.webp__", "bazaar": "data:image/webp;base64,__ASSET__00-shell-i18n/images/bazaar.webp__", "planks": "data:image/webp;base64,__ASSET__00-shell-i18n/images/planks.webp__", "concrete": "data:image/webp;base64,__ASSET__00-shell-i18n/images/concrete.webp__"},
    city: ""
  };
  if (qs.has("stats")) setTimeout(function () { console.table(api.events()); }, 1500);
  return api;
})();

/* =====================================================================
   LINGUE. Dizionario unico separato dalla logica: chiave = testo italiano
   del gioco, valori = [inglese, albanese, tedesco].
   I testi in albanese e tedesco vanno verificati da madrelingua.
   ===================================================================== */
var XK_I18N = {
  /* --- Titolo e menu --- */
  "Eroi e mostri albanesi, a tutto gas di città in città": ["Albanian heroes and monsters, full throttle from city to city", "Heronj dhe përbindësha shqiptarë, me gaz në fund nga qyteti në qytet", "Albanische Helden und Monster, mit Vollgas von Stadt zu Stadt"],
  "Gara": ["Race", "Garë", "Rennen"],
  "Coppa": ["Cup", "Kupa", "Pokal"],
  "Prova a tempo": ["Time trial", "Garë me kohë", "Zeitfahren"],
  "Continua coppa": ["Continue cup", "Vazhdo kupën", "Pokal fortsetzen"],
  "Facile": ["Easy", "E lehtë", "Leicht"],
  "Normale": ["Normal", "Normale", "Normal"],
  "Difficile": ["Hard", "E vështirë", "Schwer"],
  "Musica": ["Music", "Muzika", "Musik"],
  "Effetti sonori": ["Sound effects", "Efektet zanore", "Soundeffekte"],
  "Schermo intero": ["Full screen", "Ekran i plotë", "Vollbild"],
  "Lingua": ["Language", "Gjuha", "Sprache"],
  "Difficoltà": ["Difficulty", "Vështirësia", "Schwierigkeit"],
  "Indietro": ["Back", "Prapa", "Zurück"],
  "Telefono in orizzontale": ["Hold your phone sideways", "Telefoni horizontal", "Handy quer halten"],
  "Gioca in TV": ["Play on TV", "Luaj në TV", "Auf dem Fernseher spielen"],
  "Per sbloccarlo dona 1 € con PayPal: nella nota scrivi il nome del pilota. Ti mando un codice per email.": ["To unlock it, donate €1 with PayPal and write the racer's name in the note. I'll email you a code.", "Për ta hapur, dhuro 1 € me PayPal dhe shkruaj në shënim emrin e pilotit. Të dërgoj një kod me email.", "Zum Freischalten spende 1 € mit PayPal und schreib den Namen des Fahrers in die Notiz. Ich schicke dir einen Code per E-Mail."],
  "Il resto del gioco è gratis.": ["The rest of the game is free.", "Pjesa tjetër e lojës është falas.", "Der Rest des Spiels ist kostenlos."],
  "Dona 1 € con PayPal": ["Donate €1 with PayPal", "Dhuro 1 € me PayPal", "1 € mit PayPal spenden"],
  "Ho un codice": ["I have a code", "Kam një kod", "Ich habe einen Code"],
  "Sblocca": ["Unlock", "Hape", "Freischalten"],
  "Codice non valido": ["Invalid code", "Kod i pavlefshëm", "Ungültiger Code"],
  "Codice già usato su un altro dispositivo": ["Code already used on another device", "Kodi është përdorur tashmë në një pajisje tjetër", "Code wurde bereits auf einem anderen Gerät verwendet"],
  "Nessuna connessione: riprova": ["No connection: try again", "Pa lidhje: provo përsëri", "Keine Verbindung: versuch es nochmal"],
  "Apri il gioco dal sito per usare il codice": ["Open the game from the website to use the code", "Hape lojën nga faqja për ta përdorur kodin", "Öffne das Spiel auf der Website, um den Code zu nutzen"],
  "Controllo…": ["Checking…", "Po kontrolloj…", "Wird geprüft…"],
  "Sbloccato! Buona gara.": ["Unlocked! Have a good race.", "U hap! Garë të mbarë.", "Freigeschaltet! Gutes Rennen."],
  "Sblocca con 1 €": ["Unlock for €1", "Hape me 1 €", "Für 1 € freischalten"],
  "Hai già il codice?": ["Already have a code?", "E ke tashmë kodin?", "Hast du schon einen Code?"],
  "Sostieni il gioco": ["Support the game", "Mbështet lojën", "Unterstütze das Spiel"],
  "Sostieni Xhiro Kart": ["Support Xhiro Kart", "Mbështet Xhiro Kart", "Unterstütze Xhiro Kart"],
  "Manda quanti soldi vuoi per sostenere il gioco.": ["Send as much as you like to support the game.", "Dërgo sa të duash për ta mbështetur lojën.", "Schick so viel du willst, um das Spiel zu unterstützen."],
  "Il gioco resta gratis per tutti: ogni aiuto serve per nuove piste e nuovi piloti.": ["The game stays free for everyone: every bit helps with new tracks and new racers.", "Loja mbetet falas për të gjithë: çdo ndihmë shkon për pista dhe pilotë të rinj.", "Das Spiel bleibt für alle kostenlos: Jede Hilfe geht in neue Strecken und neue Fahrer."],
  "Dona con PayPal": ["Donate with PayPal", "Dhuro me PayPal", "Mit PayPal spenden"],
  "Chiudi": ["Close", "Mbyll", "Schließen"],
  "Installa l'app": ["Install the app", "Instalo aplikacionin", "App installieren"],
  "su PC frecce, Spazio, X, C super, V camera": ["on PC arrows, Space, X, C super, V camera", "në PC shigjetat, Space, X, C super, V kamera", "am PC Pfeiltasten, Leertaste, X, C Super, V Kamera"],
  "4 città, 3 giri ciascuna. Punti: 10 · 8 · 6 · 5 · 4 · 3 · 2 · 1. Dalla seconda gara chi guida la classifica parte ultimo.": ["4 cities, 3 laps each. Points: 10 · 8 · 6 · 5 · 4 · 3 · 2 · 1. From the second race on, the leader starts last.", "4 qytete, 3 xhiro secili. Pikë: 10 · 8 · 6 · 5 · 4 · 3 · 2 · 1. Nga gara e dytë, kush kryeson niset i fundit.", "4 Städte, je 3 Runden. Punkte: 10 · 8 · 6 · 5 · 4 · 3 · 2 · 1. Ab dem zweiten Rennen startet der Führende als Letzter."],
  "Continua": ["Continue", "Vazhdo", "Weiter"],
  "Nuova coppa": ["New cup", "Kupë e re", "Neuer Pokal"],
  "Scegli il pilota": ["Choose your driver", "Zgjidh pilotin", "Wähle deinen Fahrer"],
  "Avanti": ["Next", "Përpara", "Weiter"],
  "Scegli la città": ["Choose the city", "Zgjidh qytetin", "Wähle die Stadt"],
  "‹ Pilota": ["‹ Driver", "‹ Piloti", "‹ Fahrer"],
  "Piloti": ["Drivers", "Pilotët", "Fahrer"],
  "Città": ["Cities", "Qytetet", "Städte"],
  "Pausa": ["Pause", "Pauzë", "Pause"],
  "Riprendi": ["Resume", "Rifillo", "Weiter"],
  "Ricomincia": ["Restart", "Nga fillimi", "Neustart"],
  "Menu": ["Menu", "Menu", "Menü"],
  "Grafica": ["Graphics", "Grafika", "Grafik"],
  "Modalità di gioco": ["Game mode", "Mënyra e lojës", "Spielmodus"],
  "Prova ruote":["Wheel test","Prova e rrotave","Radtest"],
  "Inquadratura":["Camera view","Pamja","Kameraansicht"],
  "Grafica alta": ["High graphics", "Grafikë e lartë", "Hohe Grafik"],
  "Media": ["Medium", "Mesatare", "Mittel"],
  "Leggera": ["Light", "E lehtë", "Leicht"],
  "◀ ▶ sterza": ["◀ ▶ steer", "◀ ▶ kthe timonin", "◀ ▶ lenken"],
  "SALTA (tienilo in curva = derapata)": ["JUMP (hold it in a bend = drift)", "KËRCE (mbaje në kthesë = rrëshqitje)", "SPRINGEN (in der Kurve halten = Drift)"],
  "In sorteggio": ["Drawing item", "Në short", "Auslosung"],
  "Bomba a distanza": ["Remote bomb", "Bombë me telekomandë", "Fernzünder"],
  "Chiazza d’olio": ["Oil slick", "Njollë vaji", "Öllache"],
  "Aquila a caccia": ["Homing eagle", "Shqiponjë ndjekëse", "Jagd­adler"],
  "Malocchio in testa": ["Target leader", "Godit kryesuesin", "Spitze treffen"],
  "Scudo d’aglio": ["Garlic shield", "Mburojë hudhre", "Knoblauchschild"],
  "Scatto al caffè": ["Coffee boost", "Turbo me kafe", "Kaffee-Turbo"],
  "Blocca la strada": ["Roadblock", "Blloko rrugën", "Straßensperre"],
  "Goccia nera": ["Ink drop", "Pikë boje", "Tintenklecks"],
  "Lancio di neve": ["Snowball", "Top bore", "Schneeball"],
  "Anguria rotolante": ["Rolling melon", "Shalqi rrotullues", "Rollmelone"],
  "Corsa in furgone": ["Van ride", "Xhiro me furgon", "Busfahrt"],
  "Calcio di difesa": ["Guard kick", "Shkelm mbrojtës", "Abwehrtritt"],
  "OGGETTO": ["ITEM", "OBJEKT", "ITEM"],
  "SALTA": ["JUMP", "KËRCE", "SPRING"],
  "SUPER con 10 byrek": ["SUPER with 10 byrek", "SUPER me 10 byrekë", "SUPER mit 10 Byrek"],
  "Pista di gara": ["Race track", "Pista e garës", "Rennstrecke"],
  "Ruota il telefono": ["Rotate your phone", "Ktheje telefonin", "Handy drehen"],
  "Gira il telefono": ["Turn your phone", "Ktheje telefonin", "Dreh dein Handy"],
  "Xhiro Kart si gioca in orizzontale": ["Xhiro Kart is played sideways", "Xhiro Kart luhet horizontalisht", "Xhiro Kart spielt man quer"],
  "Gioca lo stesso": ["Play anyway", "Luaj gjithsesi", "Trotzdem spielen"],
  "Cambia visuale": ["Change view", "Ndrysho pamjen", "Ansicht wechseln"],
  "Vicina": ["Close", "Afër", "Nah"],
  "Lontana": ["Far", "Larg", "Fern"],
  "Coppa · scegli il pilota": ["Cup · choose your driver", "Kupa · zgjidh pilotin", "Pokal · wähle deinen Fahrer"],
  "Via!": ["Go!", "Nisu!", "Los!"],

  /* --- Scheda pilota --- */
  "Equilibrato": ["All-rounder", "I balancuar", "Ausgewogen"],
  "Velocità": ["Speed", "Shpejtësi", "Tempo"],
  "Accelerazione": ["Acceleration", "Përshpejtim", "Beschleunigung"],
  "Pesante": ["Heavyweight", "I rëndë", "Schwergewicht"],
  "Sterzata": ["Handling", "Drejtim", "Handling"],
  "Magia": ["Magic", "Magji", "Magie"],
  "Spinta": ["Thrust", "Shtytje", "Schub"],
  "Sterzo": ["Steering", "Timon", "Lenkung"],
  "Peso": ["Weight", "Peshë", "Gewicht"],
  "Invincibile e velocissimo per 3 secondi: travolge chi tocca.": ["Invincible and super fast for 3 seconds: runs over anyone he touches.", "I pathyeshëm dhe shumë i shpejtë për 3 sekonda: rrëzon këdo që prek.", "3 Sekunden unbesiegbar und blitzschnell: überrollt alle, die er berührt."],
  "Ruba l'oggetto al kart più vicino.": ["Steals the item from the nearest kart.", "Vjedh objektin e kartit më të afërt.", "Stiehlt dem nächsten Kart sein Item."],
  "Semina dietro di sé un ventaglio di pozioni.": ["Drops a fan of potions behind him.", "Lë pas vetes një varg ilaçesh.", "Verteilt einen Fächer aus Tränken hinter sich."],
  "Fa sbandare tutti quelli che gli stanno vicino.": ["Makes everyone close to him skid.", "I bën të rrëshqasin të gjithë ata që i rrinë afër.", "Lässt alle in seiner Nähe ins Schleudern geraten."],
  "Tre teste sputano fuoco su chi sta davanti.": ["Three heads breathe fire on whoever is ahead.", "Tre koka nxjerrin zjarr mbi ata përpara.", "Drei Köpfe speien Feuer auf alle vor ihr."],
  "Vola per 3 secondi sopra ostacoli e trappole.": ["Flies for 3 seconds over obstacles and traps.", "Fluturon për 3 sekonda mbi pengesa dhe kurthe.", "Fliegt 3 Sekunden über Hindernisse und Fallen."],
  "Una palla di neve gigante rotola indietro sugli inseguitori.": ["A giant snowball rolls back onto the chasers.", "Një top bore gjigant rrokulliset mbrapa mbi ndjekësit.", "Ein riesiger Schneeball rollt zurück auf die Verfolger."],
  "Fulmina fino a tre kart davanti a lui.": ["Strikes up to three karts ahead with lightning.", "Godet me rrufe deri në tre karte përpara tij.", "Trifft bis zu drei Karts vor ihm mit Blitzen."],
  "Vola per 3 secondi e semina maledizioni dietro di sé.": ["Flies for 3 seconds and leaves curses behind her.", "Fluturon për 3 sekonda dhe lë mallkime pas vetes.", "Fliegt 3 Sekunden und hinterlässt Flüche."],
  "Un raggio di luce abbaglia i kart davanti: rallentano per 2 secondi.": ["A ray of light dazzles the karts ahead: they slow down for 2 seconds.", "Një rreze drite verbon kartet përpara: ngadalësohen për 2 sekonda.", "Ein Lichtstrahl blendet die Karts vorne: Sie werden 2 Sekunden langsamer."],
  "Fantasma per 4 secondi: attraversa kart e trappole, poi turbo.": ["Ghost for 4 seconds: passes through karts and traps, then turbo.", "Fantazmë për 4 sekonda: kalon nëpër karte dhe kurthe, pastaj turbo.", "4 Sekunden lang ein Geist: fährt durch Karts und Fallen, dann Turbo."],
  "Si libera di ogni effetto e parte col turbo; la bandiera respinge chi gli sta attaccato.": ["Shakes off every effect and boosts away; the flag pushes back anyone too close.", "Çlirohet nga çdo efekt dhe niset me turbo; flamuri largon kë i rri ngjitur.", "Wird alle Effekte los und startet mit Turbo; die Fahne stößt Drängler weg."],
  "Tre colpi in linea retta: fanno girare i primi kart che trovano.": ["Three shots in a straight line: they spin the first karts they hit.", "Tre të shtëna në vijë të drejtë: rrotullojnë kartet e para që gjejnë.", "Drei Schüsse geradeaus: Sie drehen die ersten Karts, die sie treffen."],
  "Carica al galoppo: turbo, e chi tocca finisce fuori strada.": ["Galloping charge: turbo, and anyone she touches goes off the road.", "Sulm me galop: turbo, dhe kush preket del nga rruga.", "Galopp-Angriff: Turbo, und wer berührt wird, fliegt von der Strecke."],
  "Chi le sta vicino si gira a guardarla e sbanda per 2 secondi.": ["Whoever is close turns to look at her and skids for 2 seconds.", "Kush i rri afër kthehet ta shohë dhe rrëshqet për 2 sekonda.", "Wer in ihrer Nähe ist, dreht sich nach ihr um und schleudert 2 Sekunden."],
  "Un giro di spada: colpisce chi è a fianco o subito dietro.": ["A sweep of the sword: hits anyone alongside or right behind.", "Një rrotullim shpate: godet kë është anash ose menjëherë pas.", "Ein Schwerthieb: trifft alle neben oder direkt hinter ihr."],
  "Un'anguria rotola in avanti e rimbalza sui bordi: chi la prende gira": ["A watermelon rolls forward and bounces off the edges: whoever it hits spins out", "Një shalqi rrokulliset përpara dhe kërcen në anë: kush e merr rrotullohet", "Eine Wassermelone rollt nach vorn und prallt an den Rändern ab: Wer sie abbekommt, dreht sich"],
  "Sali sul furgon: ti porta avanti da solo per 3 secondi, invincibile": ["Hop on the furgon: it drives you ahead on its own for 3 seconds, invincible", "Hip në furgon: të çon përpara vetë për 3 sekonda, i pathyeshëm", "Steig in den Furgon: Er fährt dich 3 Sekunden allein nach vorn, unverwundbar"],
  "Un'opinga dietro di te: calcia via il primo oggetto che ti arriva alle spalle": ["An opinga behind you: it kicks away the first item that comes at you from behind", "Një opingë pas teje: largon me shqelm sendin e parë që të vjen nga pas", "Ein Opinga hinter dir: Er kickt das erste Objekt weg, das dich von hinten trifft"],
  "Sali, c'è posto! Il furgon ti porta avanti": ["Hop in, there's room! The furgon takes you ahead", "Hip, ka vend! Furgoni të çon përpara", "Steig ein, es ist Platz! Der Furgon bringt dich nach vorn"],
  "L'opinga l'ha calciato via!": ["The opinga kicked it away!", "Opinga e largoi me shqelm!", "Der Opinga hat es weggekickt!"],
  "Risate al condominio": ["Laughs in the building", "Të qeshura në pallat", "Gelächter im Wohnblock"],
  "Racconta una battuta: chi gli sta vicino scoppia a ridere e sbanda per 2 secondi.": ["He tells a joke: whoever is close bursts out laughing and skids for 2 seconds.", "Tregon një shaka: kush i rri afër shpërthen së qeshuri dhe rrëshqet për 2 sekonda.", "Er erzählt einen Witz: Wer in seiner Nähe ist, lacht los und schleudert 2 Sekunden."],
  "La signora di città": ["The lady from the city", "Zonja nga qyteti", "Die Dame aus der Stadt"],
  "Turbo lungo e uno scudo: il primo colpo non la ferma.": ["Long turbo and a shield: the first hit won't stop her.", "Turbo i gjatë dhe një mburojë: goditja e parë nuk e ndal.", "Langer Turbo und ein Schild: Der erste Treffer hält sie nicht auf."],
  "La magia della terra": ["Earth magic", "Magjia e dheut", "Erdmagie"],
  "Vola per 3 secondi e abbaglia chi le sta vicino.": ["She flies for 3 seconds and dazzles whoever is close.", "Fluturon për 3 sekonda dhe verbon kë i rri afër.", "Sie fliegt 3 Sekunden und blendet alle in ihrer Nähe."],
  "L'ombra": ["The shadow", "Hija", "Der Schatten"],
  "Uno spicchio d'aglio: ti protegge da un colpo (e dal malocchio)": ["A clove of garlic: protects you from one hit (and from the evil eye)", "Një thelb hudhre: të mbron nga një goditje (dhe nga syri i keq)", "Eine Knoblauchzehe: schützt dich vor einem Treffer (und vor dem bösen Blick)"],
  "L'aglio ti ha protetto!": ["The garlic protected you!", "Hudhra të mbrojti!", "Der Knoblauch hat dich beschützt!"],
  "L'aglio rispedisce il malocchio!": ["The garlic sends the evil eye back!", "Hudhra e kthen syrin e keq!", "Der Knoblauch schickt den bösen Blick zurück!"],
  "Per 3 secondi e mezzo diventa un'ombra: attraversa kart e trappole e niente la colpisce.": ["For three and a half seconds she becomes a shadow: she passes through karts and traps and nothing can hit her.", "Për tri sekonda e gjysmë bëhet hije: kalon përmes kartave dhe kurtheve dhe asgjë nuk e godet.", "Dreieinhalb Sekunden lang wird sie zum Schatten: Sie fährt durch Karts und Fallen, nichts kann sie treffen."],
  "Carica a testa bassa": ["Head-down charge", "Sulm me kokë ulur", "Sturmangriff"],
  "Arrembaggio": ["Boarding raid", "Abordazh", "Entern"],
  "Pioggia di genziana": ["Gentian rain", "Shi gencianash", "Enzianregen"],
  "Ruggito del leone": ["Lion's roar", "Ulërima e luanit", "Löwengebrüll"],
  "Soffio di fuoco": ["Fire breath", "Frymë zjarri", "Feueratem"],
  "Volo": ["Flight", "Fluturim", "Flug"],
  "Valanga": ["Avalanche", "Ortek", "Lawine"],
  "Fulmine": ["Lightning", "Rrufe", "Blitz"],
  "Volo e maledizioni": ["Flight and curses", "Fluturim dhe mallkime", "Flug und Flüche"],
  "Luce divina": ["Divine light", "Dritë hyjnore", "Göttliches Licht"],
  "La promessa": ["The promise", "Besa", "Das Versprechen"],
  "Indipendenza": ["Independence", "Pavarësia", "Unabhängigkeit"],
  "Il fucile": ["The rifle", "Pushka", "Das Gewehr"],
  "La cavallerizza": ["The horsewoman", "Kalorësja", "Die Reiterin"],
  "La bellezza": ["Beauty", "Bukuria", "Die Schönheit"],
  "La spada": ["The sword", "Shpata", "Das Schwert"],

  /* --- Eroi a pagamento (Pacchetto eroe) --- */
  "Pacchetto eroe": ["Hero pack", "Paketa e heroit", "Heldenpaket"],
  "Sblocca (demo, nessun pagamento)": ["Unlock (demo, no payment)", "Zhblloko (demo, pa pagesë)", "Freischalten (Demo, keine Zahlung)"],
  "In arrivo.": ["Coming soon.", "Së shpejti.", "Demnächst."],
  "Il resto del gioco è gratis.": ["The rest of the game is free.", "Pjesa tjetër e lojës është falas.", "Der Rest des Spiels ist kostenlos."],
  "Non disponibile": ["Not available", "Jo i disponueshëm", "Nicht verfügbar"],
  "Skënderbeu è il boss della Kupa e Rozafës: lo sfidi gratis a Krujë. Per guidarlo serve il Pacchetto eroe.": ["Skënderbeu is the boss of the Kupa e Rozafës: you can challenge him for free in Krujë. To drive him you need the Hero pack.", "Skënderbeu është bosi i Kupës së Rozafës: e sfidon falas në Krujë. Për ta drejtuar të duhet Paketa e heroit.", "Skënderbeu ist der Boss der Kupa e Rozafës: Du forderst ihn in Krujë kostenlos heraus. Um ihn zu fahren, brauchst du das Heldenpaket."],
  "Teuta è la boss della Kupa e Shqiponjës: la sfidi gratis a Durrës. Per guidarla serve il Pacchetto eroe.": ["Teuta is the boss of the Kupa e Shqiponjës: you can challenge her for free in Durrës. To drive her you need the Hero pack.", "Teuta është bosja e Kupës së Shqiponjës: e sfidon falas në Durrës. Për ta drejtuar të duhet Paketa e heroit.", "Teuta ist die Bossin der Kupa e Shqiponjës: Du forderst sie in Durrës kostenlos heraus. Um sie zu fahren, brauchst du das Heldenpaket."],
  "Ismail Qemali è il boss della Kupa e Detit: lo sfidi gratis a Vlorë. Per guidarlo serve il Pacchetto eroe.": ["Ismail Qemali is the boss of the Kupa e Detit: you can challenge him for free in Vlorë. To drive him you need the Hero pack.", "Ismail Qemali është bosi i Kupës së Detit: e sfidon falas në Vlorë. Për ta drejtuar të duhet Paketa e heroit.", "Ismail Qemali ist der Boss der Kupa e Detit: Du forderst ihn in Vlorë kostenlos heraus. Um ihn zu fahren, brauchst du das Heldenpaket."],

  /* --- Boss --- */
  "Accetta la sfida": ["Accept the challenge", "Prano sfidën", "Herausforderung annehmen"],
  "Più tardi": ["Later", "Më vonë", "Später"],
  "Rivincita": ["Rematch", "Revansh", "Revanche"],
  "Skënderbeu ti sfida!": ["Skënderbeu challenges you!", "Skënderbeu të sfidon!", "Skënderbeu fordert dich heraus!"],
  "Teuta ti sfida!": ["Teuta challenges you!", "Teuta të sfidon!", "Teuta fordert dich heraus!"],
  "Ismail Qemali ti sfida!": ["Ismail Qemali challenges you!", "Ismail Qemali të sfidon!", "Ismail Qemali fordert dich heraus!"],
  "Hai vinto la Kupa e Rozafës. Ora il signore di Krujë ti aspetta sotto il castello: uno contro uno, tre giri. Colpiscilo con gli oggetti e tienilo dietro di te.": ["You won the Kupa e Rozafës. Now the lord of Krujë is waiting for you below the castle: one on one, three laps. Hit him with items and keep him behind you.", "Fitove Kupën e Rozafës. Tani zoti i Krujës të pret poshtë kalasë: një kundër një, tre xhiro. Godite me objekte dhe mbaje pas vetes.", "Du hast die Kupa e Rozafës gewonnen. Jetzt wartet der Herr von Krujë unter der Burg auf dich: eins gegen eins, drei Runden. Triff ihn mit Items und halte ihn hinter dir."],
  "Hai vinto la Kupa e Shqiponjës. Ora la regina degli Illiri ti aspetta a Durrës, sul mare: uno contro uno, tre giri. Colpiscila con gli oggetti e non farti derubare.": ["You won the Kupa e Shqiponjës. Now the queen of the Illyrians is waiting for you in Durrës, by the sea: one on one, three laps. Hit her with items and don't get robbed.", "Fitove Kupën e Shqiponjës. Tani mbretëresha e ilirëve të pret në Durrës, buzë detit: një kundër një, tre xhiro. Godite me objekte dhe mos e lër të të vjedhë.", "Du hast die Kupa e Shqiponjës gewonnen. Jetzt wartet die Königin der Illyrer in Durrës am Meer auf dich: eins gegen eins, drei Runden. Triff sie mit Items und lass dich nicht ausrauben."],
  "Hai vinto la Kupa e Detit. Ora ti aspetta a Vlorë, la notte del 28 Nëntori: uno contro uno, tre giri. Colpiscilo con gli oggetti e tienilo dietro di te.": ["You won the Kupa e Detit. Now he is waiting for you in Vlorë, on the night of 28 Nëntori: one on one, three laps. Hit him with items and keep him behind you.", "Fitove Kupën e Detit. Tani të pret në Vlorë, natën e 28 Nëntorit: një kundër një, tre xhiro. Godite me objekte dhe mbaje pas vetes.", "Du hast die Kupa e Detit gewonnen. Jetzt wartet er in Vlorë auf dich, in der Nacht des 28. Nëntori: eins gegen eins, drei Runden. Triff ihn mit Items und halte ihn hinter dir."],
  "Krujë, sotto il castello": ["Krujë, below the castle", "Krujë, poshtë kalasë", "Krujë, unter der Burg"],
  "Durrës, sul lungomare": ["Durrës, on the seafront", "Durrës, në shëtitoren e detit", "Durrës, an der Strandpromenade"],
  "Vlorë, la notte del 28 Nëntori": ["Vlorë, on the night of 28 Nëntori", "Vlorë, natën e 28 Nëntorit", "Vlorë, in der Nacht des 28. Nëntori"],
  "uno contro uno": ["one on one", "një kundër një", "eins gegen eins"],
  "BATTUTO!": ["BEATEN!", "E MUND!", "BESIEGT!"],
  "BATTUTA!": ["BEATEN!", "E MUND!", "BESIEGT!"],
  "Skënderbeu battuto!": ["Skënderbeu beaten!", "Skënderbeu u mund!", "Skënderbeu besiegt!"],
  "Teuta battuta!": ["Teuta beaten!", "Teuta u mund!", "Teuta besiegt!"],
  "Qemali battuto!": ["Qemali beaten!", "Qemali u mund!", "Qemali besiegt!"],
  "Ha vinto Skënderbeu": ["Skënderbeu won", "Fitoi Skënderbeu", "Skënderbeu hat gewonnen"],
  "Ha vinto Teuta": ["Teuta won", "Fitoi Teuta", "Teuta hat gewonnen"],
  "Ha vinto Ismail Qemali": ["Ismail Qemali won", "Fitoi Ismail Qemali", "Ismail Qemali hat gewonnen"],
  "Skënderbeu difende ancora Krujë…": ["Skënderbeu still defends Krujë…", "Skënderbeu e mbron ende Krujën…", "Skënderbeu verteidigt Krujë noch immer…"],
  "Teuta regna ancora sul mare…": ["Teuta still rules the sea…", "Teuta mbretëron ende mbi det…", "Teuta herrscht noch immer über das Meer…"],
  "Qemali taglia per primo il traguardo…": ["Qemali crosses the line first…", "Qemali e kalon i pari vijën e finishit…", "Qemali ist als Erster im Ziel…"],
  "Hai battuto Skënderbeu!": ["You beat Skënderbeu!", "E munde Skënderbeun!", "Du hast Skënderbeu besiegt!"],
  "Hai battuto Teuta!": ["You beat Teuta!", "E munde Teutën!", "Du hast Teuta besiegt!"],
  "Hai battuto Ismail Qemali!": ["You beat Ismail Qemali!", "E munde Ismail Qemalin!", "Du hast Ismail Qemali besiegt!"],
  "Krujë ti applaude: la Kupa e Rozafës è davvero tua.": ["Krujë applauds you: the Kupa e Rozafës is truly yours.", "Kruja të duartroket: Kupa e Rozafës është vërtet e jotja.", "Krujë applaudiert dir: Die Kupa e Rozafës gehört wirklich dir."],
  "Durrës fa festa: la Kupa e Shqiponjës è davvero tua.": ["Durrës celebrates: the Kupa e Shqiponjës is truly yours.", "Durrësi feston: Kupa e Shqiponjës është vërtet e jotja.", "Durrës feiert: Die Kupa e Shqiponjës gehört wirklich dir."],
  "Vlorë festeggia con te: la Kupa e Detit è davvero tua.": ["Vlorë celebrates with you: the Kupa e Detit is truly yours.", "Vlora feston me ty: Kupa e Detit është vërtet e jotja.", "Vlorë feiert mit dir: Die Kupa e Detit gehört wirklich dir."],
  "Krujë ti applaude ancora.": ["Krujë applauds you again.", "Kruja të duartroket përsëri.", "Krujë applaudiert dir erneut."],
  "Durrës fa festa ancora.": ["Durrës celebrates again.", "Durrësi feston përsëri.", "Durrës feiert erneut."],
  "Vlorë festeggia ancora con te.": ["Vlorë celebrates with you again.", "Vlora feston përsëri me ty.", "Vlorë feiert erneut mit dir."],
  "Colpiscilo con gli oggetti quando è davanti: ogni colpo lo rallenta. Occhio alla sua carica: per 3 secondi è invincibile.": ["Hit him with items when he is ahead: every hit slows him down. Watch out for his charge: he is invincible for 3 seconds.", "Godite me objekte kur është përpara: çdo goditje e ngadalëson. Kujdes nga sulmi i tij: për 3 sekonda është i pathyeshëm.", "Triff ihn mit Items, wenn er vorne liegt: Jeder Treffer bremst ihn. Vorsicht vor seinem Angriff: 3 Sekunden ist er unbesiegbar."],
  "Colpiscila con gli oggetti quando è davanti: ogni colpo la rallenta. Tieni stretto il tuo oggetto: la regina pirata te lo ruba.": ["Hit her with items when she is ahead: every hit slows her down. Hold on to your item: the pirate queen will steal it.", "Godite me objekte kur është përpara: çdo goditje e ngadalëson. Ruaje objektin tënd: mbretëresha pirate ta vjedh.", "Triff sie mit Items, wenn sie vorne liegt: Jeder Treffer bremst sie. Halt dein Item fest: Die Piratenkönigin stiehlt es dir."],
  "Colpiscilo con gli oggetti quando è davanti: ogni colpo lo rallenta. Quando alza la bandiera, stagli lontano.": ["Hit him with items when he is ahead: every hit slows him down. When he raises the flag, keep your distance.", "Godite me objekte kur është përpara: çdo goditje e ngadalëson. Kur ngre flamurin, rri larg tij.", "Triff ihn mit Items, wenn er vorne liegt: Jeder Treffer bremst ihn. Wenn er die Fahne hebt, halte Abstand."],
  "Sorpasso!": ["Overtaken!", "Parakalim!", "Überholt!"],

  /* --- Gara e HUD --- */
  "Record gara": ["Race record", "Rekordi i garës", "Rennrekord"],
  "Nuova!": ["New!", "E re!", "Neu!"],
  "CONTROMANO!": ["WRONG WAY!", "DREJTIM I GABUAR!", "FALSCHE RICHTUNG!"],
  "VIA!": ["GO!", "NISU!", "LOS!"],
  "PROVA A TEMPO": ["TIME TRIAL", "GARË ME KOHË", "ZEITFAHREN"],
  "3 giri contro il cronometro": ["3 laps against the clock", "3 xhiro kundër kronometrit", "3 Runden gegen die Uhr"],
  "arrivo!": ["finish!", "finish!", "Ziel!"],
  "PRIMO!": ["FIRST!", "I PARI!", "ERSTER!"],
  "SECONDO": ["SECOND", "I DYTI", "ZWEITER"],
  "ULTIMO GIRO!": ["FINAL LAP!", "XHIROJA E FUNDIT!", "LETZTE RUNDE!"],
  "SUPER PRONTO!": ["SUPER READY!", "SUPER GATI!", "SUPER BEREIT!"],
  "tocca il tuo ritratto": ["tap your portrait", "prek portretin tënd", "tippe auf dein Porträt"],
  "premi C": ["press C", "shtyp C", "drücke C"],
  "Partenza a razzo!": ["Rocket start!", "Nisje si raketë!", "Raketenstart!"],
  "Ahi!": ["Ouch!", "Oh!", "Autsch!"],
  "Abbagliato dalla luce!": ["Dazzled by the light!", "I verbuar nga drita!", "Vom Licht geblendet!"],
  "Maledizioni! Schiva i sigilli viola": ["Curses! Dodge the purple seals", "Mallkime! Shmang vulat vjollcë", "Flüche! Weich den violetten Siegeln aus"],
  "Malocchio rispedito al mittente!": ["Evil eye sent back to the sender!", "Syri i keq iu kthye dërguesit!", "Böser Blick zurück an den Absender!"],
  "Il dordolec ti ha protetto!": ["The dordolec protected you!", "Dordoleci të mbrojti!", "Der Dordolec hat dich beschützt!"],
  "Teuta ti ha derubato!": ["Teuta robbed you!", "Teuta të vodhi!", "Teuta hat dich ausgeraubt!"],
  "Besa mantenuta: turbo!": ["Besa kept: turbo!", "Besa u mbajt: turbo!", "Besa gehalten: Turbo!"],
  "Il dordolec rispedisce il malocchio!": ["The dordolec sends the evil eye back!", "Dordoleci e kthen syrin e keq!", "Der Dordolec schickt den bösen Blick zurück!"],
  "Il malocchio torna da te!": ["The evil eye comes back to you!", "Syri i keq kthehet te ti!", "Der böse Blick kommt zu dir zurück!"],
  "Colpito dai cannoni!": ["Hit by the cannons!", "Të goditi topi!", "Von den Kanonen getroffen!"],
  "Blackout! Restano solo i fari": ["Blackout! Only the headlights are left", "Blackout! Mbeten vetëm fenerët", "Blackout! Nur noch die Scheinwerfer"],
  "Luce!": ["Lights!", "Dritë!", "Licht!"],
  "Pozzanghera! Si slitta: evitale": ["Puddle! You'll slide: avoid them", "Pellg! Rrëshqet: shmangi", "Pfütze! Rutschgefahr: weich aus"],
  "Ghiaccio! Si scivola: evitalo o tieni dritto": ["Ice! It's slippery: avoid it or hold straight", "Akull! Rrëshqet: shmange ose mbaje drejt", "Eis! Rutschig: weich aus oder halte geradeaus"],
  "Pupazzo di neve! Rallenta un po'": ["Snowman! Slows you down a bit", "Burrë bore! Të ngadalëson pak", "Schneemann! Bremst dich etwas"],
  "Attento ai ciclisti!": ["Watch out for cyclists!", "Kujdes nga çiklistët!", "Achtung, Radfahrer!"],
  "Rocce dal monte! Guarda il pendio": ["Rocks from the mountain! Watch the slope", "Gurë nga mali! Shiko shpatin", "Steinschlag! Achte auf den Hang"],
  "Fenicotteri! Chi è davanti li sveglia": ["Flamingos! Whoever is ahead wakes them up", "Flamingo! Kush është përpara i zgjon", "Flamingos! Wer vorne fährt, weckt sie"],
  "Cigni! Ti beccano: passa dietro di loro": ["Swans! They peck: pass behind them", "Mjellma! Të çukisin: kalo pas tyre", "Schwäne! Sie picken: fahr hinter ihnen vorbei"],
  "Capre! Ti saltano addosso: passa dietro di loro": ["Goats! They jump on you: pass behind them", "Dhi! Të hidhen përsipër: kalo pas tyre", "Ziegen! Sie springen dich an: fahr hinter ihnen vorbei"],
  "Il carretto delle pannocchie!": ["The corn cart!", "Karroca e misrit!", "Der Maiskolbenwagen!"],
  "Bagnanti! Passa dietro di loro": ["Swimmers! Pass behind them", "Pushues! Kalo pas tyre", "Badegäste! Fahr hinter ihnen vorbei"],
  "Sabbia sulla strada! Frena e fa sbandare": ["Sand on the road! It brakes and makes you skid", "Rërë në rrugë! Frenon dhe të rrëshqet", "Sand auf der Straße! Bremst und lässt dich schleudern"],
  "In acqua! Si riparte dalla riva": ["In the water! Back from the shore", "Në ujë! Rinisesh nga bregu", "Im Wasser! Weiter vom Ufer aus"],
  "Sul traghetto! Taglia la foce del Kir": ["On the ferry! Cut across the Kir estuary", "Në traget! Kaloje grykën e Kirit", "Auf der Fähre! Abkürzung über die Kir-Mündung"],
  "Giù dal traghetto!": ["Off the ferry!", "Poshtë nga trageti!", "Runter von der Fähre!"],
  "Che volo!": ["What a flight!", "Çfarë fluturimi!", "Was für ein Flug!"],
  "Bel salto!": ["Nice jump!", "Kërcim i bukur!", "Schöner Sprung!"],
  "Tornante! Tieni SALTA e sterza: derapata e turbo": ["Hairpin! Hold JUMP and steer: drift and turbo", "Kthesë e fortë! Mbaj KËRCE dhe kthe: rrëshqitje dhe turbo", "Haarnadel! Halte SPRING und lenke: Drift und Turbo"],
  "Tornante! Tieni Spazio e sterza: derapata e turbo": ["Hairpin! Hold Space and steer: drift and turbo", "Kthesë e fortë! Mbaj Space dhe kthe: rrëshqitje dhe turbo", "Haarnadel! Halte die Leertaste und lenke: Drift und Turbo"],
  "Fiammata della Kuçedra!": ["Kuçedra's fire blast!", "Flaka e Kuçedrës!", "Feuerstoß der Kuçedra!"],
  "Ondata! La Kuçedra smuove il lago": ["Wave! The Kuçedra stirs the lake", "Dallgë! Kuçedra trazon liqenin", "Welle! Die Kuçedra wühlt den See auf"],

  /* --- Risultati e coppa --- */
  "Hai vinto!": ["You won!", "Fitove!", "Du hast gewonnen!"],
  "Nuovo record!": ["New record!", "Rekord i ri!", "Neuer Rekord!"],
  "Giro più veloce di sempre!": ["Fastest lap ever!", "Xhiroja më e shpejtë ndonjëherë!", "Schnellste Runde aller Zeiten!"],
  "Rigioca": ["Play again", "Luaj përsëri", "Nochmal"],
  "Annunci pubblicitari": ["Advertisements", "Reklama", "Anzeigen"],
  "Cambia pilota": ["Change driver", "Ndrysho pilotin", "Fahrer wechseln"],
  "Classifica": ["Standings", "Renditja", "Wertung"],
  "Classifica finale": ["Final standings", "Renditja përfundimtare", "Endwertung"],
  "Podio": ["Podium", "Podiumi", "Podium"],
  "Hai vinto la coppa!": ["You won the cup!", "Fitove kupën!", "Du hast den Pokal gewonnen!"],
  "Qualcosa non va:": ["Something went wrong:", "Diçka nuk shkon:", "Etwas ist schiefgelaufen:"],

  /* --- Città: sottotitoli, descrizioni, vittorie --- */
  "La città dalle mille finestre": ["The city of a thousand windows", "Qyteti i një mbi një dritareve", "Die Stadt der tausend Fenster"],
  "Lungofiume, salita al castello, salto dalle mura e vicolo tra le case.": ["Riverside, climb to the castle, jump off the walls and an alley between the houses.", "Buzë lumit, ngjitje në kala, kërcim nga muret dhe rrugicë mes shtëpive.", "Flussufer, Aufstieg zur Burg, Sprung von der Mauer und eine Gasse zwischen den Häusern."],
  "Berat è in festa": ["Berat is celebrating", "Berati feston", "Berat feiert"],
  "Berat a mezzanotte": ["Berat at midnight", "Berati në mesnatë", "Berat um Mitternacht"],
  "Luna piena sulle mille finestre": ["Full moon over a thousand windows", "Hënë e plotë mbi një mijë e një dritare", "Vollmond über tausend Fenstern"],
  "Luna piena, nebbia sul fiume e le mille finestre che si accendono al tuo passaggio.": ["Full moon, fog on the river and a thousand windows lighting up as you pass.", "Hënë e plotë, mjegull mbi lumë dhe dritaret që ndizen kur kalon ti.", "Vollmond, Nebel über dem Fluss und tausend Fenster, die aufleuchten, wenn du vorbeifährst."],
  "Berat ti applaude sotto la luna": ["Berat applauds you under the moon", "Berati të duartroket nën hënë", "Berat applaudiert dir unter dem Mond"],
  "Pogradec nella burrasca": ["Pogradec in the storm", "Pogradeci në stuhi", "Pogradec im Sturm"],
  "La sfida della Kuçedra": ["The Kuçedra's challenge", "Sfida e Kuçedrës", "Die Herausforderung der Kuçedra"],
  "Il lago in tempesta al crepuscolo: la Kuçedra corre con te, manda ondate sul lungolago e fiammate sulla strada.": ["The stormy lake at dusk: the Kuçedra races with you, sending waves onto the lakeside and fire onto the road.", "Liqeni në stuhi në muzg: Kuçedra garon me ty, hedh dallgë mbi breg dhe flakë mbi rrugë.", "Der stürmische See in der Dämmerung: Die Kuçedra fährt mit, schickt Wellen ans Ufer und Feuer auf die Straße."],
  "La tempesta si placa": ["The storm calms down", "Stuhia qetësohet", "Der Sturm legt sich"],
  "La luna diventa verde…": ["The moon turns green…", "Hëna bëhet e gjelbër…", "Der Mond wird grün…"],
  "Il mare al tramonto": ["The sea at sunset", "Deti në perëndim", "Das Meer bei Sonnenuntergang"],
  "Lungomare Vollga, giro nell'anfiteatro romano, salto dalla collina e scorciatoia sulla sabbia.": ["Vollga seafront, a lap inside the Roman amphitheatre, a jump off the hill and a shortcut across the sand.", "Shëtitorja e Vollgës, xhiro në amfiteatrin romak, kërcim nga kodra dhe shkurtore në rërë.", "Vollga-Promenade, eine Runde im römischen Amphitheater, Sprung vom Hügel und Abkürzung über den Sand."],
  "Durrës fa festa sul mare": ["Durrës celebrates by the sea", "Durrësi feston buzë detit", "Durrës feiert am Meer"],
  "Si accendono le luci del lungomare!": ["The seafront lights are switching on!", "Ndizen dritat e shëtitores!", "Die Lichter der Promenade gehen an!"],
  "Il sole tocca il mare...": ["The sun touches the sea...", "Dielli prek detin...", "Die Sonne berührt das Meer..."],
  "La capitale di notte": ["The capital by night", "Kryeqyteti natën", "Die Hauptstadt bei Nacht"],
  "Viale illuminato, giro di piazza Skanderbeg, vicoli del Blloku, traffico agli incroci e salto dalla Piramide.": ["Lit boulevard, a lap of Skanderbeg Square, the alleys of Blloku, traffic at the crossroads and a jump off the Pyramid.", "Bulevard i ndriçuar, xhiro në sheshin Skënderbej, rrugicat e Bllokut, trafik në kryqëzime dhe kërcim nga Piramida.", "Beleuchteter Boulevard, eine Runde über den Skanderbeg-Platz, Gassen im Blloku, Verkehr an den Kreuzungen und Sprung von der Pyramide."],
  "Tirana accende la notte": ["Tirana lights up the night", "Tirana ndez natën", "Tirana bringt die Nacht zum Leuchten"],
  "La città di pietra sotto la pioggia": ["The stone city in the rain", "Qyteti i gurtë nën shi", "Die Stadt aus Stein im Regen"],
  "Salita tra le case-torre, galleria del castello tra cannoni e carri armati, terrazza sotto l'ala dell'aereo, scalinata del bazar e pozzanghere.": ["Climb between the tower houses, the castle gallery among cannons and tanks, a terrace under the plane's wing, the bazaar steps and puddles.", "Ngjitje mes kullave, galeria e kalasë mes topave dhe tankeve, tarraca nën krahun e aeroplanit, shkallët e pazarit dhe pellgje.", "Aufstieg zwischen Turmhäusern, Burggalerie zwischen Kanonen und Panzern, Terrasse unter dem Flugzeugflügel, Basartreppe und Pfützen."],
  "Gjirokastër dopo il temporale": ["Gjirokastër after the storm", "Gjirokastra pas stuhisë", "Gjirokastër nach dem Gewitter"],
  "Arriva il temporale!": ["Here comes the storm!", "Po vjen stuhia!", "Das Gewitter kommt!"],
  "La città sul lago sotto la neve": ["The lake city under the snow", "Qyteti buzë liqenit nën borë", "Die Stadt am See im Schnee"],
  "Via pedonale con le biciclette, traghetto sulla foce del Kir, salto dal ponte di Mesi, salita sotto le mura di Rozafa. Ghiaccio, pupazzi di neve e bufera all'ultimo giro.": ["Pedestrian street full of bikes, a ferry across the Kir estuary, a jump off the Mes Bridge, a climb below the walls of Rozafa. Ice, snowmen and a blizzard on the last lap.", "Rrugë këmbësorësh me biçikleta, traget në grykën e Kirit, kërcim nga Ura e Mesit, ngjitje nën muret e Rozafës. Akull, burra bore dhe stuhi në xhiron e fundit.", "Fußgängerzone voller Fahrräder, Fähre über die Kir-Mündung, Sprung von der Mes-Brücke, Aufstieg unter den Mauern von Rozafa. Eis, Schneemänner und Schneesturm in der letzten Runde."],
  "Shkodër dopo la bufera": ["Shkodër after the blizzard", "Shkodra pas stuhisë", "Shkodër nach dem Schneesturm"],
  "Arriva la bufera! Il traghetto parte prima": ["Blizzard incoming! The ferry leaves early", "Po vjen stuhia! Trageti niset më herët", "Der Schneesturm kommt! Die Fähre legt früher ab"],
  "Il castello di Skënderbeu nella nebbia": ["Skënderbeu's castle in the fog", "Kalaja e Skënderbeut në mjegull", "Skënderbeus Burg im Nebel"],
  "Tornanti di montagna con le rocce che rotolano, bazar stretto in salita, castello sotto l'assedio e salto dalla porta sopra i tetti. All'ultimo giro la nebbia si apre sulla valle.": ["Mountain hairpins with rolling rocks, a narrow uphill bazaar, the castle under siege and a jump from the gate over the rooftops. On the last lap the fog lifts over the valley.", "Kthesa malore me gurë që rrokullisen, pazar i ngushtë përpjetë, kalaja nën rrethim dhe kërcim nga porta mbi çati. Në xhiron e fundit mjegulla hapet mbi luginë.", "Bergserpentinen mit rollenden Steinen, ein enger Basar bergauf, die belagerte Burg und ein Sprung vom Tor über die Dächer. In der letzten Runde lichtet sich der Nebel über dem Tal."],
  "Krujë sopra le nuvole": ["Krujë above the clouds", "Kruja mbi re", "Krujë über den Wolken"],
  "La nebbia si apre!": ["The fog lifts!", "Mjegulla po hapet!", "Der Nebel lichtet sich!"],
  "La notte del 28 Nëntori": ["The night of 28 Nëntori", "Nata e 28 Nëntorit", "Die Nacht des 28. Nëntori"],
  "Festa in piazza coi fuochi sopra il Monumento, lungomare col salto sulla spiaggia, laguna di Narta al buio: i fenicotteri si alzano al passaggio e il ponte di Zvërnec taglia il tornante, ma non ha sponde.": ["A party in the square with fireworks over the Monument, the seafront with a jump onto the beach, the Narta lagoon in the dark: flamingos take off as you pass and the Zvërnec bridge cuts the hairpin, but it has no railings.", "Festë në shesh me fishekzjarre mbi Monumentin, shëtitorja me kërcim në plazh, laguna e Nartës në errësirë: flamingot ngrihen kur kalon dhe ura e Zvërnecit shkurton kthesën, por nuk ka parmakë.", "Fest auf dem Platz mit Feuerwerk über dem Denkmal, Promenade mit Sprung an den Strand, die Narta-Lagune im Dunkeln: Flamingos fliegen auf, und die Zvërnec-Brücke kürzt die Kehre ab, hat aber kein Geländer."],
  "Vlorë festeggia con te": ["Vlorë celebrates with you", "Vlora feston me ty", "Vlorë feiert mit dir"],
  "Ultimo giro: fuochi su tutta Valona!": ["Final lap: fireworks all over Vlorë!", "Xhiroja e fundit: fishekzjarre mbi gjithë Vlorën!", "Letzte Runde: Feuerwerk über ganz Vlorë!"],
  "Il lago di Ohrid nel vento": ["Lake Ohrid in the wind", "Liqeni i Ohrit në erë", "Der Ohridsee im Wind"],
  "Lungolago e campi spazzati dalle raffiche (guarda le foglie e gli spruzzi), porto dei pescatori, tre salti sui canali del Drilon tra i cigni, collina del castello. All'ultimo giro i cigni si alzano in volo.": ["Lakeside and fields swept by gusts (watch the leaves and the spray), the fishermen's harbour, three jumps over the Drilon canals among the swans, the castle hill. On the last lap the swans take flight.", "Bregu i liqenit dhe fusha të fshira nga shtëllungat (shiko gjethet dhe spërkatjet), porti i peshkatarëve, tre kërcime mbi kanalet e Drilonit mes mjellmave, kodra e kalasë. Në xhiron e fundit mjellmat ngrihen fluturim.", "Seeufer und Felder im Sturm (achte auf Blätter und Gischt), Fischerhafen, drei Sprünge über die Drilon-Kanäle zwischen Schwänen, Burghügel. In der letzten Runde fliegen die Schwäne auf."],
  "Pogradec ti applaude dal lungolago": ["Pogradec applauds you from the lakeside", "Pogradeci të duartroket nga bregu i liqenit", "Pogradec applaudiert dir vom Seeufer"],
  "La burrasca rinforza!": ["The gale is getting stronger!", "Furtuna po forcohet!", "Der Sturm wird stärker!"],
  "Ultimo giro: i cigni si alzano in volo!": ["Final lap: the swans take flight!", "Xhiroja e fundit: mjellmat ngrihen fluturim!", "Letzte Runde: Die Schwäne fliegen auf!"],
  "Mattina d'estate nelle Alpi": ["A summer morning in the Alps", "Mëngjes vere në Alpe", "Sommermorgen in den Alpen"],
  "Prati, vette con la neve e il fiume Shala. Capre che attraversano lo sterrato, muli carichi sul bordo, salto davanti alla cascata di Grunas. All'ultimo giro scende il temporale.": ["Meadows, snowy peaks and the Shala river. Goats crossing the dirt road, loaded mules along the edge, a jump in front of the Grunas waterfall. On the last lap the storm rolls in.", "Livadhe, maja me borë dhe lumi Shala. Dhi që kalojnë rrugën e dheut, mushka të ngarkuara anash, kërcim përpara ujëvarës së Grunasit. Në xhiron e fundit zbret stuhia.", "Wiesen, verschneite Gipfel und der Fluss Shala. Ziegen auf der Schotterstraße, beladene Maultiere am Rand, ein Sprung vor dem Grunas-Wasserfall. In der letzten Runde zieht ein Gewitter auf."],
  "Theth suona le campane per te": ["Theth rings the bells for you", "Thethi bie këmbanat për ty", "Theth läutet die Glocken für dich"],
  "Ultimo giro: temporale sulle vette!": ["Final lap: storm over the peaks!", "Xhiroja e fundit: stuhi mbi maja!", "Letzte Runde: Gewitter über den Gipfeln!"],
  "Mezzogiorno d'agosto sul mare turchese": ["An August noon on the turquoise sea", "Mesditë gushti në detin e kaltër", "Augustmittag am türkisblauen Meer"],
  "Lungomare coi bar e gli ombrelloni, bagnanti e carretti delle pannocchie che attraversano, tre salti da un'isoletta all'altra sopra l'acqua bassa, uliveti e Butrinto lontano. All'ultimo giro il tramonto.": ["Seafront with bars and umbrellas, swimmers and corn carts crossing, three jumps from islet to islet over shallow water, olive groves and Butrint in the distance. On the last lap, sunset.", "Shëtitore me bare dhe çadra, pushues dhe karroca misri që kalojnë, tre kërcime nga një ishull te tjetri mbi ujë të cekët, ullishta dhe Butrinti larg. Në xhiron e fundit perëndimi.", "Promenade mit Bars und Sonnenschirmen, Badegäste und Maiswagen, drei Sprünge von Insel zu Insel über flaches Wasser, Olivenhaine und Butrint in der Ferne. In der letzten Runde der Sonnenuntergang."],
  "Ksamil brinda al tramonto": ["Ksamil toasts the sunset", "Ksamili ngre dolli në perëndim", "Ksamil stößt auf den Sonnenuntergang an"],
  "Ultimo giro: tramonto su Ksamil!": ["Final lap: sunset over Ksamil!", "Xhiroja e fundit: perëndim mbi Ksamil!", "Letzte Runde: Sonnenuntergang über Ksamil!"],
  "Sera d'autunno sulla Bistrica": ["An autumn evening on the Bistrica", "Mbrëmje vjeshte mbi Lumbardhin", "Herbstabend an der Bistrica"],
  "Piazza Shadërvan, il ponte di pietra stretto a schiena d'asino, la moschea di Sinan Pasha, salita alla fortezza e discesa in picchiata a tornanti. All'ultimo giro la città si accende.": ["Shadërvan Square, the narrow humpbacked stone bridge, the Sinan Pasha mosque, a climb to the fortress and a steep hairpin descent. On the last lap the city lights up.", "Sheshi Shadërvan, ura e ngushtë e gurit me shpinë, xhamia e Sinan Pashës, ngjitje në kala dhe zbritje e pjerrët me kthesa. Në xhiron e fundit qyteti ndizet.", "Shadërvan-Platz, die schmale Buckelbrücke aus Stein, die Sinan-Pascha-Moschee, Aufstieg zur Festung und steile Serpentinenabfahrt. In der letzten Runde leuchtet die Stadt auf."],
  "Prizren accende le lanterne per te": ["Prizren lights its lanterns for you", "Prizreni ndez fenerët për ty", "Prizren zündet die Laternen für dich an"],
  "Ultimo giro: Prizren si accende!": ["Final lap: Prizren lights up!", "Xhiroja e fundit: Prizreni ndizet!", "Letzte Runde: Prizren leuchtet auf!"],
  "Scirocco e festa in Çamëri": ["Sirocco and celebration in Çamëri", "Shirok dhe festë në Çamëri", "Schirokko und Fest in Çamëri"],
  "Il villaggio di pietra in festa con la vallja çame, gli ulivi, il lungomare e la penisola di Drepano velati dallo scirocco: sabbia sulla strada, salto dalla duna, giro attorno al faro. All'ultimo giro la mareggiata.": ["The stone village celebrating with the vallja çame, olive trees, the seafront and the Drepano peninsula veiled by the sirocco: sand on the road, a jump off the dune, a lap around the lighthouse. On the last lap, the storm surge.", "Fshati i gurtë në festë me valle çame, ullinjtë, shëtitorja dhe gadishulli i Drepanos të mbuluar nga shiroku: rërë në rrugë, kërcim nga duna, xhiro rreth farit. Në xhiron e fundit dallgët e mëdha.", "Das Steindorf feiert mit der Vallja Çame, Olivenbäume, Promenade und die Halbinsel Drepano im Schirokko-Dunst: Sand auf der Straße, Sprung von der Düne, eine Runde um den Leuchtturm. In der letzten Runde die Sturmflut."],
  "La vallja balla per te": ["The vallja dances for you", "Vallja kërcen për ty", "Die Vallja tanzt für dich"],
  "Ultimo giro: mareggiata! Le onde ti spingono verso la laguna": ["Final lap: storm surge! The waves push you towards the lagoon", "Xhiroja e fundit: dallgë! Valët të shtyjnë drejt lagunës", "Letzte Runde: Sturmflut! Die Wellen drücken dich zur Lagune"],

  /* --- Oggetti --- */
  "Lanciala in avanti, esplode su chi tocca": ["Throw it forward, it explodes on whoever it hits", "Hidhe përpara, shpërthen mbi kë prek", "Wirf sie nach vorne, sie explodiert beim Aufprall"],
  "Olio d'oliva dietro di te: chi ci passa gira": ["Olive oil behind you: whoever drives over it spins", "Vaj ulliri pas teje: kush kalon sipër rrotullohet", "Olivenöl hinter dir: Wer drüberfährt, dreht sich"],
  "L'aquila insegue chi ti sta davanti": ["The eagle chases whoever is ahead of you", "Shqiponja ndjek kë është përpara teje", "Der Adler jagt den, der vor dir ist"],
  "Il malocchio vola dritto dal primo": ["The evil eye flies straight to the leader", "Syri i keq fluturon drejt te i pari", "Der böse Blick fliegt direkt zum Ersten"],
  "Ti protegge da un colpo (e dal malocchio)": ["Protects you from one hit (and from the evil eye)", "Të mbron nga një goditje (dhe nga syri i keq)", "Schützt dich vor einem Treffer (und vor dem bösen Blick)"],
  "Tre turbo: tocca OGGETTO per ognuno": ["Three turbos: tap ITEM for each one", "Tre turbo: prek OBJEKT për secilin", "Drei Turbos: tippe für jeden auf ITEM"],
  "Un bunker di cemento spunta dietro di te": ["A concrete bunker pops up behind you", "Një bunker betoni del pas teje", "Ein Betonbunker taucht hinter dir auf"],
  "Una goccia nera cade su chi ti sta davanti": ["A black drop falls on whoever is ahead of you", "Një pikë e zezë bie mbi kë është përpara teje", "Ein schwarzer Tropfen fällt auf den, der vor dir ist"],
  "Palla di neve in avanti: congela per un attimo chi colpisci": ["Snowball forward: briefly freezes whoever you hit", "Top bore përpara: ngrin për një çast kë godet", "Schneeball nach vorne: friert kurz ein, wen du triffst"]
};

/* Regole per i testi composti (con nomi, tempi o numeri). */
var XK_RULES = [
  [/^(.+) \(X\)$/, ["$t1 (X)", "$t1 (X)", "$t1 (X)"]],
  [/^(.+) \(tu\)$/, ["$1 (you)", "$1 (ti)", "$1 (du)"]],
  [/^(.+) \(Pacchetto eroe\)$/, ["$1 (Hero pack)", "$1 (Paketa e heroit)", "$1 (Heldenpaket)"]],
  [/^(.+) \(non disponibile\)$/, ["$1 (not available)", "$1 (jo i disponueshëm)", "$1 (nicht verfügbar)"]],
  [/^Record gara (.+)$/, ["Race record $1", "Rekordi i garës $1", "Rennrekord $1"]],
  [/^Giro migliore a tempo (.+)$/, ["Best time-trial lap $1", "Xhiroja më e mirë me kohë $1", "Beste Zeitfahrrunde $1"]],
  [/^Giro migliore! (.+)$/, ["Best lap! $1", "Xhiroja më e mirë! $1", "Beste Runde! $1"]],
  [/^Giro migliore (.+)$/, ["Best lap $1", "Xhiroja më e mirë $1", "Beste Runde $1"]],
  [/^giro migliore (.+)$/, ["best lap $1", "xhiroja më e mirë $1", "beste Runde $1"]],
  [/^Record (.+)$/, ["Record $1", "Rekord $1", "Rekord $1"]],
  [/^record (.+)$/, ["record $1", "rekordi $1", "Rekord $1"]],
  [/^Tempo (.+)$/, ["Time $1", "Koha $1", "Zeit $1"]],
  [/^Vittorie (\d+)$/, ["Wins $1", "Fitore $1", "Siege $1"]],
  [/^Coppa (\S+): (\d+)° con (\d+) punti$/, ["Cup $t1: $2th with $3 points", "Kupa $t1: i $2-ti me $3 pikë", "Pokal $t1: $2. mit $3 Punkten"]],
  [/^Miglior coppa a (\S+): (\d+)° con (\d+) punti$/, ["Best cup on $t1: $2th with $3 points", "Kupa më e mirë në $t1: i $2-ti me $3 pikë", "Bester Pokal auf $t1: $2. mit $3 Punkten"]],
  [/^Difficoltà: (\S+) \(si cambia dal menu\)$/, ["Difficulty: $t1 (change it from the menu)", "Vështirësia: $t1 (ndryshohet nga menuja)", "Schwierigkeit: $t1 (im Menü änderbar)"]],
  [/^in corso: (.+), gara (\d+)\/4 \(una nuova coppa la sostituisce\)$/, ["in progress: $1, race $2/4 (a new cup replaces it)", "në vazhdim: $1, gara $2/4 (një kupë e re e zëvendëson)", "läuft: $1, Rennen $2/4 (ein neuer Pokal ersetzt ihn)"]],
  [/^gara (\d+)\/(\d+)$/, ["race $1/$2", "gara $1/$2", "Rennen $1/$2"]],
  [/^GARA (\d+)\/(\d+)$/, ["RACE $1/$2", "GARA $1/$2", "RENNEN $1/$2"]],
  [/^GIRO (\d+)\/(\d+)$/, ["LAP $1/$2", "XHIRO $1/$2", "RUNDE $1/$2"]],
  [/^(\d+) giri$/, ["$1 laps", "$1 xhiro", "$1 Runden"]],
  [/^Si parte per (.+)…$/, ["Off to $1…", "Nisemi për në $1…", "Auf nach $1…"]],
  [/^Arrivano i kart: (\d+) di (\d+)$/, ["Karts arriving: $1 of $2", "Po vijnë kartet: $1 nga $2", "Die Karts kommen: $1 von $2"]],
  [/^I kart non arrivano: controlla la connessione e riprova$/, ["The karts can't load: check your connection and try again", "Kartet nuk po ngarkohen: kontrollo lidhjen dhe provo përsëri", "Die Karts laden nicht: Prüfe die Verbindung und versuche es erneut"]],
  [/^(.+) non si è caricato: corri con (.+)$/, ["$1 didn't load: you race as $2", "$1 nuk u ngarkua: garon me $2", "$1 wurde nicht geladen: Du fährst mit $2"]],
  [/^Sei (\d+)°$/, ["You're $1th", "Je i $1-ti", "Du bist $1."]],
  [/^Colpito da (.+)!$/, ["Hit by $1!", "Të goditi $1!", "Getroffen von $1!"]],
  [/^Preso (.+)!$/, ["Got $1!", "E kape $1!", "$1 erwischt!"]],
  [/^Arrembaggio a (.+)!$/, ["Raided $1!", "Abordazh te $1!", "$1 geentert!"]],
  [/^(.+) lancia il malocchio!$/, ["$1 casts the evil eye!", "$1 hedh syrin e keq!", "$1 wirft den bösen Blick!"]],
  [/^(.+)… che bellezza!$/, ["$1… what beauty!", "$1… sa bukuri!", "$1… was für eine Schönheit!"]],
  [/^(.+) ti supera!$/, ["$1 overtakes you!", "$1 të kalon!", "$1 überholt dich!"]],
  [/^(.+) è già al traguardo…$/, ["$1 has already finished…", "$1 ka mbërritur tashmë…", "$1 ist schon im Ziel…"]],
  [/^Colpo a segno! (.+) rallenta$/, ["Direct hit! $1 slows down", "Goditje në shenjë! $1 ngadalësohet", "Volltreffer! $1 wird langsamer"]],
  [/^Visuale: (.+)$/, ["View: $t1", "Pamja: $t1", "Ansicht: $t1"]],
  [/^Avanti: (.+)$/, ["Next: $1", "Tjetra: $1", "Weiter: $1"]],
  [/^Vince (.+)$/, ["$1 wins", "Fiton $1", "$1 gewinnt"]],
  [/^Sfida (.+)$/, ["Challenge $1", "Sfido $1", "Fordere $1 heraus"]],
  [/^Chi sfida (.+)\?$/, ["Who will challenge $1?", "Kush e sfidon $1?", "Wer fordert $1 heraus?"]],
  [/^(.+) · scegli il pilota$/, ["$1 · choose your driver", "$1 · zgjidh pilotin", "$1 · wähle deinen Fahrer"]],
  [/^(.+) è l'avversari[oa]: corri con (.+)$/, ["$1 is your opponent: you race with $2", "$1 është kundërshtari: vrapon me $2", "$1 ist dein Gegner: Du fährst mit $2"]],
  [/^(.+) è il boss di questa sfida: scegli un altro pilota\.$/, ["$1 is the boss of this challenge: choose another driver.", "$1 është bosi i kësaj sfide: zgjidh një pilot tjetër.", "$1 ist der Boss dieser Herausforderung: Wähle einen anderen Fahrer."]],
  [/^(.+): (.+)$/, ["$1: $t2", "$1: $t2", "$1: $t2"]]
];

(function () {
  var LANGS = ["it", "en", "sq", "de"];
  var NAMES = { it: "Italiano", en: "English", sq: "Shqip", de: "Deutsch" };
  function guess() {
    try { var s = JSON.parse(localStorage.getItem("xhiro-lang")); if (LANGS.indexOf(s) >= 0) return s; } catch (e) {}
    var q = new URLSearchParams(location.search).get("lang");
    if (LANGS.indexOf(q) >= 0) return q;
    var n = (navigator.language || "en").slice(0, 2).toLowerCase();
    return LANGS.indexOf(n) >= 0 ? n : "en";
  }
  var lang = guess();
  var idx = function () { return LANGS.indexOf(lang) - 1; };

  function T1(t, depth) {
    if (lang === "it" || !t) return null;
    depth = depth || 0;
    if (depth > 3) return null;
    var d = XK_I18N[t];
    if (d) return d[idx()];
    for (var i = 0; i < XK_RULES.length; i++) {
      var m = t.match(XK_RULES[i][0]);
      if (!m) continue;
      var out = XK_RULES[i][1][idx()].replace(/\$(t?)(\d)/g, function (_, tr, n) {
        var g = m[+n] || "";
        if (!tr) return g;
        var r = T1(g, depth + 1);
        return r == null ? g : r;
      });
      if (out !== t) return out;
    }
    if (t.indexOf(" · ") > 0) {
      var parts = t.split(" · "), changed = false;
      var res = parts.map(function (p) { var r = T1(p, depth + 1); if (r != null && r !== p) { changed = true; return r; } return p; });
      if (changed) return res.join(" · ");
    }
    return null;
  }
  function tr(s) {
    var t = s.trim();
    var r = T1(t);
    return r == null ? s : s.replace(t, r);
  }

  /* Memoria del testo originale italiano per poter cambiare lingua in qualsiasi momento. */
  var orig = new WeakMap(), last = new WeakMap();
  function doText(n) {
    var cur = n.data;
    if (last.get(n) === cur) return;
    orig.set(n, cur);
    var out = tr(cur);
    last.set(n, out);
    if (out !== cur) n.data = out;
  }
  var ATTRS = ["aria-label", "title", "alt"];
  function doAttr(el, a) {
    var cur = el.getAttribute(a);
    if (cur == null) return;
    var key = "__xk_" + a;
    if (el[key + "_last"] === cur) return;
    el[key] = cur;
    var out = tr(cur);
    el[key + "_last"] = out;
    if (out !== cur) el.setAttribute(a, out);
  }
  /* Le pubblicità (annunci di Google, finestra del consenso, annuncio finto di ?adsim) non si traducono. */
  var NOTR = "ins,iframe,.fc-consent-root,.xad-over";
  function skip(el) { return el.tagName === "INS" || el.tagName === "IFRAME" || !!(el.matches && el.matches(".fc-consent-root,.xad-over")); }
  function inAd(n) { var e = n.nodeType === 1 ? n : n.parentElement; return !!(e && e.closest && e.closest(NOTR)); }
  function walk(root) {
    if (root.nodeType === 3) { if (!inAd(root)) doText(root); return; }
    if (root.nodeType !== 1 || root.tagName === "SCRIPT" || root.tagName === "STYLE" || root.tagName === "CANVAS" || skip(root) || inAd(root)) return;
    for (var i = 0; i < ATTRS.length; i++) if (root.hasAttribute(ATTRS[i])) doAttr(root, ATTRS[i]);
    for (var c = root.firstChild; c; c = c.nextSibling) walk(c);
  }
  function retranslateAll(root) {
    (function rw(n) {
      if (n.nodeType === 3) {
        var o = orig.has(n) && last.get(n) === n.data ? orig.get(n) : n.data;
        orig.set(n, o); var out = tr(o); last.set(n, out); if (out !== n.data) n.data = out; return;
      }
      if (n.nodeType !== 1 || n.tagName === "SCRIPT" || n.tagName === "STYLE" || n.tagName === "CANVAS" || skip(n)) return;
      for (var i = 0; i < ATTRS.length; i++) {
        var a = ATTRS[i], k = "__xk_" + a;
        if (!n.hasAttribute(a)) continue;
        var cur = n.getAttribute(a), o2 = n[k] !== undefined && n[k + "_last"] === cur ? n[k] : cur;
        n[k] = o2; var out2 = tr(o2); n[k + "_last"] = out2; if (out2 !== cur) n.setAttribute(a, out2);
      }
      for (var c = n.firstChild; c; c = c.nextSibling) rw(c);
    })(root);
  }
  var mo = new MutationObserver(function (list) {
    for (var i = 0; i < list.length; i++) {
      var m = list[i];
      if (inAd(m.target)) continue;
      if (m.type === "characterData") doText(m.target);
      else if (m.type === "attributes") doAttr(m.target, m.attributeName);
      else for (var j = 0; j < m.addedNodes.length; j++) walk(m.addedNodes[j]);
    }
  });
  function start() {
    document.documentElement.lang = lang;
    walk(document.body);
    mo.observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  }
  if (document.body) start(); else document.addEventListener("DOMContentLoaded", start);

  /* Pulsante lingua nel menu (id tLang): IT > EN > SQ > DE. */
  function label() {
    var b = document.getElementById("tLang");
    if (b) { b.firstChild ? (b.firstChild.data = lang.toUpperCase()) : (b.textContent = lang.toUpperCase()); b.setAttribute("aria-label", "Lingua / Language: " + NAMES[lang]); b.__xk_aria_label_last = b.getAttribute("aria-label"); }
  }
  document.addEventListener("click", function (e) {
    var b = e.target && e.target.closest && e.target.closest("#tLang");
    if (!b) return;
    lang = LANGS[(LANGS.indexOf(lang) + 1) % LANGS.length];
    try { localStorage.setItem("xhiro-lang", JSON.stringify(lang)); } catch (er) {}
    XK.ev("lang_" + lang);
    document.documentElement.lang = lang;
    retranslateAll(document.body);
    label();
  });
  var lt = setInterval(function () { if (document.getElementById("tLang")) { label(); clearInterval(lt); } }, 200);
  XK.lang = function () { return lang; };
  XK.t = tr;

  /* Logo L2 "Il giro" nella schermata di caricamento. */
  var ld = document.querySelector("#loading .logo");
  if (ld) ld.innerHTML = '<img class="xklogo" src="' + XK.LOGO + '" alt="Xhiro Kart">';
})();

