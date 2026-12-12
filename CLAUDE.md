# Xhiro Kart · istruzioni per Claude Code

Gioco di kart in 3D (stile Crash Team Racing) con piloti storici e mitologici albanesi e piste in città albanesi. Si gioca nel browser su PC, telefono e TV. Lavoriamo in **italiano**; i testi del gioco sono in italiano con traduzioni EN/SQ/DE.

Proprietario: Endri Basha. Il gioco pubblicato vive su https://endribasha.com/giochi/xhirokart/ (repository del sito: `endribasha/sito-endribasha`, cartella `public/giochi/xhirokart/`).

## Come è fatto il repository

Il gioco è **un solo file HTML** di circa 18 MiB (motore three.js, codice e modelli tutti dentro). Per poterlo modificare è diviso in pezzi:

```
src/shell.html            la pagina (HTML + CSS, font incorporati), con i segnaposto <!--SCRIPT:n-->
src/scripts/00-shell-i18n.js   menu esterno e dizionario I18N (IT → EN/SQ/DE)
src/scripts/01-peerjs.js       PeerJS 1.5.4 (MIT), non toccare
src/scripts/02-qrcode.js       qrcode-generator (MIT), non toccare
src/scripts/03-multiplayer.js  modalità TV: lobby, QR, schermo diviso, joystick sul telefono
src/scripts/04-game.js         il gioco (~29.000 righe: three.js + motore + piste + piloti + oggetti)
src/scripts/05-sw.js
src/manifest.json         elenco script e asset
assets/                   file binari estratti dalle stringhe base64 (kart .glb, ritratti .webp, ...)
tools/build.py            ricompone dist/index.html e dist/pad/index.html (controlla il limite di 25 MiB)
tools/split.py            fa il contrario: da un HTML intero ricrea src/ e assets/
tools/kart/               strumenti per i modelli dei kart (vedi sotto)
tests/play.py             prova automatica con screenshot
docs/                     brief e note di progetto
```

Nel codice ogni file binario compare come `__ASSET__percorso__` (relativo ad `assets/`): `build.py` lo sostituisce con il base64. Esempio: i kart sono `assets/04-game/karts/<id>.glb`, i ritratti `assets/04-game/images/<id>.webp`.

**Flusso di lavoro**
1. Modifica `src/scripts/04-game.js` (o gli asset).
2. `python3 tools/build.py` → `dist/index.html` (il gioco) e `dist/pad/index.html` (pagina leggera per i telefoni-joystick, ~200 KiB).
3. Prova: apri `dist/index.html` nel browser (doppio clic) oppure `python3 tests/play.py --pilot genti --track tirana --close --gpu`.
4. Guarda gli screenshot prima di dire che una modifica grafica è fatta.

Se l'utente porta un HTML intero modificato altrove (es. ChatGPT): `python3 tools/split.py file.html`, poi `git diff` per vedere cosa è cambiato.

## Regole

- **Limite di peso: 25 MiB** per file (Cloudflare). Dal 12/12/2026 `dist/index.html` è a 17,70 MiB: margine ~7,3 MiB (i nuovi kart pesano 250–540 KB l'uno e sono stati tolti 54 file non più usati). Leve se servisse spazio: `tools/kart/slimtex.py` (texture dei kart), meno triangoli sui kart più pesanti (Nora 1063 KB, Zana, Qemali, Genti, Shote), ritratti più leggeri.
- **Modelli 3D**: solo quelli dell'utente (Meshy o Higgsfield) o disegnati nel codice. Mai modelli di altri autori, neanche gratuiti con licenza libera.
- **Pubblicare sul sito solo con l'ok esplicito dell'utente.** Per pubblicare: copia `dist/index.html` in `sito-endribasha/public/giochi/xhirokart/index.html` e `dist/pad/index.html` in `.../xhirokart/pad/index.html`, commit e push su `main` (Cloudflare pubblica in 2–3 minuti).
- Niente chiavi API in chat o nel repository.
- Generazioni a pagamento su Higgsfield: stimare i crediti e chiedere conferma prima.
- Non aggiungere personaggi o marchi protetti.

## Cose da sapere sul codice (04-game.js)

Il codice viene da un bundle esbuild con nomi corti (minificati) più aggiunte leggibili fatte a mano (da Claude e da ChatGPT). Nomi utili:

- `ZB` = elenco piloti (`id, name, profile, st{speed,accel,turn,weight}, sup{name,it,desc}, col, mapCol`); le super stanno nella funzione con lo `switch` su `def.id`.
- `x3` = mappa dei kart `.glb`; `YY` = ritratti; `hY[id]` = kart caricato (`root`, `meta`).
- `U3(id)` costruisce il kart per la gara. Due famiglie di kart:
  - **kart "motion"** (dal 12/12/2026 tutti e 20): attributo di vertice `_motion` (byte 0 = tipo, 3 = ruota; byte 3 / 64 = indice ruota 0–3) e `meta.motion.wheels[{x,z,r,cy,front}]`. ChatGPT ha aggiunto le **gomme rigide** (`stationarySurface` toglie i triangoli delle gomme scansionate, `xkRigidTyre` + `xkBuildAxles` mettono 4 gomme procedurali uguali, in InstancedMesh).
  - **kart "meshypair"** (`meta.meshypair`: oggi nessuno; erano Boletini e Bukura prima dei modelli nuovi): ruote come nodi separati nel .glb (`meta.wheels[].node`). Il codice c'è ancora.
  - Kart senza ruote: se `meta.motion.wheels` non ha 4 ruote, `xkBuildAxles` non mette gomme. Oggi Baba Tomor (slitta) e Shtriga (calderone volante, `hover: true` in `ZB`).
- `applyTourHead` / `tourHeadFit` e la correzione testa di Genti spostano vertici per indice e riconoscono la mesh dal **numero di vertici** (es. Genti 40938). Se cambi la geometria di un kart, queste correzioni smettono di funzionare: vanno rifatte o tolte. Per i piloti in `XK_RAW` (vedi sotto) sono spente.
- `portraitMarks[id] = [cx, occhi, mezza larghezza testa, span]` in unità dell'altezza del modello: centro della testa per l'ombreggiatura del viso (`faceProfile`) e inquadratura dei ritratti del menu (`J3`). Da rimisurare quando cambia un modello.
- Oggetti: `go` (nomi e suggerimenti), `CY` (tabelle di estrazione per posizione), icone 2D in `Rt`, modelli 3D in `Ut()` e `XKmelon/XKvan/XKshoe`.
- Luce e notte: ogni pista ha la sua funzione di ambiente; la notte è il valore `night` (0–1) che mescola i preset `RD` (giorno) e `fI` (notte) con `A.setEnv(...)`. Tirana è sempre di notte; Prizren si accende all'ultimo giro; ci sono anche Berat a mezzanotte e Pogradec nella burrasca.
- Ponti per test e multiplayer: `window.__game` (stato, `race`, `camC`), `window.__xkCore` (`ZB`, `start(modo, indicePilota, difficoltà, pista)`, `menu()`), `?unlock` sblocca i piloti a pagamento, `?bot` autopilota, `?tv` modalità TV, `?mptest=4` prova schermo diviso senza rete.

## Lavori fatti il 10/12/2026 (ramo `ruote-luci`)

1. **Ruote uguali per tutti i 20 kart** — fatto. Una sola gomma disegnata nel codice (`xkTyre`: gomma nera a tasselli, cerchio dorato a 5 razze con una razza rossa per vedere il verso, mozzo rosso), stessa misura nel mondo per tutti: `XK_TYRE = {r: .45, w: .40}`. `xkBuildAxles(root, ws, scala, strip, f)` toglie le gomme dei modelli (`stationarySurface`, misurando nello spazio del kart anche per le mesh quantizzate) e mette 4 gomme istanziate. I kart meshypair (Isa Boletini, E Bukura e Dheut) nascondono i loro nodi ruota e usano le stesse gomme.
   - Gomme dei modelli più grandi del dato: `XK_STRIP` allarga la zona da svuotare (raggio, larghezza); dal 12/12 solo Hija e Genti.
   - Ruote del modello fuori posto: `XK_WFIX` (dal 12/12 vuoto: le ruote dei modelli nuovi sono misurate nel .glb).
2. **Ruote che girano bene** — fatto. Rotazione = strada / raggio, con passo massimo di 0,40 rad per fotogramma (`XK_TYRE.maxStep`, sotto metà distanza tra le razze: niente effetto diligenza all'indietro) e una "scia" (disco semitrasparente sopra le razze) che compare tra 14 e 34 m/s (`blurFrom`, `blurTo`). Sterzo sulle anteriori (0,42 × sterzo).
3. **Luce dei kart al buio** — fatto, **da confermare con l'utente** (non ha mandato lo screenshot: "al contrario" è stato interpretato come "di notte i kart devono avere i fari davanti ed essere leggibili"). Nelle piste buie (luminanza della nebbia sotto ~0,15) ogni kart accende due fari e una pozza di luce sulla strada davanti (`xkLamps`), più una luce di riempimento dalla telecamera (`xkFill`, 0,6 × notte). Di giorno non cambia nulla. Se l'utente intendeva altro: chiedere lo screenshot e rivedere `xkLamps`/`xkFill`.

Strumenti di prova aggiunti: `tests/studio.py` (tutti i kart su fondo neutro da 3 lati; `--close` ruote da vicino; `--ring --track tirana` luce di una pista tutto intorno). Ponte di debug `window.__xkDebug = {Gt, U3, hY, karts}`.

## Piloti nuovi (12/12/2026, ramo `ruote-luci`)

L'utente ha dato una cartella Drive ("piloti") con lo zip di una vecchia versione del gioco (piloti più puliti di quelli di allora, tranne Genti e Drangue) e 13 GLB Meshy originali a 4K. Richiesta: prendere dallo zip **solo i piloti**, migliorarli con i GLB, **senza cambiare la struttura dei piloti** (id, statistiche, ordine, super uguali).

Da dove viene ogni kart oggi (`assets/04-game/karts/`):
- **13 dai GLB Meshy 4K** (texture rifatta con la testa più grande, vedi `tools/kart/meshy2kart/README.md`): alipasha, babatomor, boletini, bukura, drangue, jovanbregu, kostandini, kulshedra, mamica, ollga, skenderbeu, tereza, teuta.
- **5 dalla vecchia versione** (GLB estratti dal suo `index.html`, uguali byte per byte): nora, qemali, shote, shtriga, zana.
- **Genti e Hija**: invariati.

Confronto fatto in gioco (`tests/faces.py --html`): i visi attuali di allora (disegni proiettati, teste deformate) erano peggio dei vecchi; i GLB 4K sono i più puliti. Testa nella texture ×3 (`hs`) invece di ×2: occhi e bocca un po' più nitidi, stesso peso.

Nel codice:
- `XK_RAW` (insieme degli id sopra, tranne Genti e Hija): per loro niente `applyTourHead`, niente disegno del viso, niente costume, niente viso illustrato, niente scialle di Shote.
- Svuotati (il codice resta, i dati no): `extraFaceData`, `extraFaceTex`, `xkCostume`, `costumeMaps`, `tourHeadFit`, `XK_ART_FACE`, `jovanPaintSrc`, `XK_WFIX`. Tolti 54 file non più usati (`images/src*.webp`, `other/w*.bin`, `other/asset-2..17.bin`, `asset.webp`, `asset.bin`, `bukura-viso.webp`, `teuta-viso.webp`). Le illustrazioni originali restano in `docs/arte/`.
- `portraitMarks` rimisurati per tutti i kart nuovi (`meshy2kart/measure.py`; per i 5 vecchi: `tools/kart/unmeshopt.mjs` e poi `measure.py`).
- Baba Tomor è una slitta e Shtriga un calderone che vola: niente ruote, come nella vecchia versione.

Verifiche fatte: `faces.py` (20 visi, anche ritratti del menu), `studio.py --close` (ruote di Mamica, Ollga, Teuta, Kostandini, Shote, Nora), `play.py` (Shtriga, Baba Tomor, Teuta, Nora a Tirana): nessun errore JavaScript.

Da sapere:
- I ritratti di riserva `YY` (`images/<id>.webp`) disegnano ancora i modelli di prima (si vedono solo se un kart non si carica).
- **Da confermare con l'utente** dopo che ha provato il gioco. Il commit precedente con la prova Blender su Teuta è superato (Teuta ora viene dal GLB 4K).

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
- Da decidere con l'utente: Kostandini ha la pelle grigio-azzurra (fantasma, voluto?), Hija non ha viso (ombra, voluto?).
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

Ritratti del menu illustrati (`docs/arte/bukura/ritratto-menu-192.webp`): pronti ma **non** collegati. Si mettono solo quando ci sono tutti e 20 (un ritratto illustrato tra 19 fotografati stona); allora sostituiscono i ritratti di riserva `YY` (stesso peso) e `J3` va saltato.

Prova: `python3 tests/faces.py --portraits` (testa da vicino: fronte, 3/4, profilo, + ritratto 2D di riserva); `--track tirana` per la luce di notte; `--html altro.html` per confrontare due versioni.

Da fare dopo: provare su PC vero e TV (fluidità con i fari su 8 kart e in split screen: la luce di riempimento segue solo la telecamera principale), valutare se i fari vanno anche sui kart IA lontani.

## Altri problemi noti

- Caricamento lento su TV e telefono (il gioco decodifica tutti i 20 kart all'avvio): caricare solo gli 8 kart della gara.
- Il menu di scelta del pilota scorre in orizzontale: con 20 piloti alcuni restano fuori schermo.
- Tasto C usato sia per la super sia per la telecamera.
- Su 4G alcune connessioni TV–telefono possono richiedere un server TURN.
- iPhone: niente vibrazione sul joystick (limite del browser).
