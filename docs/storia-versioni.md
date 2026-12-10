# Xhiro Kart · storia delle versioni (in breve)

Le note complete di ogni versione e i brief delle piste sono nel progetto claude.ai "gaming e dashboard" (`giochi/xhiro-kart/`).

## Idea (brief del 27/11/2026)
Gioco simile a Crash Team Racing con personaggi storici e mitologici albanesi e piste nelle città albanesi; oggetti e caos, la gara si ribalta fino all'ultima curva. Stile cartoon 3D low-poly arrotondato, teste grandi, kart tozzi. Palette: #E41E20 rosso · #1A1A1A nero · #FFC93C sole · #3FA7FF cielo · #5DD39E prato · #FF8A3D tetti · #F6F1E7 bianco calce. Gas automatico, derapata con SALTA, turbo al rilascio. PC: frecce, Spazio, X oggetto, C super, Esc pausa. Chi è più indietro pesca oggetti più forti.

## Tappe
- **v2–v31 (27/11–30/11)**: 12 città (Berat, Durrës, Tirana, Gjirokastër, Shkodër sotto la neve, Krujë nella nebbia, Valona nella notte del 28 Nëntori, Pogradec nel vento, Theth, Ksamil, Prizren, Gumenica), coppe con boss, qeleshe al posto delle casse, piloti Meshy, monumenti Meshy (torre di Durrës, Skënderbeu a Tirana, barca di Pogradec).
- **v16 (altro strumento)**: lingue IT/EN/SQ/DE, piloti a pagamento in demo, decal e sprite. Da qui la base è il file dell'utente.
- **v17**: arredo 3D Meshy, **scartato dall'utente**.
- **v18 (06/12)**: modalità TV con telefoni-joystick, schermo diviso fino a 4. Online dal 07/12.
- **v19 (09/12)**: kart Meshy nuovi per 8 piloti e 4 piloti nuovi (Jovan Bregu, Teto Ollga, E Bukura e Dheut, Hija → 20 piloti). Bomba tolta; Dordoleci → Hudhra (aglio); monete → byrek a triangolo; nuovi oggetti Shalqiri (anguria), Furgoni (furgon col pilota automatico), Opinga (respinge da dietro). Dettagli: `piloti-oggetti-v19.md`.
- **v20 (10/12)**: l'utente rielabora il gioco con ChatGPT (gomme rigide procedurali, nuove inquadrature nel garage, insegne dei settori sulle piste, nuovo menu, etichette degli oggetti, modelli kart aggiornati). Claude riduce le texture dei kart: da 36,7 a 24,98 MiB. È la base di questo repository.

## Regole dell'utente
- Nessun credito esterno: modelli solo da Meshy/Higgsfield dell'utente o disegnati nel codice.
- Pubblicare sul sito solo con il suo ok.
- Generazioni Higgsfield solo dopo stima dei crediti e conferma.

## Bug storici ancora da verificare
- Menu "Scegli la città": con molte città le carte sono strette e i nomi tagliati.
- Gumenica: onde che spingono anche con la stella; ballerini che girano senza passi.
- Prizren: picco di triangoli alla partenza; ponti di legno scuri visti di lato.
- Ksamil: alberghi visti da dietro senza finestre. Theth: prato troppo saturo, cascata in ombra.
- L'IA tocca ancora qualche muro a Durrës, Berat e Gjirokastër.
- Effetti delle super pensati per i vecchi modelli: da rifare sui modelli Meshy.
