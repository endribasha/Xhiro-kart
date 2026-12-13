# Xhiro Kart · modalità TV (06–07/12/2026, rifatta il 12/12/2026)

## Online
- **https://endribasha.com/giochi/xhirokart/?tv** (TV) · https://endribasha.com/giochi/xhirokart/ (gioco normale) · telefoni: `.../xhirokart/pad/` (app **Xhiro Pad**, pagina leggera ~220 KiB; il QR della TV apre `.../pad/?pad=CODICE`).
- Il gioco sta nel repository del sito `endribasha/sito-endribasha`, cartella `public/giochi/xhirokart/` (`index.html`, `manifest.json`, `icon-192.png`, `icon-512.png`; niente service worker per il gioco). Cloudflare Workers pubblica da solo ogni commit su `main` in 2–3 minuti. `/giochi/*` è nascosto ai motori di ricerca (`public/_headers`).
- **Dal 12/12/2026 la cartella `pad/` ha più file**: `index.html`, `manifest.webmanifest`, `sw.js`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `apple-touch-icon.png`. Per pubblicare si copia **tutta** `dist/pad/` in `public/giochi/xhirokart/pad/`.
- Limite di Cloudflare: 25 MiB per file.

## Come si usa
- **TV o PC**: aprire l'indirizzo con `?tv` (la lobby si apre subito; da salvare come scorciatoia) oppure premere "📺 Gioca in TV" nel titolo. Il **codice della TV resta lo stesso** (salvato nel browser della TV): i telefoni che lo conoscono si ricollegano da soli anche dopo aver riaperto la pagina.
- **Telefono**: inquadrare il QR, oppure aprire l'app Xhiro Pad e scrivere le 4 lettere del codice (si collega da solo alla quarta lettera), oppure "Ultima TV", oppure "📷 Inquadra il QR" (Android).
- **Installare l'app** (una volta): Android/Chrome: tasto "Installa l'app" nella pagina del telefono (o menu ⋮ → Installa app). iPhone/Safari: Condividi → "Aggiungi alla schermata Home". L'app si apre a schermo intero, in orizzontale, senza barre del browser.
- Si sceglie il pilota (due giocatori non possono avere lo stesso). Il Giocatore 1 è il capo: sceglie la pista e preme VIA.
- Gara: 1 telefono = schermo intero; 2 = due metà (sopra e sotto); 3 = tre riquadri più il quarto con mappa e classifica; 4 = quattro riquadri. L'IA riempie fino a 8 kart. La gara finisce quando arrivano tutti i giocatori.
- **Joystick, tre modi** (tasto in alto, la scelta resta salvata):
  - *Tasti*: ◀ ▶ grandi a sinistra.
  - *Scorri*: si appoggia il pollice e si trascina a destra o sinistra (sterzo graduale).
  - *Inclina*: si inclina il telefono come un volante ("centra" per azzerare).
  - A destra: SALTA (tenere = derapata), OGGETTO (mostra il nome dell'oggetto), SUPER (si riempie e pulsa quando è pronta), FRENO. Gas automatico. Vibra quando si è colpiti (Android; su iPhone con iOS 18 un piccolo scatto). Schermo sempre acceso.
- **Ritardo visibile**: il telefono mostra i millisecondi di andata e ritorno; la lobby della TV mostra "● N ms" per ogni telefono (verde sotto 45 ms, giallo sotto 110, rosso sopra).
- **Telefono scollegato o lento**: in gara la TV scrive "📶 segnale debole" o "📵 telefono scollegato, guida il computer"; dopo 1,5 s senza comandi guida l'IA. Il telefono si ricollega da solo ("Ricollegamento…") e rientra nello stesso posto con lo stesso pilota.

## Tecnica
- Connessione: PeerJS 1.5.4 incorporato (MIT), servizio gratuito `0.peerjs.com` solo per il primo contatto; poi WebRTC diretto. QR: qrcode-generator 1.4.4 (MIT), incorporato. Serve HTTPS (WebRTC, blocco schermo acceso, service worker).
- Server ICE: STUN di Google e di Cloudflare, TURN gratuito di PeerJS (`eu-0`/`us-0.turn.peerjs.com`, senza garanzie) per le reti che bloccano il collegamento diretto (es. telefono in 4G).
- **Due canali** sulla stessa connessione:
  - quello di PeerJS (affidabile, ordinato) per i messaggi JSON: `hi`, `lobby`, scelte, risultati;
  - `xk-fast` (negoziato, `id: 50`, `ordered: false`, `maxRetransmits: 0`) per i comandi e il ping: un pacchetto perso non blocca i successivi.
- **Comandi** (10 byte): `[1, seq lo, seq hi, sterzo int8 ×100, bit freno=1 salto=2, contatore salti, contatore oggetti, contatore super, rtt lo, rtt hi]`. Il telefono li manda a ogni cambio e comunque 60 volte al secondo durante la gara; la TV scarta quelli più vecchi dell'ultimo ricevuto (numero di sequenza). Le pressioni sono contatori: un tocco non si perde mai, anche se si perde un pacchetto. Ping `[2, n, rtt]` → pong `[3, n]` ogni 500 ms. Se il canale veloce non c'è (telefono vecchio): JSON `{t:'i', …}` sul canale normale.
- **TV**: senza comandi da 400 ms sterzo dritto; da 1,5 s guida l'IA (`kart.isPlayer = false`). Lo stesso telefono (id salvato) torna nello stesso posto; i posti dei telefoni spariti si riusano. Codice TV in `localStorage` (`xhiro-tvcode`); se il server PeerJS cade la TV riprova da sola (0,8 s, 1,6 s, … fino a 15 s) e al ritorno della rete.
- **Telefono**: ricollegamento se la TV non risponde da 3,5 s e la connessione WebRTC è rotta, oppure da 15 s in ogni caso (attese 0,3 s → 5 s); anche quando si torna nell'app (`visibilitychange`, `pageshow`, `online`).
- **App Xhiro Pad** (PWA): `tools/build.py` scrive `dist/pad/` con `manifest.webmanifest` (schermo intero, orizzontale), `sw.js` (prima la rete, poi la copia salvata: si apre anche con rete debole) e le icone (`assets/pad/`, disegnate da `tools/pad/icon.svg` con `tools/pad/icons.py`). Un'app nativa non sarebbe più veloce: la TV è un browser e il collegamento resta WebRTC. Se servisse l'app nel Play Store si può impacchettare la PWA (TWA) senza cambiare il codice.
- Codice: `src/scripts/03-multiplayer.js` (TV + telefono) e agganci nel gioco: più kart `isPlayer` (`opts.humans`), `race.players`, una telecamera per giocatore (`W3`), disegno a riquadri (`window.__xkViews`), pausa del disegno nella lobby (`window.__xkPause`), ponte `window.__xkCore`, fine gara quando arrivano tutti, vibrazione sugli eventi. Con lo schermo diviso: ombre spente e risoluzione ridotta; le gomme semplici dei kart lontani si scelgono con la telecamera più vicina.
- Debug: sulla TV `window.__mp.debug.pads()` (ritardo, età dell'ultimo comando, pacchetti), `kick(i)`, `code()`; sul telefono `window.__xkPad.state()`.

## Prove
- `python3 tests/tv.py --peerjs <percorso di peerjs>`: server PeerJS locale (`npm i peer`, poi `node_modules/.bin/peerjs`), una TV e due telefoni in Chromium. 14 controlli: collegamento, canale veloce, telefono tagliato e ricollegato nella lobby e in gara (stesso posto e pilota), VIA, sterzo, salti, flusso costante, modo Scorri, manifest, service worker, codice scritto a mano. Screenshot in `tests/out/tv-*.png`.
- Prova veloce senza rete: `?mptest=4&bot`. Con un server PeerJS locale: `?peerhost=127.0.0.1:9000`.

## Da fare / da verificare
- Prova vera con la TV e i telefoni (stessa Wi-Fi e telefono in 4G).
- Fluidità con 3–4 riquadri sulle smart TV; caricamento lento sulla TV (decodifica di tutti i kart).
- Dopo: coppe in multiplayer, gamepad Bluetooth, telecomando della TV per la lobby.

## Xhiro Mali (13/12/2026)

Anche Xhiro Mali (2D) fa da TV con questo protocollo: stesso prefisso `xhirokart-tv-`, stesso codice salvato `xhiro-tvcode`, stessa app Xhiro Pad (il QR di Mali punta a `../xhirokart/pad/`). Differenze: la lobby ha `g:'mali'` (il Pad mostra solo FRENO e GAS: bit 1 e bit 2 del byte 4), le città sono le 14 di Mali, i messaggi `st` hanno `txt` (es. «2° di 4 · mancano 310 m»). Prova: `xhiro-mali/tests/tv.py`.
