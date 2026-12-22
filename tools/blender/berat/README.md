# Berat in Blender

Modelli, materiali e monte Tomorr della pista di Berat, fatti da zero con script (niente Meshy, niente ChatGPT, niente modelli di altri).

```
python3 -m venv v && v/bin/pip install bpy==5.3.1 OpenEXR pillow numpy scipy
mkdir -p W/tex
v/bin/python materiali.py W/tex <nome>      # pietra coppi intonaco legno ciottoli finestre foglie (~40 s con 4 in parallelo)
v/bin/python modelli.py W/berat-grezzo.glb  # case, mura, torri, moschee, chiesa, alberi (3 s)
v/bin/python tomorr.py W/tomorr.glb W/tomorr.png
node tools/blender/berat/monta.mjs W        # dalla radice: comprime e scrive assets/04-game/berat/
python3 tools/build.py
```
`anteprima.py` = foto Cycles di un modello con i suoi materiali.
