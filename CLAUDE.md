# Xhiro Kart · istruzioni per Claude Code

Gioco di kart in 3D (stile Crash Team Racing) con piloti storici e mitologici albanesi e piste in città albanesi. Si gioca nel browser su PC, telefono e TV. Lavoriamo in **italiano**; i testi del gioco sono in italiano con traduzioni EN/SQ/DE.

Proprietario: Endri Basha. Il gioco pubblicato vive su https://endribasha.com/giochi/xhirokart/ (repository del sito: `endribasha/sito-endribasha`, cartella `public/giochi/xhirokart/`).

## Come è fatto il repository

Il gioco è **un file HTML** di circa 8 MiB (motore three.js, codice, piste e ritratti) più i 18 kart in `dist/kart/` e le canzoni in `dist/musica/`, scaricati quando servono. Per poterlo modificare è diviso in pezzi:

```
src/shell.html            la pagina (HTML + CSS, font incorporati), con i segnaposto <!--SCRIPT:n-->
src/scripts/00-shell-i18n.js   menu esterno e dizionario I18N (IT → EN/SQ/DE)
src/scripts/01-peerjs.js       PeerJS 1.5.4 (MIT), non toccare
src/scripts/02-qrcode.js       qrcode-generator (MIT), non toccare
src/scripts/03-multiplayer.js  modalità TV: lobby, QR, schermo diviso, joystick sul telefono
src/scripts/04-game.js         il gioco (~29.000 righe: three.js + motore + piste + piloti + oggetti)
src/scripts/05-sw.js
src/scripts/06-ads.js          pubblicità Google AdSense, spenta finché non c'è l'ID (guida: docs/pubblicita.md)
src/manifest.json         elenco script e asset
assets/                   file binari estratti dalle stringhe base64 (kart .glb, ritratti .webp, ...)
tools/build.py            ricompone dist/index.html e dist/pad/ (app Xhiro Pad) e controlla il limite di 25 MiB
tools/split.py            fa il contrario: da un HTML intero ricrea src/ e assets/
tools/kart/               strumenti per i modelli dei kart (vedi sotto)
tools/pad/                icona dell'app Xhiro Pad (icon.svg → assets/pad/*.png con icons.py)
tests/play.py             prova automatica con screenshot (anche studio.py, faces.py)
tests/tv.py               prova TV + 2 telefoni (serve un server PeerJS locale)
tests/avvio.py            tempi di avvio e byte scaricati, con rete e processore rallentati
tests/kart.py             kart a richiesta: gara, coppa, TV a 4, rete lenta, file che mancano
tests/perf.py             fluidità: avvio, shader in gara, picchi, triangoli
docs/                     brief e note di progetto
```

Nel codice ogni file binario compare come `__ASSET__percorso__` (relativo ad `assets/`): `build.py` lo sostituisce con il base64. Esempio: i ritratti `assets/04-game/scelta/<id>.webp`. I kart dei piloti (`assets/04-game/karts/<id>.glb`) invece vengono copiati in `dist/kart/`.

**Flusso di lavoro**
1. Modifica `src/scripts/04-game.js` (o gli asset).
2. `python3 tools/build.py` → `dist/index.html` (il gioco) e `dist/pad/` (app Xhiro Pad per i telefoni-joystick: pagina ~220 KiB, manifest, service worker, icone).
3. Prova: apri `dist/index.html` nel browser (doppio clic) oppure `python3 tests/play.py --pilot genti --track tirana --close --gpu`.
4. Guarda gli screenshot prima di dire che una modifica grafica è fatta.

Se l'utente porta un HTML intero modificato altrove (es. ChatGPT): `python3 tools/split.py file.html`, poi `git diff` per vedere cosa è cambiato.

## Regole

- **Limite di peso: 25 MiB** per file (Cloudflare). Dall'1/1/2027 `dist/index.html` è a 8,28 MiB (kart fuori dalla pagina) (i nuovi kart pesano 250–540 KB l'uno; tolti 54 file non più usati e i kart di Hija e Shtriga). Leve se servisse spazio: `tools/kart/slimtex.py` (texture dei kart), meno triangoli sui kart più pesanti (Nora 1063 KB, Zana, Qemali, Genti, Shote), ritratti più leggeri.
- **Modelli 3D**: solo quelli dell'utente (Meshy o Higgsfield) o disegnati nel codice. Mai modelli di altri autori, neanche gratuiti con licenza libera.
- **Pubblicare sul sito solo con l'ok esplicito dell'utente.** Per pubblicare: copia `dist/index.html` in `sito-endribasha/public/giochi/xhirokart/index.html` e anche `manifest.json`, `sw.js` e le 4 icone (`icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `apple-touch-icon.png`) di `dist/`, più **le cartelle intere** `dist/pad/` (app Xhiro Pad) e `dist/scarica/` (pagina con le due app) e `dist/musica/` (canzoni) e **`dist/kart/` (i kart: senza, il gioco non parte)** in `.../xhirokart/`, commit e push su `main` (Cloudflare pubblica in 2–3 minuti).
- Niente chiavi API in chat o nel repository.
- Generazioni a pagamento su Higgsfield: stimare i crediti e chiedere conferma prima.
- Non aggiungere personaggi o marchi protetti.

## Cose da sapere sul codice (04-game.js)

Il codice viene da un bundle esbuild con nomi corti (minificati) più aggiunte leggibili fatte a mano (da Claude e da ChatGPT). Nomi utili:

- `ZB` = elenco piloti (`id, name, profile, st{speed,accel,turn,weight}, sup{name,it,desc}, col, mapCol`); le super stanno nella funzione con lo `switch` su `def.id`.
- `xkSigle` = kart `.glb` in `dist/kart/` (id: sigla); `xkScelta` = ritratti; `hY[id]` = kart caricato (`root`, `meta`).
- `U3(id)` costruisce il kart per la gara. Due famiglie di kart:
  - **kart "motion"** (dal 12/12/2026 tutti e 18): attributo di vertice `_motion` (byte 0 = tipo, 3 = ruota; byte 3 / 64 = indice ruota 0–3) e `meta.motion.wheels[{x,z,r,cy,front}]`. ChatGPT ha aggiunto le **gomme rigide** (`stationarySurface` toglie i triangoli delle gomme scansionate, `xkRigidTyre` + `xkBuildAxles` mettono 4 gomme procedurali uguali, in InstancedMesh).
  - **kart "meshypair"** (`meta.meshypair`: oggi nessuno; erano Boletini e Bukura prima dei modelli nuovi): ruote come nodi separati nel .glb (`meta.wheels[].node`). Il codice c'è ancora.
  - Kart senza ruote: se `meta.motion.wheels` non ha 4 ruote, `xkBuildAxles` non mette gomme. Oggi solo Baba Tomor (slitta). Il codice per i kart che volano (`hover: true` in `ZB`) resta, anche se Shtriga non c'è più.
- `applyTourHead` / `tourHeadFit` e la correzione testa di Genti spostano vertici per indice e riconoscono la mesh dal **numero di vertici** (es. Genti 40938). Se cambi la geometria di un kart, queste correzioni smettono di funzionare: vanno rifatte o tolte. Per i piloti in `XK_RAW` (vedi sotto) sono spente.
- `portraitMarks[id] = [cx, occhi, mezza larghezza testa, span]` in unità dell'altezza del modello: centro della testa per l'ombreggiatura del viso (`faceProfile`) e inquadratura dei ritratti del menu (`J3`). Da rimisurare quando cambia un modello.
- Oggetti: `go` (nomi e suggerimenti), `CY` (tabelle di estrazione per posizione), icone 2D in `Rt`, modelli 3D in `Ut()` e `XKmelon/XKvan/XKshoe`.
- Luce e notte: ogni pista ha la sua funzione di ambiente; la notte è il valore `night` (0–1) che mescola i preset `RD` (giorno) e `fI` (notte) con `A.setEnv(...)`. Tirana è sempre di notte; Prizren si accende all'ultimo giro; ci sono anche Berat a mezzanotte e Pogradec nella burrasca.
- Ponti per test e multiplayer: `window.__game` (stato, `race`, `camC`), `window.__xkCore` (`ZB`, `start(modo, indicePilota, difficoltà, pista)`, `menu()`), `?unlock` sblocca i piloti a pagamento, `?bot` autopilota, `?tv` modalità TV, `?mptest=4` prova schermo diviso senza rete.

## Lavori fatti il 10/12/2026 (ramo `ruote-luci`)

1. **Ruote uguali per tutti i 20 kart** — fatto. Una sola gomma disegnata nel codice (`xkTyre`: gomma nera a tasselli, cerchio dorato a 5 razze con una razza rossa per vedere il verso, mozzo rosso), stessa misura nel mondo per tutti: `XK_TYRE = {r: .45, w: .40}`. `xkBuildAxles(root, ws, scala, strip, f)` toglie le gomme dei modelli (`stationarySurface`, misurando nello spazio del kart anche per le mesh quantizzate) e mette 4 gomme istanziate. I kart meshypair (Isa Boletini, E Bukura e Dheut) nascondono i loro nodi ruota e usano le stesse gomme.
   - Gomme dei modelli più grandi del dato: `XK_STRIP` allarga la zona da svuotare (raggio, larghezza); dal 12/12 solo Genti.
   - Ruote del modello fuori posto: `XK_WFIX` (dal 12/12 vuoto: le ruote dei modelli nuovi sono misurate nel .glb).
2. **Ruote che girano bene** — fatto. Rotazione = strada / raggio, con passo massimo di 0,40 rad per fotogramma (`XK_TYRE.maxStep`, sotto metà distanza tra le razze: niente effetto diligenza all'indietro) e una "scia" (disco semitrasparente sopra le razze) che compare tra 14 e 34 m/s (`blurFrom`, `blurTo`). Sterzo sulle anteriori (0,42 × sterzo).
3. **Luce dei kart al buio** — fatto, **da confermare con l'utente** (non ha mandato lo screenshot: "al contrario" è stato interpretato come "di notte i kart devono avere i fari davanti ed essere leggibili"). Nelle piste buie (luminanza della nebbia sotto ~0,15) ogni kart accende due fari e una pozza di luce sulla strada davanti (`xkLamps`), più una luce di riempimento dalla telecamera (`xkFill`, 0,6 × notte). Di giorno non cambia nulla. Se l'utente intendeva altro: chiedere lo screenshot e rivedere `xkLamps`/`xkFill`.

Strumenti di prova aggiunti: `tests/studio.py` (tutti i kart su fondo neutro da 3 lati; `--close` ruote da vicino; `--ring --track tirana` luce di una pista tutto intorno). Ponte di debug `window.__xkDebug = {Gt, U3, hY, karts}`.

## Piloti nuovi (12/12/2026, ramo `ruote-luci`)

L'utente ha dato una cartella Drive ("piloti") con lo zip di una vecchia versione del gioco (piloti più puliti di quelli di allora, tranne Genti e Drangue) e 13 GLB Meshy originali a 4K. Richiesta: prendere dallo zip **solo i piloti**, migliorarli con i GLB, **senza cambiare la struttura dei piloti** (id, statistiche, ordine, super uguali).

Da dove viene ogni kart oggi (`assets/04-game/karts/`):
- **13 dai GLB Meshy 4K** (texture rifatta con la testa più grande, vedi `tools/kart/meshy2kart/README.md`): alipasha, babatomor, boletini, bukura, drangue, jovanbregu, kostandini, kulshedra, mamica, ollga, skenderbeu, tereza, teuta.
- **4 dalla vecchia versione** (GLB estratti dal suo `index.html`, uguali byte per byte): nora, qemali, shote, zana (c'era anche shtriga, poi tolta).
- **Genti**: invariato. (Hija e Shtriga sono stati tolti dai piloti più tardi lo stesso giorno, vedi sotto.)

Confronto fatto in gioco (`tests/faces.py --html`): i visi attuali di allora (disegni proiettati, teste deformate) erano peggio dei vecchi; i GLB 4K sono i più puliti. Testa nella texture ×3 (`hs`) invece di ×2: occhi e bocca un po' più nitidi, stesso peso.

Nel codice:
- `XK_RAW` (insieme degli id sopra, tranne Genti): per loro niente `applyTourHead`, niente disegno del viso, niente costume, niente viso illustrato, niente scialle di Shote.
- Svuotati (il codice resta, i dati no): `extraFaceData`, `extraFaceTex`, `xkCostume`, `costumeMaps`, `tourHeadFit`, `XK_ART_FACE`, `jovanPaintSrc`, `XK_WFIX`. Tolti 54 file non più usati (`images/src*.webp`, `other/w*.bin`, `other/asset-2..17.bin`, `asset.webp`, `asset.bin`, `bukura-viso.webp`, `teuta-viso.webp`). Le illustrazioni originali restano in `docs/arte/`.
- `portraitMarks` rimisurati per tutti i kart nuovi (`meshy2kart/measure.py`; per i 5 vecchi: `tools/kart/unmeshopt.mjs` e poi `measure.py`).
- Baba Tomor è una slitta: niente ruote, come nella vecchia versione.

Verifiche fatte: `faces.py` (20 visi, anche ritratti del menu), `studio.py --close` (ruote di Mamica, Ollga, Teuta, Kostandini, Shote, Nora), `play.py` (Shtriga, Baba Tomor, Teuta, Nora a Tirana): nessun errore JavaScript.

Da sapere:
- I ritratti di riserva `YY` (`images/<id>.webp`) disegnano ancora i modelli di prima (si vedono solo se un kart non si carica).
- **Da confermare con l'utente** dopo che ha provato il gioco. Il commit precedente con la prova Blender su Teuta è superato (Teuta ora viene dal GLB 4K).

## Fluidità, TV e app Xhiro Pad (12/12/2026, ramo `ruote-luci`)

Richiesta dell'utente: togliere Hija e Shtriga; poi qualità grafica e soprattutto giocabilità: niente scatti, collegamento perfetto con la TV, un'app per il telefono-joystick senza ritardi.

**Piloti: 18.** Tolti Hija e Shtriga (`ZB`, `x3`, `YY`, `portraitMarks`, `XK_RAW`, kart e ritratti in `assets/`). I boss che li usavano ripiegano su `XKB`. Salvataggi vecchi: con `rosterV < 2` si cancellano `xhiro-char` e `xhiro-cup3` (indici dei piloti cambiati).

**Qualità automatica** (in `M3`):
- `xkGpuLevel` sceglie il livello dalla GPU: TV (`XK_TV`, dallo user agent) e GPU deboli o software → `bassa` (niente ombre); telefoni, Mali/Adreno e Intel HD → `media`; il resto → `alta` (composer con bloom e MSAA). `?q=alta|media|bassa` lo forza (i test usano `--q alta`, altrimenti senza GPU partirebbero in bassa).
- Risoluzione = tetto del livello × `P.scale` (`xkRes`, `A.setScale`). In gara `xkAdapt` cambia solo la scala (0,5–1) guardando gli fps: **niente cambi di livello in gara**, perché ombre e bloom ricompilano tutti gli shader (prima: secondi di blocco a metà gara). Il livello scende solo nel titolo o nella scelta del pilota, dopo due misure lente. Con lo schermo diviso `xkAdapt` è spento.

**Niente shader compilati a metà gara**:
- `xkWarm` (alla fine di `wA`, durante il volo d'inizio) compila tutta la scena con `compileAsync` (con `KHR_parallel_shader_compile` non ferma il disegno), sul bersaglio giusto (`A.sceneTarget()`: il buffer del composer in alta, lo schermo altrimenti).
- `P.warm()` (sistema oggetti `m3`) aggiunge un gruppo nascosto con un esemplare di ogni oggetto lanciabile (bomba, aquila, occhio, macchia, bunker, pozione, neve, maledizione, goccia, bambola, melone, furgone, scarpa) e dei materiali degli scudi: `compile()` attraversa anche gli oggetti invisibili. Le varianti d'ombra si compilano solo disegnando: l'esemplare passa 0,5 s accanto al pilota in scala 1e-4.
- `xkFill` (luce di riempimento) resta sempre accesa con intensità 0 di giorno: accenderla e spegnerla cambiava il numero di luci e ricompilava tutto (ultimo giro di Prizren).

**Meno triangoli** (`tests/perf.py`, Tirana in alta: da 783 mila a 539 mila per fotogramma, ombre comprese):
- `xkTyre` 1400 triangoli (era 2320); oltre 30 m `xkTyreLo` (~130, senza ombra) con `B.lod(cam, viste)`: con lo schermo diviso conta la telecamera più vicina.
- Le gomme si disegnano solo se il kart è inquadrato (sfera di contenimento fatta a mano; prima `frustumCulled` era spento).
- Cibo sulla pista: `other/f.bin` 518 triangoli e `f-2.bin` 479 (solo gli indici: `tools/kart/pickups.mjs`).

**Due app installabili** (PWA, ognuna con la sua icona e il suo service worker): **Xhiro Kart** (il gioco, `dist/manifest.json` + `dist/sw.js`, icone in `assets/app/` dallo stemma `badge-512.png`) e **Xhiro Pad** (solo joystick, `dist/pad/`, icona `tools/pad/icon.svg`). Icone: `python3 tools/pad/icons.py`. Pagina per scaricarle: `src/scarica.html` → `dist/scarica/` (https://endribasha.com/giochi/xhirokart/scarica/). `src/scripts/05-sw.js` (nel gioco e nel pad) registra il service worker, aggiunge "📲 Installa l'app" nel menu del gioco e con `?installa` mostra la schermata d'installazione (Android: tasto Installa; iPhone: istruzioni Condividi → Aggiungi alla schermata Home). Prima il gioco chiedeva `sw.js` che sul sito non c'era: Chrome lo installava come semplice collegamento al sito.

**TV e telefono**: tutto in `docs/modalita-tv.md` (canale veloce senza ritrasmissioni, ping, ricollegamento, codice TV fisso, l'IA guida se il telefono si scollega). App **Xhiro Pad**: PWA costruita da `tools/build.py` in `dist/pad/` (manifest, service worker, icone in `assets/pad/` da `tools/pad/icons.py`). Scelta PWA e non app nativa: la TV è un browser e il collegamento resta WebRTC, un'app nativa non toglierebbe ritardo; se serve il Play Store si impacchetta la PWA (TWA).

**Prove**:
- `tests/tv.py --peerjs <peerjs> [--chrome /opt/pw-browsers/chromium]`: TV + 2 telefoni con un server PeerJS locale, 14 controlli (ultimo giro: tutti riusciti).
- `tests/perf.py`: avvio, shader compilati in gara, picchi, triangoli e chiamate per fotogramma.
- Nei contenitori senza GPU: Playwright vuole `--chrome /opt/pw-browsers/chromium`; per WebRTC `--disable-features=WebRtcHideLocalIpsWithMdns`; il server PeerJS va avviato con `--host 127.0.0.1` (niente IPv6).

Immagini dei piloti nella seconda cartella Drive: sono schizzi (vista davanti, lato, dietro) degli stessi kart di oggi per Drangue, Bukura, Genti, Boletini, Jovan, Ollga e Skenderbeu; per Nora, Shote e Zana mostrano un design diverso (servirebbe un modello 3D nuovo, a pagamento). Non usate nel gioco: utili come ritratti del menu quando ci saranno per tutti i 18.

Da fare: provare su TV e telefoni veri (anche 4G); Prizren è la pista più pesante (~740 mila triangoli per fotogramma in alta).

## Visi dei piloti (11/12/2026)

> **Superato il 12/12/2026** (vedi "Piloti nuovi"): i disegni dei visi, i costumi e i visi illustrati non sono più usati e i loro dati sono stati tolti. Restano descritti qui per sapere come funzionava il codice, che c'è ancora.

Come sono fatti: la testa 3D di ogni kart (scansione Meshy) ha sopra un **disegno del viso proiettato** dal davanti (`extraFaceData[id]`: immagine `images/src-*.webp` + maschera per vertice `other/w-*.bin`; Jovan usa `asset.webp` con una proiezione sua). I ritratti del menu **non** sono i file `images/<id>.webp` (quelli sono solo una riserva se un kart non si carica): li fotografa `J3` dai modelli 3D all'avvio.

Fatto:
- Ritratti del menu: prima venivano fotografati prima che i disegni dei visi fossero caricati, e uscivano senza viso (Kostandini bianco, occhiali di Ollga storti, Jovan pieno di macchie). Ora `xkFacesReady()` aspetta i disegni prima di `J3`.
- Stessa inquadratura per tutti i ritratti: la distanza segue la larghezza del viso (`portraitMarks[id][2]`), non vele o baldacchini.
- Il disegno del viso si sfuma dove la testa gira di lato (`xkpDir`, prodotto vettoriale degli assi di proiezione): niente macchie stirate su guance, orecchie e nuca.
- Teuta: tolto il disegno (era fuori posto, il viso del modello è più pulito); tolti anche i suoi file (`src-13.webp`, `w-13.bin`).
- Shtriga: punto degli occhi corretto (`portraitMarks.shtriga` .78 → .855), il ritratto non taglia più la testa.

Resta (serve un modello o un disegno nuovo):
- **Jovan Bregu**: il disegno del viso è girato di 3/4 mentre la testa 3D guarda avanti, e la texture del modello ha macchie scure sulla guancia. Si sistema solo con un nuovo disegno frontale allineato o un nuovo modello.
- Da decidere con l'utente: Kostandini ha la pelle grigio-azzurra (fantasma, voluto?).
- Isa Boletini ed E Bukura e Dheut (kart meshypair) non usano il disegno del viso: va bene così oggi, ma il loro stile è un po' più semplice.

### Visi dalle illustrazioni dell'utente (gratis, senza modelli nuovi)

L'utente manda per ogni pilota illustrazioni nello stesso stile (vista frontale + 3/4) oppure un video a 360° del kart (si usa il fotogramma frontale: `ffmpeg -i video.mp4 -vf "select=lt(n\,1)" -vsync 0 fronte.png`). Originali in `docs/arte/<id>/`. La vista frontale diventa il viso in gara: `XK_ART_FACE[id]` in `04-game.js` (immagine `images/<id>-viso.webp`, 512 px, ritaglio con ovale morbido nell'alfa) proiettata dal davanti sulla testa 3D da `xkArtFace`, per entrambe le famiglie di kart (meshypair e motion).
- La proiezione vale solo dentro un volume della testa calcolato dagli occhi (centro dietro la punta del naso) e dove la superficie guarda avanti: niente visi sulle vele o sugli schienali dietro la testa. (Non usare `faceProfile` per questo: per Teuta il suo centro è mezza unità dietro il viso.)
- Allineamento: occhi (`eyes` in pixel, `model` in unità del modello). Se la bocca del modello non è dove la mette l'illustrazione, si aggiungono `mouth`/`mmouth` e `fit` (0 = solo occhi, 1 = bocca esatta: affine su 3 punti).

Fatti: **E Bukura e Dheut** (illustrazione, 2 punti), **Teuta** (fotogramma del video, 3 punti, fit 1).

**Prova Blender su Teuta (12/12/2026, da confermare con l'utente):** il viso di Teuta non è più proiettato da `XK_ART_FACE` ma dipinto nella texture del suo .glb. In Blender (bpy headless) le isole UV della testa sono state ingrandite ×1,7 e ripacchettate (testa 348 px invece di 218), la vecchia texture ricotta nella nuova disposizione e il viso illustrato composto con la stessa proiezione di `xkArtFace` (posizioni dei vertici prese dal gioco, dopo `tourHeadFit`). Geometria e ordine dei vertici invariati (si sostituiscono solo TEXCOORD_0 e l'immagine, **senza** `reorder`). Texture 1024 WebP q62. Risultato: quasi uguale a prima, +27 KiB. Il vero guadagno arriverebbe dai GLB originali di Meshy (texture molto più dettagliate). Se l'utente non la vuole: `git revert` di questo commit. `teuta-viso.webp` resta in assets come sorgente.

Come aggiungere un pilota:
1. `python3 tools/visi/viso.py <fronte.png> <id> --crop X0 Y0 LATO --oval CX CY RX RY` (pixel dell'immagine; ovale fronte–mento e guancia–guancia, senza sfondo ai lati del collo). Anteprima in `tests/out/<id>-viso.png`.
2. Misura occhi e bocca nell'immagine (ritaglio ingrandito con griglia) e nel modello: vista frontale ortografica della testa con griglia (script `ortho.py` usato nella PR: camera con fov 1° da lontano, coordinate del modello). Se il rapporto occhi–bocca/distanza occhi differisce (Teuta 0,53 nel modello contro 0,67 nel video), usa la bocca con `fit:1`.
3. Se il pilota aveva un vecchio disegno `extraFaceData[id]`, toglilo (con i suoi `src-*.webp` e `w-*.bin`): recupera più peso di quanto costa il viso nuovo (~17–22 KB).
4. Controlla con `tests/faces.py --ids <id>` (anche `--track tirana`), il ritratto del menu e `tests/play.py --pilot <id> --close`.

Ritratti del menu illustrati (`docs/arte/bukura/ritratto-menu-192.webp`): pronti ma **non** collegati. Si mettono solo quando ci sono tutti e 18 (un ritratto illustrato tra 17 fotografati stona); allora sostituiscono i ritratti di riserva `YY` (stesso peso) e `J3` va saltato.

Prova: `python3 tests/faces.py --portraits` (testa da vicino: fronte, 3/4, profilo, + ritratto 2D di riserva); `--track tirana` per la luce di notte; `--html altro.html` per confrontare due versioni.

Da fare dopo: provare su PC vero e TV (fluidità con i fari su 8 kart e in split screen: la luce di riempimento segue solo la telecamera principale), valutare se i fari vanno anche sui kart IA lontani.

## Musica, tasti e notte (12/12/2026)

- **Musica per città** (SUPERATA il 23/12, vedi «Musica») (in `04-game.js`, audio sintetizzato): `xkSongs` (1 Veriu: çifteli a tremolo e bordone; 2 Polifonia e Jugut: iso + seconda voce + voce guida con formanti; 3 Valle 9/8: zurna, tupan, basso; 4 Napolon: ballo cittadino in 2/4 con clarinetto, fisarmonica a contrattempo e basso um-pa, melodia originale), `xkMusic()` sequencer, `xkSongFor(id)`: Scutari/Theth → Veriu; Argirocastro/Valona/Ksamil/Gumenica → Polifonia; Prizren/Pogradec/Kruja → Valle; Tirana/Durazzo → Napolon; le altre (Berat) la canzone originale 7/8. Ascolto offline: `tests/out/musica-*.mp3`.
- **Tasti PC**: C (o L) = super, V = cambia telecamera (prima C faceva tutte e due).
- **Scelta del pilota**: vedi «Schermata di scelta del pilota» più sotto (solo quadratini).
- **Notte**: in `setEnv` un fattore k dalla luminanza della nebbia abbassa emisfera (×1−0,5k) e luna (×1−0,6k) e alza un po' il bloom (`xkBloom`); `xkFill` 0,4. FOV in boost più stretto (+3,5).

## Statistiche anonime (12/12/2026)

- Nel gioco e nel Pad (in fondo a `05-sw.js`): `window.__xkT(tipo, dati)` manda a `/api/xk` del sito con `sendBeacon`. Tipi: `visit` (dispositivo, sistema, fonte: utm_source o app Instagram/Facebook/TikTok o referrer, utm_campaign, chi torna, app installata, ora locale, lingua), `race` e `finish` (dal gioco: modalità, pista, pilota, posizione, tempo), `ping` (secondi con la pagina visibile, ogni 2 min e quando si nasconde), `ev` (tutti gli `XK.ev`, es. `pack_view_*`).
- Spento in locale (`file://`), con `navigator.webdriver` (test) e con `?bot`, `?mptest`, `?nostat`. Acceso su https e su localhost.
- Lato server: `sito-endribasha/worker/xkstats.js`, Durable Object `XkStats` con SQLite (sessioni + eventi, 400 giorni). Cruscotto: `https://endribasha.com/api/xk-stats?chiave=<ADMIN_TOKEN>` (`&giorni=7|30|90|365`, `&formato=csv`). Prova locale: `npx wrangler@4 dev` con una copia del worker (vedi la cronologia della sessione) e `vars.ADMIN_TOKEN`.
- Informativa aggiornata in `sito-endribasha/src/pages/privacy.astro`.

## Donazioni (12/12/2026)

- Tasto "❤️ Sostieni il gioco" nel menu (in `05-sw.js`, `window.__xkDona`): finestra "Manda quanti soldi vuoi per sostenere il gioco" con link a https://paypal.me/endribasha. Eventi statistiche: `dona_apri`, `dona_paypal`. Testi tradotti in `00-shell-i18n.js`; i tasti con emoji mettono il testo in uno `<span>` così la traduzione lo trova (anche "Gioca in TV" e "Installa l'app").

## Piloti a pagamento con codice (12/12/2026)

- Skënderbeu, Teuta e Ismail Qemali (`XK.PAID`) bloccati: nel riquadro del pilota il tasto "🔓 Sblocca con 1 €" apre `window.__xkUnlock` (in `05-sw.js`): donazione su https://paypal.me/endribasha/1EUR (nella nota il nome del pilota) e campo per il codice.
- Endri crea i codici dal cruscotto `/api/xk-stats?chiave=…` (sezione "Codici"): `XK-<S|T|Q|A>-XXXX-FIRMA`, A = tutti e 3, firma HMAC con `ADMIN_TOKEN`; ogni codice vale su un solo dispositivo (il primo che lo usa: il gioco manda `XK` dev, numero a caso in `xhiro-dev`); dal cruscotto «libera» lo slega per un telefono nuovo. Il gioco li controlla con `XK.redeem` → `POST /api/xk-codice` e salva i piloti in `xhiro-owned`. Serve aprire il gioco dal sito (non dal file).

## Pubblicità Google AdSense (13/12/2026)

Richiesta dell'utente: un annuncio a ogni gara e un banner piccolo e fisso nel menu, in Xhiro Kart e in Xhiro Mali. Tutto in `docs/pubblicita.md` (come funziona, cosa deve fare Endri su AdSense, cosa fare quando arrivano gli ID).
- Modulo `XAD` in `src/scripts/06-ads.js` (lo stesso testo è dentro `xhiro-mali/src/index.html`: se lo cambi, cambialo in tutti e due). ID editore `ca-pub-6049267091457261` già inserito, ma **spento** finché `ADS.accese` è `false` (da mettere a `true` con `ADS.menuSlot` quando Google ha approvato il sito e il messaggio di consenso è pubblicato); poi acceso solo su endribasha.com; con `?adtest` sempre; spento su TV e console (`XK_TV` ripetuto nel modulo) e con `?noads`. `?adsim` = annunci finti per le prove. Non c'è nell'app Xhiro Pad.
- Fine gara: in `U(S)` (fabbrica della UI) lasciare `results` o `cup` chiama `XAD.brk("gara")`, tranne con i telefoni-joystick (`window.__mp.active`). Menu: `U("title")` chiama `XAD.menu(B.title, "", "rlc")` (banner 320×50 in basso a destra, lontano da pulsanti e testi; con il banner `<html>` ha la classe `xad-m` e sul telefono `#recLine.hint` sparisce).
- Durante l'annuncio: `nw` esce subito se `XAD.hold`; `XAD.onHold` sospende l'AudioContext (`i.ctx`), assegnato nel primo `nw`. `setSfx`/`setMusic` passano l'audio a `XAD.sound`.
- i18n: «Annunci pubblicitari» tradotto; il traduttore salta `ins`, `iframe`, `.fc-consent-root` (messaggio del consenso di Google), `.xad-over`.
- Prova fatta: banner a 740×360, 844×390, 1366×768 (in portrait resta nascosto); gara con `?adsim&bot&speed=8&autostart`, «Rigioca» → annuncio finto, gara ferma e audio sospeso per 4 s, poi riparte; nessun errore JavaScript.
- Sito (pubblicato il 13/12/2026, commit bee3b9a di `sito-endribasha`): tag meta di verifica AdSense in `src/layouts/Base.astro`, `public/ads.txt` con l'ID, informativa aggiornata. Dal 13/12/2026 (commit 876eb99 del sito) Xhiro Kart sul sito è la versione del ramo `ruote-luci`, con il modulo spento, il Pad con i pedali per Mali e il blocco «solo online».

## Xhiro Pad anche per Xhiro Mali (13/12/2026)

La modalità TV di Xhiro Mali usa questa stessa app Xhiro Pad (stesso protocollo e stesso codice TV). Se la lobby ha `g:'mali'`, il Pad mette la classe `g-mali`: spariscono sterzo, SALTA, OGGETTO, SUPER e il tasto dei modi, e restano due pedali grandi (`.mbrk` = FRENO, bit 1; `.mgas` = GAS, bit 2 come SALTA). Con `m.txt` nel messaggio `st` il Pad mostra quel testo in alto (Mali non ha giri). **Per giocare a Mali in TV va pubblicato anche `dist/pad/` di Kart**: il Pad oggi sul sito mostrerebbe i tasti di Kart (SALTA farebbe da gas).

## Solo online (13/12/2026)

Richiesta dell'utente: niente gioco scaricato senza pubblicità, solo gioco connesso. In cima a `05-sw.js` (solo nel gioco, non nel Pad) il gioco si blocca se non è aperto da endribasha.com (o localhost, 127.0.0.1, test con `navigator.webdriver`): una copia salvata (file://) o su un altro sito mostra solo «Apri il gioco» con il link al sito. Il service worker (`GAME_SW` in `tools/build.py`) non salva più la pagina: l'app installata senza rete mostra «Serve la connessione a internet» con «Riprova». Il doppio clic su `dist/index.html` non basta più per provarlo: server locale o test. Stesso testo in `xhiro-mali/src/index.html`.

## Grafica delle piste e scelta della città (22/12/2026)

Richiesta dell'utente: qualità 3D di tutto, piste molto più belle, nella scelta della pista le immagini di Xhiro Mali, controllo di ruote e oggetti.

- **Scelta della pista**: `xkCitta` (14 dipinti di Mali, 1008×432 WebP in `assets/04-game/citta/`, `valona` = `vlore` di Mali) con `xkCittaX` (punto da inquadrare in %). Usati nelle carte `.city` (`<img>` + tracciato `xkAtlasStamp`), nella schermata di caricamento (`#loading.viaggio`, variabile CSS `--citta`) e nella lobby TV (`.mcity`). Le vecchie funzioni `poster()` restano ma non si usano.
- **Interruttore** `XKDT.on`: falso in qualità `bassa` (niente dettagli negli shader, cornici, ciuffi).
- **Scenario**: `xkDetail(B, modo)` aggiunge pietre, tegole, legno, foglie, intonaco riconoscendo colore e pendenza; il modo si sceglie dal nome passato a `IB(params, rim, nome)` (0 nessuno: char, glossy, nodet…; "block" palazzi, "rock", "autumn").
- **Strada**: `xkAsphalt()` disegnato nel codice (tessera di 16 m, tinta per città `xkRoadCol`), `xkTone(k)` toglie saturazione alle altre pavimentazioni (poi `roadPatch` di ogni pista moltiplica il suo colore: tenere i toni quasi grigi), `xkRoadDet` variazioni larghe.
- **Palazzi**: `XK_FACADE` (Tirana, Durazzo, Valona). **Case**: `xkWindow` dentro `t()` riconosce le scatole scure sottili e aggiunge cornice, croce, davanzale.
- **Natura**: `xkCrown` chiome irregolari, ciuffi d'erba istanziati ("ciuffi", max 1500) lungo i bordi, montagne lontane `Vg` con creste e neve a quota, nuvole `xkCloudTex`, cirri nel cielo. A Ksamil la collina ora scende verso il mare.
- **Pozze dei lampioni**: `xkTilt` le inclina come la strada.
- **Gomme** `xkTyre`: normali lisce, tasselli a contrasto (1512 triangoli). **Oggetti**: bomba, aquila, raki, bunker, pozione, neve, conocchia, scarpa, furgone rifiniti.
- Peso della scena: da 0 a +13% di triangoli (Pogradec il massimo). Provato solo senza scheda grafica: gli fps su PC, telefono e TV veri sono da controllare.
- **Prove**: `tests/tracks.py` (5 foto per pista, `--ids`, `--menu`, `--html`), `tests/items.py` (oggetti da vicino). In `tracks.py` compare «Cannot read properties of null (reading 'pos')»: viene dal cambio rapido di pista del test, c'era anche prima.

## Piste scoperte, ritratti illustrati e calendario Instagram (22/12/2026)

- **Berat a mezzanotte e Pogradec nella burrasca** sono in `ZM` (14 piste, menu e TV), testi senza Shtriga. Nella burrasca la Kuçedra è sempre tra i rivali (`E.setup`) e il pericolo `Qd` (ondate e fiammate) vale in gara e coppa, non a tempo; con i piloti da TV, se lei non c'è, gli attacchi arrivano dal lago. A mezzanotte le finestre si accendono al passaggio del giocatore.
- **Ritratti illustrati per la scelta del pilota**: Endri li crea con ChatGPT dai prompt del calendario (`prompt_scelta` in `dati.py`). ARRIVATI tutti e 18 il 22/12 e messi nel gioco; originali in `docs/arte/scelta/` (di Baba Tomor si usa il `-taglio`). Per rifarli: `python3 tools/scelta.py <cartella>` → `assets/04-game/scelta/<id>.webp`, poi build. Il gioco li usa solo se ci sono tutti e 18 (`xkScelta`, classe `xk-scelta`); fino ad allora restano i ritratti fotografati da `J3`.
- **Piloti sul kart, illustrati** (per i post, non per il gioco): Endri li crea con `promo/calendario/strumenti/prompt-piloti-sul-kart.txt`. Si salvano in `docs/arte/kart/NN-id.webp`; poi `python3 schede.py <id>` rifà scheda e storia con l'illustrazione (chi non l'ha resta con il 3D), `python3 pagina.py`, e si ripubblica il calendario (index + media cambiati). Arrivati tutti e 18 il 22/12, `media/nesher.jpg` rifatta (Teto Ollga con il nuovo aspetto, bigodini: anche il ritratto e il modello 3D nel gioco).
- **Schermata di scelta del pilota** (22/12): solo i 18 quadratini tutti in vista più la scheda di quello scelto. Tolti «Figura intera/Primo piano» e il kart 3D dietro (`garageMode`, `renderFace`, `preview` ora vuota); in `Z === "select"` la scena 3D non si disegna. Misure in `src/shell.html`, `#select` (`--cw` lato carta, `--rows`/`--cols`: da cambiare se cambia il numero di piloti).
- **Calendario Instagram** (pagina privata, slug `4aebf633-c96d-452d-bec1-c2c60bef91a3`): 45 post dal 7/1 al 20/2/2027 + uscite leggere dal 23/12. I poster li crea Endri con ChatGPT: noi diamo solo prompt e riferimenti. Sorgenti in `promo/calendario/strumenti/`: `dati.py` (testi e prompt), `riferimenti.py`, `schede.py`, `domani.py`, `pagina.py` + `modello.html`. Le immagini generate non sono nel repository. Stato dei post: collezione `fatti`. Le due piste nuove si promuovono solo dopo la pubblicazione sul sito; Jovan Bregu e Teto Ollga vengono da film: diritti da verificare.
- **ATTENZIONE, dal 25/12/2026 la versione buona del calendario è quella online**: altre sessioni e i reel di Xhiro Mali (29/12, 12, 15 e 19/1) l'hanno cambiata direttamente. `pagina.py` rifà una pagina vecchia: prima di ripubblicare leggere `index.html` dell'artifact (`read_file` con `paths`), modificare i dati `POST` e `RIS` lì dentro e tenere il resto.

## Grafica 3D con Blender (piano, 22/12/2026)

- Prompt in ordine in `docs/prompt-blender.md` (scritti per Endri). Un campione alla volta, poi il suo sì.
- Blender qui funziona come modulo Python: `python3 -m venv v && v/bin/pip install bpy==5.3.1` (20 s). I kart vanno aperti con `tools/kart/unmeshopt.mjs`. Cycles solo CPU: 640 px, 48 campioni, 11 s.
- Prova su Skënderbeu (10.000 triangoli) e Shote (45.000), texture 1024: con luci da studio i modelli di oggi restano lontani dalle illustrazioni, perché il disegno di visi, vestiti e kart è diverso. Servono modelli nuovi dalle immagini.

## Berat rifatta in Blender (22/12/2026, campione: Endri decide se proseguire)

Richiesta: «senza più meshy o chatgpt... solo una pista intanto, Berat». Vale anche per i prompt in `docs/prompt-blender.md`: le parti Meshy/ChatGPT sono superate.
- Sorgenti in `tools/blender/berat/` (README lì), file in `assets/04-game/berat/` (~0,9 MB). Nel gioco: modulo `XKBZ` / `xkBz*` in `04-game.js`. `XKBZ.att` è vero solo mentre si costruiscono `berat` e `beratnata`; se i file non si caricano torna la grafica di prima.
- Solo grafica: `PX…BK`, `obstacles` e `island` sono uguali numero per numero alla versione di prima.
- Case a gruppi di 34 m con versione ricca (entro 58 m; 30 m in media) o leggera, scelta per ogni telecamera (`isLOD` + `update`; `isGroup` va messo a false, altrimenti il motore non la chiama). L'ombra la fa sempre la versione leggera.
- Misure senza GPU, prima → dopo: triangoli in alta 679 → 667 mila, chiamate 158 → 234, tempo per fotogramma circa +10%. Da provare su telefono e TV veri.
- Gli occhi del Tomorr si vedono solo quando si sveglia, all'ultimo giro.

### Argirocastro (22/12/2026, stesso metodo, richiesta «continua con Argirocastro nello stesso stile»)

- Modelli in `tools/blender/gjirokaster/modelli.py` (riusa gli attrezzi di `berat/modelli.py`): `gcasa0..3`, `bottega` (isola del bazar), `orologio`. Materiali, finestre, alberi, moschea e minareto sono quelli di Berat; in più il materiale 5 «lastre» (tetti bagnati). `monta.mjs` scrive anche `assets/04-game/gjirokaster/gjirokaster.glb` (240 KB) se trova `gjirokaster-grezzo.glb`.
- Nel gioco: `xkGjCase` (case scelte da `bn`, facciata verso la strada), `xkGjBazar`, `xkBzGruppi`/`xkBzFin` comuni alle città. `XKBZ.rim` e `XKBZ.strada` = luce di rimbalzo e tono del selciato, da impostare a ogni pista.
- Pista, ostacoli e isola identici. Senza GPU: triangoli in alta 529 → 568 mila, tempo per fotogramma +10% in alta e +20% in media.
- Per una pista nuova: accendere `XKBZ.att` all'inizio di `build`, spegnerlo dopo `Wg(...)` e rimettere `KA.flat`.

**Pubblicato sul sito il 22/12/2026** (ok di Endri): Berat e Argirocastro in Blender, 18 ritratti, Berat a mezzanotte e Pogradec nella burrasca. In attesa della sua prova su telefono e TV.

## Kart a terra, finestre e altre città (22/12/2026)

- **Case accese intere**: `patchHouse` ora esce subito (illuminava tutta la facciata al passaggio); al passaggio si accende circa una finestra su tre.
- **Sospensioni** `xkSosp` (chiamata da `sync`, solo grafica: la fisica di gara non cambia). Ogni ruota legge la strada disegnata (`xkStrada`), il piano delle quattro ruote inclina il kart, il telaio (`glb.corpo`) si muove su tre molle (altezza, beccheggio, rollio). Ombre di contatto: `ax.ombra` (4 ruote + scocca). Prova: `tests/assetto.py --track <id> [--foto cartella]`: distanza ruote-strada, deve dare 0% staccate o dentro (prima, ad Argirocastro, 16% e 23%).
- **Le altre città**: `xkCostruisci` accende `XKBZ.auto` per gli id in `xkCittaBz` (luce `rim`, `strada`, `sole`, `cielo`, finestre `luci`, `neve`). `GA()` → `xkEstrai` riconosce «scatola + tetto a piramide» e mette le case di Berat (tetti rossi) o di Argirocastro (tetti grigi); `Qg(xkA("tipo", ...))` mette gli alberi di Blender (`tools/blender/alberi/`, 76 KB); `xkVille` per Durazzo e Valona; `xkRupe` è la parete della cascata di Theth.
- **Palazzi** (Tirana, Durazzo, Valona, Ksamil): i muri restano `XK_FACADE`; `xkPalazzi(lista, {passo, y0} | {colonne, y0})` ci appoggia i pezzi di `tools/blender/palazzi/` (balconi, panni, tende, negozi, climatizzatori, tetti; `assets/04-game/palazzi/`, 131 KB) sugli edifici vicini alla strada. `xkPalGruppi`: celle di 60 m, da vicino pezzi ricchi istanziati, da lontano una mesh sola già unita. `xkVetrine` = insegne e vetrine disegnate. Niente ombre dei pezzi in `media`.
- **Moschee**: `xkMoschea` (cupola di piombo + minareto) a Tirana, Prizren, Valona, Gumenica. Arena e tunnel di Durazzo: colori meno saturi, così `xkDetail` li riconosce come pietra e non come legno.
- Senza GPU, in media: Tirana +20% di tempo e +22% di triangoli, Valona +7% e +17% (una misura per versione: indicativo).
- **Da fare**: chiesa e castello di Pogradec, torri dell'orologio di Tirana e Gumenica, piramide e museo di Tirana, navi e gru di Durazzo sono ancora disegnati nel codice.
- `tests/piste.py vecchio.html nuovo.html id,id`: tracciato, numero di ostacoli e isola devono restare UGUALI (lo sono su tutte e 14). Senza GPU, in media: triangoli da -1% a -18%, tempo per fotogramma da +7% a +35% (Theth il peggiore).

## Piloti rifiniti e vivi (22/12/2026)

Richiesta: «concentrati su migliorare piloti prima». Niente Meshy né ChatGPT: stessi modelli, rifiniti in Blender.
- `tools/blender/piloti/rifinisci.py` + `piloti.json` (misure e ritocchi per pilota): arrotonda i contorni a spigoli del pilota (i kart da 10.000 triangoli arrivano a circa 19.500; quelli da 45.000 e Genti restano uguali), calcola l'attributo `_RIF` = ombra nelle pieghe, peso testa, peso busto, peso vento. `colori` cambia una tinta nella texture (Mamica oro, Genti pelle, Boletini meno arancio); `bigodini` li modella (Teto Ollga); `bandiere`, `rigidi`, `fuori` sono riquadri in altezze del modello.
- Per rifarli: `tools/blender/piloti/tutti.sh <python con bpy> <kart originali> <cartella di lavoro> [id]`. **Gli originali sono quelli del commit 1d28160** (`git show 1d28160:assets/04-game/karts/<id>.glb`): mai partire dai kart già rifiniti. Genti passa da `aggiungirif.mjs` (stesso ordine dei vertici, 40938).
- Nel gioco: `xkVita` / `xkVitaMat` / `xkVitaFine` in `Et()`, attivi se il kart ha `meta.vita`. La testa guarda dentro la curva, il busto si piega e risponde a freno, gas e buche, capelli, mantelli, vele e bandiere si muovono col vento, da fermi respirano e si guardano intorno. Oro, vernice, stoffa e pelle hanno riflessi diversi (l'oro si riconosce dalla tinta).
- `stationarySurface` toglie anche i resti delle vecchie ruote all'esterno della gomma.
- Prova: `tests/faces.py --guida` (sterzo a fondo nei due sensi e vento). Theth in media senza GPU: triangoli +3/+14%, tempo per fotogramma uguale entro il rumore. `dist/index.html` 21,94 MiB.
- Limite: vestiti e kart di Shote, Teuta, Nora, Zana, Tereza e Mamica restano diversi dalle illustrazioni (disegno diverso, servirebbe rimodellarli).

## Shote: cambia solo il sorriso (23/12/2026, pubblicato con l'ok di Endri, commit 1097d44 del sito)

- Endri ha **bocciato** Shote modellata da zero e il viso preso dall'illustrazione: «non è naturale. Lasciamo stare. Se proprio cambia solo il sorriso, lascia com'è tutto il resto». Non riproporre visi nuovi per gli altri piloti; gli script scartati sono nella cronologia di git (22/12).
- `tools/blender/piloti/sorriso_shote.py <rifinita>.glb <cartella>`: tocca solo i triangoli della bocca (sorriso chiuso al posto dei denti), disegnati in una striscia in più sotto la texture (1024×1344). Poi `wrapkart.mjs --texture-pronta` con lo stesso `.json` di `rifinisci.py`. `portraitMarks` invariati. `tutti.sh` salta Shote: rifarla con `tutti.sh ... shote` e poi `sorriso_shote.py`.
- Per tornare al ghigno: `git checkout 60f6d45 -- assets/04-game/karts/shote.glb`.

## Video dei piloti per Instagram (23/12/2026)

- `promo/video-piloti/`: un pilota in 5 città, 10 s, 1080×1920, testi solo in albanese, musica del gioco. Prima Skënderbeu, Ismail Qemali, Jovan Bregu, Teto Ollga, Isa Boletini.
- `piano.py` = città, inquadratura e secondi di gara per scena; `gira.py <pilota> --anteprima [--scene 1,3]` = 3 foto per scena (15 s l'una); `tutti.sh ["pilota n" ...]` = riprese vere (~80 s a scena, due alla volta); `monta.py [pilota]` = montaggio. La gara è vera, guidata dall'autopilota, e i fotogrammi si disegnano uno alla volta (30 al secondo esatti anche senza GPU). I rivali tra telecamera e pilota vengono nascosti.
- Canzone di ogni video in `monta.py` (`QUALE`): cambi di città sui battiti, si parte dal punto in cui la canzone entra nel vivo. Niente «5 qytete · 10 sekonda» (tolto da Endri).

## Musica (23/12/2026)

- Endri ha bocciato le canzoni sintetiche («pessime»: tolte dal codice) e l'idea folk («più musica da gioco, non da matrimonio albanese»). Le canzoni le fa lui con Suno dai nostri prompt: strumentali, arcade, solo un accento albanese.
- Tre canzoni, file a parte in `dist/musica/` (**da pubblicare con il resto**): `neon` = Neon Velocity (Tirana, Durazzo, Valona, Berat a mezzanotte), `mali` = Final Lap of the Mountain (Theth, Scutari, Kruja, burrasca, tutti i boss), `turbo` = Turbo Balkan Boost (le altre). Scelta in `xkSongFor`.
- `tools/musica.py <cartella originali>`: taglio, giro senza stacchi, -16 LUFS → `assets/musica/<id>.mp3` + `giri.json`. Gli mp3 **non** sono nel repository (è pubblico): originali da Endri, tagli dal sito.
- Nel gioco (`g.prepara`, `g.music`): si scarica solo la canzone della pista, durante il volo d'inizio; ultimo giro ×1,08; se il file non arriva la gara resta senza musica e riprova ogni 8 s.
- Prova: `tests/musica.py --piste tirana` (anche `boss`). Pubblicate sul sito il 24/12/2026 (commit 9d5fc2f). Le canzoni vengono dal piano gratuito di Suno (uso solo personale secondo Suno): Endri lo sa e ha deciso di metterle comunque; se si abbona, rigenerarle e sostituirle.

## Meme per Instagram (24/12/2026)

- Richiesta: «umorismo stupido, che parla alla pancia», in albanese, da mandare agli amici. `promo/meme/meme.py` fa 18 immagini 1080×1350 con i piloti illustrati (`docs/arte/`). Mai Nënë Tereza né Baba Tomor; evitati anche Jovan Bregu e Teto Ollga (diritti). `foto/` viene da `video-piloti/scene/` (non nel repository).
- Nel calendario Instagram: date, didascalie e testi alternativi in `promo/calendario/strumenti/meme_testi.py`; `pagina.py` li inserisce da soli nei giorni vuoti (18:30) o come seconda uscita (`anche`, 12:30, chiave `AAAA-MM-GG-meme` in `fatti`), martedì e venerdì fino al 12/2/2027. Ordine: `meme.py`, `pagina.py`, poi si ripubblica index + `media/meme-*.jpg`.

## Instagram: regole fisse (27/12/2026)

- **Post, reel e storie sempre con testo albanese** (Endri: «Post, con testo albanese, sempre»). L'italiano solo nelle istruzioni per lui.
- Sul profilo solo 3 storie in evidenza: Xhiro Kart, Xhiro Mali, «Për fëmijë» (video per bambini su YouTube). Icone: `promo/icone-storie/icone.py` (serve il repository di Mali accanto); online nel calendario, sezione «Storie in evidenza». Le 11 storie brevi da mettere dentro (3 + 3 + 5, con lo spazio per l’adesivo Link): `storie.py` e `video.sh`, file nel calendario come `media/ev-*`. Le pubblica Endri.

## Dieci passi di grafica, uno alla volta (dal 31/12/2026)

Richiesta di Endri (da un post Instagram): fare **un passo alla volta** 1 geometria procedurale, 2 istanze, 3 materiali PBR, 4 riflessi planari, 5 cinematica inversa, 6 particelle, 7 luce sotto pelle, 8 luce volumetrica, 9 scia di movimento per oggetto, 10 colore ACES. Dopo ogni passo si mostra prima/dopo. 1, 2 e 6 c'erano già (si possono arricchire). Pubblicare solo con il suo ok.

**Passo 3, PBR (fatto, da pubblicare)**
- `PC` (tutti i materiali a cartone dello scenario): con `XKDT.on` luce sfumata al posto dei tre gradini, riflesso GGX del sole e cielo specchiato con una formula (`XKPBR`: colori copiati dal cielo della pista). Uno shader sopra `PC` può impostare `xkRu` (rugosità), `xkF0`, `xkEn` (peso) in `color_fragment` o `emissivemap_fragment`. `xkDetail` li sceglie per pietra, tegole, legno, foglie; `xkFacade` per i vetri; `xkBzMat` per strato. Rilievo `xkBump` solo in alta.
- Strada: `MeshStandardMaterial` con rugosità per superficie in `xkRoadDet` (in `bassa` resta Lambert). `XKPBR.umido` = città bagnate.
- `A.skyEnv(gruppo)` (dopo `xkCostruisci`): mappa di riflessione dal cielo della pista, con terra, sole, lampioni di notte e una cupola che aggiunge la luce mancante (le piste sono tarate su quella quantità di luce: non toglierla). In alta si rifà se la luce cambia molto; in media no.
- Kart: oro più metallico, lacca più lucida (in `metalnessmap_fragment`).
- Prove: `tests/lucido.py` (kart da vicino), `tests/tracks.py`. Senza GPU, Prizren in media: tempo per fotogramma +11%, nessuno shader compilato in gara.

**Passo 4, riflessi planari (fatto, da pubblicare)**
- `XKSP` (valori condivisi dagli shader) e, in `M3`, `specchio(gruppo, T)` al caricamento + `xkMirror()` a ogni fotogramma: UNA ripresa specchiata per pista. Piano = acqua (`XKSP.acqua`: Berat, Berat notte, Durazzo, Scutari, Valona, Pogradec, Ksamil, Igoumenitsa) oppure strada bagnata (`XKSP.strada`: Tirana, Argirocastro, Pogradec burrasca), inclinato come la strada 13 m davanti alla telecamera.
- Nello specchio entra solo il livello 1: cielo, monti, case (sempre versione leggera, `XKSP.passo`), muri, lampioni; sulla strada anche i kart vicini. Chi specchia ha `material.userData.xkSp` e NON va mai nel livello 1 (leggerebbe la texture che si sta scrivendo).
- Nessuno shader in più: stesse luci (tutte nel livello 1, anche quelle create dopo) e in media la ripresa ha `isXRRenderTarget` + sRGB, così toni e uscita sono gli stessi dello schermo. Il riflesso si mescola dopo `colorspace_fragment`. Se `tests/perf.py` mostra più shader di prima, una di queste due cose si è rotta.
- Bassa e schermo diviso: niente specchio. Se il dispositivo è lento, `xkAdapt` spegne prima i riflessi (dissolvenza 1,5 s, niente ricompilazioni) e solo dopo tocca il resto.
- Prove: `tests/riva.py` (acqua dal lato giusto), `tests/tracks.py`, `tests/piste.py` (14 piste uguali). Senza GPU, Tirana media: triangoli +17%, tempo per fotogramma +23%; mai provato su un telefono vero.

### Passo 5 — Cinematica inversa: braccia e volante
- I kart sono **un pezzo solo, senza scheletro**: le ossa sono finte. Ogni vertice ha l'attributo `_braccia` (x braccio, y avambraccio, z mano+volante, byte), calcolato fuori dal gioco; le misure (spalla, gomito, polso, mano, centro/inclinazione/raggio del volante) sono in `tools/blender/piloti/braccia.json`, lette a occhio sulle viste con griglia e verificate su tutti e 18.
- Rifare i pesi: `node tools/kart/braccia.mjs scarica D` → `python3 tools/blender/piloti/braccia.py D` → `node tools/kart/braccia.mjs aggiungi D` → build. Si può ripetere (sostituisce l'attributo) e non tocca forma, colori e ordine dei vertici. **Dopo `tutti.sh` o un kart nuovo va rilanciato**, altrimenti le braccia restano ferme (nessun errore: pesi a zero).
- Chiavi per pilota: `giu` (sotto questa altezza il volante non prende la gonna), `gambe` (idem per le braccia: attenzione a non tagliare le dita), `fuori` (oltre c'è il kart: remo di Teuta, ruote di Mamica), `giro` (angolo massimo, di solito .62 rad; meno per Teuta, Kulshedra, Shote), `L` (lato -x non speculare).
- Nel gioco: `xkBraccia` (due ossa per braccio: spalla che segue il busto, mano sulla corona, gomito dal triangolo; se il braccio è già steso la spalla accompagna) riempie `xvA[15]`; `xvBraccia` nel vertex shader. Chi segue le braccia **non** segue più il busto: prima il volante di alcuni si staccava dal piantone in curva.
- Stesso programma per tutti i piloti: nessuno shader in più. Prova: `tests/faces.py --braccia`.

### Passo 7 — Luce attraverso le cose sottili (pelle, foglie, stoffe)
- `xkSole` (funzione `xkSoleLibero(m)`): dice se il sole arriva in un punto **ignorando ciò che sta a meno di m metri** verso la luce. Così la foglia non fa ombra a se stessa, ma il palazzo davanti sì. Una sola lettura della mappa d'ombra. Usa `410` = lontano − vicino della telecamera d'ombra (420 − 10 in `M3`): se cambiano, cambiarlo lì.
- **Scenario** (`xkTraspFine`, dentro `PC`): uno shader imposta `xkTr` (quanto passa) e `xkTrM` (metri: > 1 = foglie, .35 = teli). Già impostato in `xkDetail` (foglie riconosciute dal colore), `xkBzLeaf`, bandierine e bandiere del pubblico (`XK_TELI`), bandiere sui pali (`xkTelo`).
- **Piloti** (`xkVitaFine`): `_braccia.w` = quanto è sottile il punto (raggi verso l'interno, `tools/blender/piloti/spessore.py`). Pelle = `xPelle` (tinta, saturazione, luminosità, solo testa e mani, mai i capelli `vRif.w`): il rosso va oltre il confine dell'ombra e attraversa orecchie e naso; sulle mani è più debole (sembravano guanti). Mantelli, vele, bandierine e capelli si accendono col loro colore.
- Rifare i pesi: `scarica` → `braccia.py` → **`spessore.py`** (riscrive il 4° byte di `.arm`; vuole `embreex`) → `aggiungi`. `aggiungi` ora butta la copia vecchia: prima ogni passaggio ingrossava i file.
- Spento in `bassa`. Prove: `tests/pelle.py` (18 piloti, sole dietro, di lato, davanti), `tests/tracks.py --sole N` (guardando verso il sole). Senza GPU, Berat media: +2% di tempo per fotogramma, uno shader in più al caricamento, nessuno in gara.

### Passo 8: luce volumetrica (31/12/2026)
- `xkAriaMat`/`xkConoMat` (accanto a `XKSP`), `aria()`, `xkAriaTick()`, `faro()` dentro `M3`; stato in `A.ar`. Forza per città in `XKARIA`.
- **Raggi**: mesh `xkAria`, una pila di fogli a tutto schermo (6 in media, 16 in alta), ognuno a una profondità sua (`gl_FragDepth`): funziona senza leggere la profondità, quindi anche in media, che disegna diretto. Ogni punto chiede alla mappa d'ombra se lì arriva il sole. I fasci (`fascio()`) sono colonne ferme nel mondo, sommate senza caso: con il caso si vedevano puntini. Somma "a schermo" (1 - dst): non brucia i chiari.
- **Coni**: `xkConi` sotto i lampioni (presi dagli aloni `Points` accanto alla strada, alti 3-7 m) e `xkFari` davanti ai kart, una istanza per kart.
- Spenti in bassa e a schermo diviso. `xkAdapt` rinuncia prima a `A.ar.spento` (solo i fogli, sfumano senza ricompilare), poi ai riflessi, poi alla risoluzione.
- Corretti qui: la foschia sul fiume di Berat di notte non si taglia più netta sui muretti (svanisce verso il basso), la pozza dei fari ha i bordi morbidi.
- Costo in media, disegnando con la CPU: a Berat di notte da 683-717 a 767-817 ms a fotogramma (due prove ciascuna, circa +13%; le misure ballano). Non misurato su un telefono vero.

**Passi 3, 4, 5, 7 e 8 pubblicati sul sito l'1/1/2027** (ok di Endri, commit 06f2ce0 del sito). In attesa della sua prova sul telefono. Restano 9 (scia di movimento) e 10 (colori ACES, per ultimo).

### Passo 9: scia di movimento (1/1/2027)

- **Regola**: il mondo scorre, i kart restano leggibili. Stato in `A.mb` (`xkB`), calcolato da `xkMossa()` a ogni fotogramma; tempo d'esposizione `XKMO.T` (0 con «riduci movimento» del sistema).
- **Alta**: `xkSfocaMat()` tra la scena e il bagliore (`P.sfoca`). Dalla profondità ricava dov'era ogni punto poco prima; fino a 12 kart hanno il proprio movimento (scatole `uC/uK/uKP`), quindi il kart di chi gioca resta nitido e chi viene sorpassato no. 9 letture, scarta ciò che sta davanti.
- **Media (telefono)**: nessun passaggio a schermo intero. Con `XKMO.l` il ciottolato si allunga (`textureGrad`), asfalto/sabbia/piastrelle sfumano la grana e prendono strisce da una lettura di `uDet`; muri e case perdono la grana fine. `textureGrad` sull'asfalto costava circa +13%: non rimetterlo.
- **Bassa e schermo diviso**: niente scia.
- **Ruote**: il disco che gira (`xkBlurDisc`) ha anelli con i colori medi veri del cerchio; passa da raggi a disco tra 6 e 20 m/s. **Oggetti lanciati**: scia colorata `xkScie` (una sola InstancedMesh, colori in `xkColSc`).
- **Se il gioco rallenta**, `xkAdapt` spegne per prima questa (`A.mb.spento`), poi raggi, riflessi e risoluzione.
- **Kruja**: i fogli di nebbia tagliavano la strada con una riga netta (c'era già prima); ora svaniscono vicino alla telecamera (`xknebbia`).
- **Costi misurati** senza scheda grafica: media Argirocastro 683 → 683 ms, Durazzo 517 → 567; alta Berat 550 → 600. Nessuno shader compilato in gara. Mai provato su un telefono vero.
- **Prova**: `tests/scia.py` fotografa lo stesso istante senza (a) e con (b) la scia; `--lato ruote|bomba` mette la telecamera di fianco, `--obj` lancia una bomba.

### Passo 10: colori da cinema, ACES (1/1/2027)

- **Curva**: `toneMapping` = Custom (`e8`), riscritta nel blocco di three come ACES + gradazione della città. Vale in alta (ultimo passaggio), media e bassa (dentro ogni materiale). Prima: curva «Neutral».
- **Gradazione**: tabella `XKGRADO`, una riga per pista: esposizione, saturazione, tinta delle ombre, tinta delle luci, cielo profondo. `xkGrado(id)` la applica da `skyEnv`. Cambiare i valori non compila shader (uniform `xkGa/xkGo/xkGl` scritti accanto a `toneMappingExposure`). Tinta calda delle luci = cielo basso grigio: nelle città col sole tenerla vicina a 1.
- **Cielo**: in media e bassa usciva senza conversione sRGB, quindi più scuro che al computer. Ora passa dalla stessa curva; il blu in alto è voluto (`uXkC`, 0 mentre si fotografa per i riflessi).
- **Nebbia**: in media e bassa three la aggiunge dopo la curva, quindi il colore si calcola in JS con gli stessi conti (`xkTono`, da `refreshFogUniforms`). **Se cambi la formula GLSL, cambia anche `xkTono`.** Prima i monti di Kruja si staccavano dal cielo con un bordo netto.
- **Costo**: nessuno misurabile (media Durazzo 667 → 617 ms, alta Berat 433 → 433, senza scheda grafica); nessuno shader in più né compilato in gara.
- **I 10 passi sono finiti e tutti pubblicati sul sito**: 9 e 10 l'1/1/2027 (ok di Endri, commit a982c37 del sito). In attesa della prova sul telefono.

### Schermo che sparisce sul telefono: causa vera (1/1/2027, dal video di Endri)

- **Endri gioca in "alta"** scelta a mano (salvata nel telefono): provare sempre anche "alta". Con la qualità scelta a mano `xkAdapt` è spento, quindi le due correzioni qui sotto (risoluzione, tela fissa) sono giuste ma NON erano il suo difetto.
- **Causa**: scia degli oggetti lanciati (`xkScie`, passo 9). Sul bordo, con 4 campioni per punto, `vQ.y` supera 1 e `pow(negativo, 1.5)` è NaN sul telefono (SwiftShader invece dà un numero enorme). Il bloom allarga un solo punto NaN a tutto lo schermo, trasparenza compresa: si vede lo sfondo della pagina.
- **Correzione**: base mai negativa nella scia; tolti gli altri `pow(x, 2.)` con x negativo; `xkPulito` ripulisce la scena all'ingresso di sfocatura e bloom (limite 40), l'uscita è sempre opaca.
- **Regola per gli shader**: mai `pow`/`sqrt` di qualcosa che può essere negativo, mai fidarsi che un varying resti nei limiti (con MSAA li supera). Prova: `tests/nan.py` (prima 4–5 fotogrammi vuoti su 35, ora 0). Pubblicato l'1/1/2027 (ok di Endri, commit 6bc3725 del sito) e **confermato da Endri sul telefono**: nessuna schermata vuota.

### Schermate azzurre sul telefono (1/1/2027, segnalate da Endri a Pogradec nella burrasca)

- **Causa riprodotta**: `xkAdapt` cambiava risoluzione DOPO il disegno; `setSize` svuota la tela e si vedeva lo sfondo azzurro della pagina per un fotogramma. Presente dal 12/12/2026, più frequente sulle piste pesanti. Ora `xkAdapt` viene prima di `A.render()`. **Mai cambiare risoluzione o qualità dopo il disegno.** Prova: `tests/lampi.py` (14 fotogrammi vuoti → 0).
- **Grafica tolta dal telefono** (`webglcontextlost`): lasciava azzurro fisso con la gara che continuava. Ora pausa; al ritorno cielo e luci rifatti, effetti spenti, risoluzione al 75%; se non torna in 8 s, ricarica una volta sola.
- Lo sfondo della pagina è scuro (`#141c26`), non più azzurro.
- Pubblicato sul sito l'1/1/2027 (ok di Endri, commit b4a840d del sito). Da confermare sul telefono di Endri: se resta un azzurro fisso, alleggerire la burrasca.
- **Immagine che spariva ancora** (stesso giorno, telefono di Endri; qui non riprodotta: 3 giri interi, ogni disegno era corretto). Ipotesi: la tela ricreata a ogni cambio di risoluzione. Ora in gara **la tela non cambia mai dimensione**: media e bassa disegnano in un angolo (`xkVista`) ingrandito dal CSS, in alta cambia solo il composer. Chi serve le righe disegnate usa `R.xkH()`, non `domElement.height`. Prove: `tests/vuoti.py`, `tests/lampi.py`. Pubblicato l'1/1/2027 (ok di Endri, commit a7df613 del sito); da confermare sul suo telefono.
- Memoria grafica misurata: circa 180 MB, uguale a prima dei 10 passi e stabile cambiando pista.

## Kart a richiesta (1/1/2027, pubblicato con l'ok di Endri, commit 0539e78 del sito; da confermare sul suo telefono e in TV)

Richiesta: avvio più veloce su telefono e TV, solo gli 8 kart della gara. Supera quello che è scritto sopra su `x3`, `R3`, `YY`, `J3` e `xkFacesReady`: tolti.
- **File**: `tools/build.py` copia i 18 kart in `dist/kart/` e mette la sigla di ognuno in `xkSigle`. **Da pubblicare insieme a `index.html`.** Il build si ferma se manca un ritratto illustrato.
- **Caricamento**: `xkByte` (scarica, 3 tentativi, 4 file alla volta, rinuncia solo dopo 10 s senza dati) → `xkKart` (decodifica) → `xkMonta` (kart in scena). `E[k]` resta sempre lo stesso elenco: chi non è caricato è un `xkPosto` (`vuoto: true`, mai visibile). I kart montati restano in memoria.
- **Quando**: il pilota scelto 0,25 s dopo la selezione (`xkScegli`; in TV alla scelta dal telefono, `core.carica`); gli altri in `PA`, con la schermata di caricamento, mentre si costruisce la pista. Compare anche restando nella stessa città, se manca un kart. I 7 rivali si sorteggiano e si scaricano appena si apre la scelta della città (`xkRivali`, `xkAnticipa`; in TV già nella lobby, `rivali` in `03-multiplayer.js`): solo i file, si costruiscono nella schermata di caricamento. Cambiando pilota restano gli stessi; a ogni partenza nuovo sorteggio (anche con «Rigioca»).
- **Mai costruire kart in gara**: chi arriva tardi resta in byte fino alla prossima partenza. `xkScalda` fa un disegno dietro la schermata con tutti i kart nuovi: shader, texture e geometrie pronti prima del via.
- **Ciclo fermo durante il caricamento** (`HA`): sparito anche l'errore «reading 'pos'» al cambio di pista.
- **Kart che non arriva** (`xkSostituisci`): un altro pilota, meglio se già in memoria, con avviso; in coppa il sostituto eredita i punti; in TV cambia solo chi manca (`__mp.cambia`). Senza rete: messaggio e ritorno al menu, la coppa resta salvata.
- Nel titolo la griglia non mostra i kart non ancora caricati.
- **Misure** (`tests/avvio.py`, senza scheda grafica, processore /4, media; prima → dopo): menu 22,3 → 13,2 s a 20 Mbit/s, 96 → 35 s a 1,6 Mbit/s; byte fino al menu 15,2 → 5,5 MiB. Scelta → pista 7,1 → circa 9 s a 20 Mbit/s e 7,5 → 29 s a 1,6 Mbit/s con 10 s passati a scegliere la città.
- Nelle prove che usano `__xkDebug.karts` prima serve `await __xkDebug.carica(ids)`.

## Altri problemi noti

- Su 4G alcune connessioni TV–telefono passano dal TURN gratuito di PeerJS (senza garanzie): da provare con un telefono vero in 4G.
- iPhone: niente vibrazione sul joystick (limite del browser).
