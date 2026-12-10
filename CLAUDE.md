# Xhiro Kart · istruzioni per Claude Code

Gioco di kart in 3D (stile Crash Team Racing) con piloti storici e mitologici albanesi e piste in città albanesi. Si gioca nel browser su PC, telefono e TV. Lavoriamo in **italiano**; i testi del gioco sono in italiano con traduzioni EN/SQ/DE.

Proprietario: Endri Basha. Il gioco pubblicato vive su https://endribasha.com/giochi/xhirokart/ (repository del sito: `endribasha/sito-endribasha`, cartella `public/giochi/xhirokart/`).

## Come è fatto il repository

Il gioco è **un solo file HTML** di circa 25 MiB (motore three.js, codice e modelli tutti dentro). Per poterlo modificare è diviso in pezzi:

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

- **Limite di peso: 25 MiB** per file (Cloudflare). Oggi `dist/index.html` è a 24,98 MiB: margine di appena ~23 KiB. Ogni aggiunta va compensata. Leve: `tools/kart/slimtex.py` (texture dei kart), meno triangoli sui kart più pesanti (Nora, Zana, Qemali, Jovan), ritratti più leggeri.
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
  - **kart "motion"** (quasi tutti): attributo di vertice `_motion` (byte 0 = tipo, 3 = ruota; byte 3 / 64 = indice ruota 0–3) e `meta.motion.wheels[{x,z,r,cy,front}]`. ChatGPT ha aggiunto le **gomme rigide** (`stationarySurface` toglie i triangoli delle gomme scansionate, `xkRigidTyre` + `xkBuildAxles` mettono 4 gomme procedurali uguali, in InstancedMesh).
  - **kart "meshypair"** (`meta.meshypair`: oggi `boletini`, `bukura`): ruote come nodi separati nel .glb (`meta.wheels[].node`), fatte girare come oggetti; **non** usano le gomme rigide.
- `applyTourHead` / `tourHeadFit` e la correzione testa di Genti spostano vertici per indice e riconoscono la mesh dal **numero di vertici** (es. Genti 40938). Se cambi la geometria di un kart, queste correzioni smettono di funzionare: vanno rifatte o tolte.
- Oggetti: `go` (nomi e suggerimenti), `CY` (tabelle di estrazione per posizione), icone 2D in `Rt`, modelli 3D in `Ut()` e `XKmelon/XKvan/XKshoe`.
- Luce e notte: ogni pista ha la sua funzione di ambiente; la notte è il valore `night` (0–1) che mescola i preset `RD` (giorno) e `fI` (notte) con `A.setEnv(...)`. Tirana è sempre di notte; Prizren si accende all'ultimo giro; ci sono anche Berat a mezzanotte e Pogradec nella burrasca.
- Ponti per test e multiplayer: `window.__game` (stato, `race`, `camC`), `window.__xkCore` (`ZB`, `start(modo, indicePilota, difficoltà, pista)`, `menu()`), `?unlock` sblocca i piloti a pagamento, `?bot` autopilota, `?tv` modalità TV, `?mptest=4` prova schermo diviso senza rete.

## Lavori richiesti dall'utente (10/12/2026)

1. **Ruote uguali per tutti i 20 kart**: stessa gomma, stesso stile, proporzioni coerenti, grafica pulita. Strada probabile: usare `xkRigidTyre`/`xkBuildAxles` per **tutti**, anche per i kart meshypair (nascondere i loro nodi ruota e mettere le gomme rigide al loro posto), e uniformare raggio e larghezza (oggi le dimensioni seguono il modello: `sizes[k]`, `w.r`). Controllare anche Hija e i kart con ruote strane (Shtriga: delle anteriori girava solo il mozzo).
2. **Le ruote devono vedersi girare bene**: rotazione proporzionale alla velocità e al raggio, sterzo sulle anteriori, nessuno sfarfallio (effetto stroboscopico a velocità alta: aggiungere un disegno sul fianco o una sfocatura di movimento quando girano veloci). Verificare in gara con la telecamera vicina (`tests/play.py --close`).
3. **Luce dei kart nelle piste al buio "al contrario"**: l'utente dice che ora è invertita. Prima capire cosa vede (chiedere uno screenshot se serve): probabilmente la luce principale di notte illumina i kart da dietro rispetto alla telecamera (facce scure, schiena chiara), oppure i fari o il bordo luminoso (rim light nello shader dei kart, cercare `outgoingLight +=`) sono dal lato sbagliato. Correggere in modo che di notte i kart siano leggibili e illuminati davanti (fari che puntano avanti, luce di riempimento dal lato della telecamera).

Dopo ogni lavoro: build, screenshot su almeno una pista di giorno (`durres`) e una di notte (`tirana`), controllo del peso.

## Altri problemi noti

- Caricamento lento su TV e telefono (il gioco decodifica tutti i 20 kart all'avvio): caricare solo gli 8 kart della gara.
- Il menu di scelta del pilota scorre in orizzontale: con 20 piloti alcuni restano fuori schermo.
- Tasto C usato sia per la super sia per la telecamera.
- Su 4G alcune connessioni TV–telefono possono richiedere un server TURN.
- iPhone: niente vibrazione sul joystick (limite del browser).
