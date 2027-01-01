#!/usr/bin/env python3
"""Divide il gioco (un HTML unico) in sorgenti modificabili.
  src/shell.html          pagina con i segnaposto <!--SCRIPT:n-->
  src/scripts/NN-nome.js  gli script (codice leggibile)
  assets/...              file binari estratti dalle stringhe base64 (kart .glb, ritratti .webp, ...)
Nel codice ogni asset diventa  __ASSET__percorso__  (build.py lo rimette in base64).
Uso: python3 tools/split.py gioco.html
"""
import re, sys, os, base64, json, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {0: 'shell-i18n', 1: 'peerjs', 2: 'qrcode', 3: 'multiplayer', 4: 'game', 5: 'sw', 6: 'ads'}
MAGIC = [(b'glTF', 'glb'), (b'RIFF', 'webp'), (b'\x89PNG', 'png'), (b'\xff\xd8', 'jpg'), (b'OggS', 'ogg'), (b'ID3', 'mp3'), (b'wOF2', 'woff2'), (b'wOFF', 'woff')]
def ext_of(b):
    for m, e in MAGIC:
        if b.startswith(m): return e
    return 'bin'
def safe(n): return re.sub(r'[^A-Za-z0-9_.-]+', '_', n)[:60] or 'x'
def main(src):
    html = open(src, encoding='utf-8').read()
    scripts = list(re.finditer(r'(<script[^>]*>)(.*?)(</script>)', html, re.S))
    shell, pos, out = [], 0, []
    used = set(); manifest = {}
    for n, m in enumerate(scripts):
        shell.append(html[pos:m.start(2)]); shell.append(f'<!--SCRIPT:{n}-->'); pos = m.end(2)
        code = m.group(2); name = f'{n:02d}-{NAMES.get(n, "script")}'
        def rep(mm):
            pre, prefix, b64 = mm.group(1), mm.group(2) or '', mm.group(3)
            try: raw = base64.b64decode(b64, validate=True)
            except Exception: return mm.group(0)
            if base64.b64encode(raw).decode() != b64: return mm.group(0)   # non ricostruibile identico
            key = re.findall(r'([A-Za-z0-9_$]+)["\']?\s*:\s*["\']?$', code[max(0, mm.start() - 80):mm.start()] )
            base = safe(key[-1]) if key else 'asset'
            e = ext_of(raw); folder = {'glb': 'karts' if n == 4 else 'models'}.get(e, 'images' if e in ('webp', 'png', 'jpg') else 'other')
            p = f'{name}/{folder}/{base}.{e}'; k = 2
            while p in used: p = f'{name}/{folder}/{base}-{k}.{e}'; k += 1
            used.add(p); os.makedirs(os.path.join(ROOT, 'assets', os.path.dirname(p)), exist_ok=True)
            open(os.path.join(ROOT, 'assets', p), 'wb').write(raw)
            manifest[p] = {'prefix': prefix, 'bytes': len(raw)}
            return f'{pre}{prefix}__ASSET__{p}__'
        # stringhe base64 lunghe, con o senza prefisso data:
        code2 = re.sub(r'(["\'`])(data:[a-z]+/[a-z0-9.+-]+;base64,)?([A-Za-z0-9+/]{1500,}={0,2})(?=["\'`])', rep, code)
        code2 = re.sub(r'(const xkSigle = \{)[^}]*\}', r'\1/*XK_KART*/}', code2)  # i kart sono file a parte: le sigle le rimette build.py
        out.append((name, code2))
    shell.append(html[pos:])
    os.makedirs(os.path.join(ROOT, 'src', 'scripts'), exist_ok=True)
    open(os.path.join(ROOT, 'src', 'shell.html'), 'w', encoding='utf-8').write(''.join(shell))
    for name, code in out: open(os.path.join(ROOT, 'src', 'scripts', name + '.js'), 'w', encoding='utf-8').write(code)
    json.dump({'scripts': [n for n, _ in out], 'assets': manifest}, open(os.path.join(ROOT, 'src', 'manifest.json'), 'w'), indent=1)
    print(len(out), 'script,', len(manifest), 'asset')
if __name__ == '__main__': main(sys.argv[1])
