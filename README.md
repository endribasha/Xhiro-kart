# Xhiro Kart

Gioco di kart in 3D con eroi e mostri albanesi, a tutto gas di città in città. Si gioca nel browser su PC, telefono e TV (con i telefoni come joystick).

- Online: https://endribasha.com/giochi/xhirokart/ · TV: https://endribasha.com/giochi/xhirokart/?tv
- Costruire il gioco: `python3 tools/build.py` → `dist/index.html` (un solo file, apribile con doppio clic)
- Prova automatica: `pip install -r requirements.txt && python3 -m playwright install chromium`, poi `python3 tests/play.py --pilot genti --track tirana --close`
- Strumenti per i modelli dei kart: `npm install`, poi `node tools/kart/kartnew.mjs ...`

Istruzioni complete (struttura, regole, lavori aperti): [CLAUDE.md](CLAUDE.md).

Modelli 3D: creati dall'autore con Meshy e Higgsfield o disegnati nel codice. Librerie incluse: three.js (MIT), PeerJS (MIT), qrcode-generator (MIT).
