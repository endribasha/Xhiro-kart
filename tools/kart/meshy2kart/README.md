# meshy2kart: dai GLB Meshy originali ai kart del gioco

Usato il 12/12/2026 per 13 piloti (alipasha, babatomor, boletini, bukura, drangue, jovanbregu, kostandini, kulshedra, mamica, ollga, skenderbeu, tereza, teuta). I GLB originali (Meshy, texture 4K, ~10k triangoli, 20–40 MB l'uno) sono nella cartella Drive "piloti" dell'utente insieme allo zip della vecchia versione del gioco: **non** si mettono nel repository.

Cosa fa: orienta il modello (+Z avanti, +Y su, terra a 0, lungo 1,9), **ingrandisce la testa nella texture** (isole UV della testa × `hs`, default 3, poi ripacchettate), ricuoce il colore dalla texture 4K in una texture 1024 (cotta a 2048 e ridotta), trova le ruote. La geometria resta quella di Meshy.

Serve: `pip install bpy` (Blender come modulo Python), Node con `@gltf-transform/*`, `meshoptimizer`, `sharp` (già in `package.json`).

## Passi

1. **Misura** (solo per un pilota nuovo): `python3 tools/kart/meshy2kart/measure.py <modello.glb> <fwd> /tmp/m_<id>`. Guarda `_front.png`: altezza degli occhi, centro e mezza larghezza della testa all'altezza degli occhi, in frazioni dell'altezza del modello (la foto copre da 0,42 H a 1,02 H; dati in `.json`). Scrivi i valori in `piloti.json`.
2. **Costruisci**: `python3 tools/kart/meshy2kart/run.py <cartella GLB Meshy> <uscita> [id ...]` (3 in parallelo, ~30 s l'uno).
3. **Ruote**: `build.py` le cerca da solo, ma può sbagliare. Per un kart già nel gioco conviene tenere le sue: `python3 tools/kart/meshy2kart/extras.py assets/04-game/karts/<id>.glb <uscita>/<id>_game.json`. Per un pilota nuovo, controlla `<uscita>/<id>_meta.json` e, se serve, `wheels.py <uscita>/<id>_raw.glb` (più affidabile per Mamica e Ollga). Corrette a mano: Teuta (ruote del vecchio modello), Mamica, Ollga; tutte le altre rese simmetriche (media delle coppie). Baba Tomor è una slitta: niente ruote (`nowheels`).
4. **Impacchetta**: `node tools/kart/wrapkart.mjs <uscita>/<id>_raw.glb <meta.json> assets/04-game/karts/<id>.glb` (texture WebP q80, geometria quantizzata e meshopt; 250–540 KB a kart).
5. Nel gioco il pilota deve stare in `XK_RAW` (04-game.js) e avere `portraitMarks[id]` (occhi, mezza larghezza testa: gli stessi valori del passo 1).
6. Prova: `tests/faces.py`, `tests/studio.py --close`, `tests/play.py --pilot <id> --close`.

Rifare teuta con questi passi dà un file identico byte per byte a quello nel gioco.

Altri strumenti: `tools/kart/simplify.mjs` (meno triangoli: Tereza da 184k a ~26k prima di `run.py`), `tools/kart/unmeshopt.mjs` (apre in Blender un kart del gioco, per misurarlo).
