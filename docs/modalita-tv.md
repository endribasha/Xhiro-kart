# Xhiro Kart · modalità TV (06–07/12/2026)

## Online
- **https://endribasha.com/giochi/xhirokart/?tv** (TV) · https://endribasha.com/giochi/xhirokart/ (gioco normale) · telefoni: `.../xhirokart/pad/?pad=CODICE` (pagina leggera, ~200 KiB).
- Il gioco sta nel repository del sito `endribasha/sito-endribasha`, cartella `public/giochi/xhirokart/` (`index.html`, `pad/index.html`, `manifest.json`, `icon-192.png`, `icon-512.png`; niente service worker). Cloudflare Workers pubblica da solo ogni commit su `main` in 2–3 minuti. `/giochi/*` è nascosto ai motori di ricerca (`public/_headers`).
- Limite di Cloudflare: 25 MiB per file.

## Come si usa
- TV o PC: aprire l'indirizzo con `?tv` (la lobby si apre subito; da salvare come scorciatoia) oppure premere "📺 Gioca in TV" nel titolo.
- Telefono: inquadrare il QR. Si sceglie il pilota (due giocatori non possono avere lo stesso). Il Giocatore 1 è il capo: sceglie la pista e preme VIA.
- Gara: 1 telefono = schermo intero; 2 = due metà (sopra e sotto); 3 = tre riquadri più il quarto con mappa e classifica; 4 = quattro riquadri. L'IA riempie fino a 8 kart. La gara finisce quando arrivano tutti i giocatori.
- Joystick: tasti ◀ ▶ oppure inclinazione ("centra" per azzerare), SALTA (tenere = derapata), OGGETTO, SUPER, FRENO; gas automatico. Vibra quando si è colpiti (solo Android). Schermo sempre acceso. A fine gara il capo sceglie "Rivincita" o "Cambia pista o piloti".
- Telefono scollegato: guida l'IA finché non si riapre il QR; si rientra nello stesso posto.

## Tecnica
- Connessione: PeerJS 1.5.4 incorporato (MIT), servizio gratuito `0.peerjs.com` solo per il primo contatto; poi WebRTC diretto. QR: qrcode-generator 1.4.4 (MIT), incorporato.
- Serve HTTPS (WebRTC, blocco schermo acceso).
- Codice: `src/scripts/03-multiplayer.js` (TV + controller) e agganci nel gioco: più kart `isPlayer` (`opts.humans`), `race.players`, una telecamera per giocatore (`W3`), disegno a riquadri (`window.__xkViews`), pausa del disegno nella lobby (`window.__xkPause`), ponte `window.__xkCore`, fine gara quando arrivano tutti, vibrazione sugli eventi. Con lo schermo diviso: ombre spente e risoluzione ridotta.
- Input dal telefono: `{t:'i', s, b, h, ic, uc}` (sterzo, freno, salto, contatori oggetto/super); input scaduto dopo 1,2 s.
- Prove locali: server PeerJS locale con `?peerhost=127.0.0.1:9000`; prova veloce senza rete: `?mptest=4&bot`.

## Da fare / da verificare
- Prova vera con la TV e i telefoni sulla stessa rete Wi-Fi (con reti diverse, es. 4G, alcune connessioni richiedono un server TURN).
- Fluidità con 3–4 riquadri sulle smart TV; caricamento lento sulla TV (decodifica di tutti i kart).
- Dopo: coppe in multiplayer, gamepad Bluetooth, telecomando della TV per la lobby.
