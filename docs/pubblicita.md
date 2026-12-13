# Pubblicità (Google AdSense) in Xhiro Kart e Xhiro Mali

Stato al 13/12/2026: **codice pronto e provato, pubblicità spenta**. L'ID editore c'è (`ca-pub-6049267091457261`, pubblico:
compare anche in ads.txt), ma `ADS.accese` resta `false` finché Google non approva il sito e non è pubblicato il messaggio di
consenso per l'Europa. Manca ancora l'ID del banner (`ADS.menuSlot`). Niente è pubblicato sul sito.

## Come funziona

Un solo modulo, `XAD`, uguale nei due giochi: `src/scripts/06-ads.js` in Xhiro Kart e lo stesso testo dentro
`xhiro-mali/src/index.html` (se lo cambi, cambialo in tutti e due).

- **Spenta** finché `ADS.accese` è `false` (o manca `ADS.client`). Con `accese: true` si accende solo su `endribasha.com`;
  con `?adtest` anche prima (annunci di prova di Google). Spenta su televisori e console
  (col telecomando si rischiano clic per sbaglio) e con `?noads`. L'app Xhiro Pad non ha pubblicità.
- **Annuncio a schermo intero a fine gara** (H5 Games Ads di Google, `adBreak` di tipo `next`):
  - Kart: quando si lascia la schermata dei risultati o la classifica della coppa (Rigioca, Cambia pilota, Menu, Avanti).
    Mai durante una partita con i telefoni-joystick (sulla TV nessuno potrebbe chiuderlo).
  - Mali: quando si lascia la fine di una gara (PROSSIMA / RIPROVA / COPPE, ANCORA, MENU) o di una corsa in avventura.
  - Decide Google se mostrarlo. Tra due annunci passano almeno 45 s (`ADS.freq`; il minimo ammesso è 30 s), quindi di solito
    uno per gara. Mentre è sullo schermo il gioco è fermo e muto, e riparte da solo quando si chiude.
- **Banner 320×50 nel menu principale**, in basso a destra, ad almeno 36 px da ogni pulsante e 8 px dai testi; se non c'è posto
  non compare (e non viene chiesto a Google). Etichetta «Annunci pubblicitari» (Google ammette solo questa o «Link sponsorizzati»;
  in Kart è tradotta).
  - Per fargli posto, solo quando il banner è acceso (classe `xad-m` su `<html>`): Kart sul telefono nasconde il suggerimento dei
    tasti; Mali sul telefono rimpicciolisce il logo e toglie motto e suggerimento, sul PC accorcia il suggerimento.
- `XAD.privacy()` riapre il messaggio del consenso di Google (se servisse un link nostro nei giochi).

Prove: `?adsim` (annunci finti, senza rete: banner tratteggiato e annuncio grigio di 4 s), `?adtest` (annunci di prova di Google,
serve l'ID), `?noads`.

## Cosa deve fare Endri (una volta sola)

1. Creare l'account su https://adsense.google.com con il suo account Google (dati fiscali e di pagamento) e aggiungere il sito
   `endribasha.com`.
2. Verifica del sito: in AdSense scegliere il metodo **«Tag meta»** (non lo snippet di codice: caricherebbe lo script
   pubblicitario in tutte le pagine del sito, mentre gli annunci sono solo nei giochi, che lo caricano da soli). Il tag
   `<meta name="google-adsense-account" content="ca-pub-6049267091457261">` e `ads.txt` sono pronti nel ramo `pubblicita` del
   sito: vanno pubblicati, poi in AdSense si preme «Verifica».
3. Aspettare che Google approvi il sito (di solito da qualche giorno a qualche settimana).
4. **Privacy e messaggi → Normative europee (GDPR)**: creare e pubblicare il messaggio di consenso per `endribasha.com`, in italiano.
   È la piattaforma di consenso di Google, già certificata: senza, in Europa gli annunci sono molto limitati.
5. **Annunci automatici: spenti** per `endribasha.com`. Altrimenti Google aggiunge annunci suoi dentro i giochi.
6. **Annunci → Per unità pubblicitaria → Annunci display**: nome «Menu giochi 320x50», dimensione fissa 320×50. Copiare il
   numero `data-ad-slot`.
7. **Candidare i giochi a H5 Games Ads** (modulo su https://adsense.google.com/start/h5-beta/). Senza questa approvazione il banner
   funziona ma gli annunci a fine gara no. L'approvazione non è garantita.
8. Mandarmi l'**ID del banner** (`data-ad-slot`; l'ID editore c'è già). Non è segreto: sta nel codice della pagina.

Attenzione: non cliccare mai i propri annunci e non chiedere agli amici di farlo. Google chiude gli account per i clic non validi.
Per provare si usa `?adtest`.

## Cosa faccio io quando Google ha approvato

1. `ADS.menuSlot` e `ADS.accese: true` in `src/scripts/06-ads.js` e in `xhiro-mali/src/index.html`, poi build dei due giochi.
2. Prova sul sito con `?adtest`. Controllo dove compare il link «Impostazioni privacy e cookie» di Google: non deve coprire i
   pedali di Mali o i comandi di Kart.
3. Sito, ramo locale `pubblicita`: tag meta, `public/ads.txt` (con l'ID vero) e informativa aggiornata. Se si pubblica in un
   giorno diverso dal 13/12/2026, aggiornare la data dell'informativa e `PRIVACY_VERSION` (`worker/index.js`).
4. Pubblico giochi e sito solo con l'ok di Endri.

Se il ramo `pubblicita` del sito non c'è più (il contenitore di lavoro è temporaneo): il tag meta va nel `<head>` di
`src/layouts/Base.astro`, e il testo dell'informativa da aggiungere è qui sotto: va prima della sezione «Cookie» di
`src/pages/privacy.astro`, che a sua volta va riscritta come indicato.

```html
      <h2>Pubblicità nei giochi (Google AdSense)</h2>
      <p>Nei giochi Xhiro Kart (<a href="/giochi/xhirokart/">/giochi/xhirokart/</a>) e Xhiro Mali (<a href="/giochi/xhiromali/">/giochi/xhiromali/</a>) possono comparire annunci di Google AdSense: un piccolo banner nel menu e, a volte, un annuncio a schermo intero quando finisce una gara. Le altre pagine del sito non hanno pubblicità.</p>
      <p>Gli annunci li sceglie e li mostra Google (Google Ireland Limited), che per farlo usa cookie e tecnologie simili, anche di fornitori terzi: servono a mostrare annunci basati sulle tue visite a questo e ad altri siti (annunci personalizzati), a non mostrarti troppe volte lo stesso annuncio, a contare le visualizzazioni e a prevenire le frodi. Per questi dati Google è titolare autonomo del trattamento: come li usa lo spiega in <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">«Come Google utilizza le informazioni dei siti o delle app che utilizzano i nostri servizi»</a>. Google e i suoi partner possono trattarli anche fuori dall'Unione europea, con le garanzie previste dal GDPR.</p>
      <p>Nell'Unione europea, nello Spazio economico europeo, nel Regno Unito e in Svizzera, la prima volta che apri un gioco Google ti chiede il consenso con un suo messaggio: puoi accettare, rifiutare o scegliere finalità e fornitori uno per uno. Se rifiuti, possono comparire annunci non personalizzati. Puoi cambiare le tue scelte in qualsiasi momento dal link «Impostazioni privacy e cookie» che compare nei giochi. Base giuridica: il tuo consenso (art. 6.1.a GDPR). Puoi anche disattivare gli annunci personalizzati di Google su <a href="https://myadcenter.google.com" rel="noopener">Il mio Centro annunci</a> e quelli di altre aziende su <a href="https://www.youronlinechoices.eu" rel="noopener">youronlinechoices.eu</a>.</p>

      <h2>Cookie</h2>
      <p>Il sito non usa cookie di profilazione. Solo le pagine dei giochi, dove ci sono gli annunci, usano i cookie di Google descritti sopra, con il tuo consenso dove la legge lo richiede. I giochi salvano nel browser i progressi, le impostazioni e il segno "già visto" delle statistiche: restano sul tuo dispositivo e non servono a riconoscerti.</p>
```

`public/ads.txt`:

```
google.com, pub-6049267091457261, DIRECT, f08c47fec0942fa0
```
