#!/usr/bin/env python3
"""Video brevi della campagna social di Xhiro Kart (promo/clickbait/, ignorata da git), ripresi dal gioco vero.
1080x1920, 30 fps, senza audio (la musica si sceglie nell'app). Gancio in alto (albanese grande, italiano sotto),
gioco al centro (1080x920), «LUAJ FALAS · LINK NË BIO» e lo stemma in basso.
Il gioco gira senza GPU (swiftshader): ogni fotogramma si riprende con un orologio virtuale (~0,6 s l'uno), niente scatti.
Uso: python3 tools/build.py && python3 tools/clickbait.py [1 2 3 4 5]   (senza numeri: tutti; serve ffmpeg)
  1 qyteti    Qyteti yt është në lojë? (12 piste in 10 secondi)
  2 kucedra   Kuçedra është e padrejtë (Zjarr!: tre teste di fuoco su chi sta davanti)
  3 fuqia     Cila superfuqi është më e forta? (4 superpoteri, si vota nei commenti)
  4 tv        4 vetë · 1 TV · 0 konsol (schermo diviso, prova senza rete ?mptest=4)
  5 heronjte  Bëra një lojë me heronjtë tanë (18 piloti e le piste)"""
import asyncio, base64, os, re, shutil, subprocess, sys
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'promo', 'clickbait'); TMP = os.path.join(OUT, '_tmp'); os.makedirs(TMP, exist_ok=True)
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html') + '?unlock&nostat'
INK, SUN, RED, GREEN = '#1A1A1A', '#FFC93C', '#E41E20', '#5DD39E'
FPS = 30
def uri(path, mime): return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()
BADGE = uri(os.path.join(ROOT, 'assets', '00-shell-i18n', 'other', 'LOGO.bin'), 'image/svg+xml')
POR = lambda pid: uri(os.path.join(ROOT, 'assets', '04-game', 'images', pid + '.webp'), 'image/webp')
FONTS = '\n'.join(re.findall(r"@font-face\{font-family:'(?:Luckiest Guy|Fredoka)'[^}]*\}", open(os.path.join(ROOT, 'src', 'shell.html'), encoding='utf-8').read()))
CSS = FONTS + f"""body{{margin:0;overflow:hidden;position:relative;font-family:Fredoka;font-weight:700}}.ab{{position:absolute}}
.H{{font-family:'Luckiest Guy';color:{SUN};-webkit-text-stroke:14px {INK};paint-order:stroke fill;text-shadow:0 10px 0 {INK};line-height:.95;text-align:center}}
.I{{color:#fff;-webkit-text-stroke:9px {INK};paint-order:stroke fill;line-height:1.1;text-align:center}}
.pill{{position:absolute;font-family:'Luckiest Guy';background:{SUN};border:6px solid {INK};border-radius:60px;box-shadow:0 8px 0 {INK};padding:16px 36px 8px;color:{INK};white-space:nowrap}}
.tag{{position:absolute;font-family:'Luckiest Guy';border:6px solid {INK};border-radius:22px;box-shadow:0 7px 0 {INK};padding:12px 26px 4px;white-space:nowrap}}"""
PIL = [('skenderbeu', 'Skënderbeu'), ('teuta', 'Teuta'), ('genti', 'Genti'), ('alipasha', 'Ali Pashë'), ('kulshedra', 'Kuçedra'), ('zana', 'Zana'),
       ('babatomor', 'Baba Tomor'), ('drangue', 'Drangue'), ('tereza', 'Nënë Tereza'), ('kostandini', 'Kostandini'), ('qemali', 'Ismail Qemali'), ('boletini', 'Isa Boletini'),
       ('shote', 'Shote Galica'), ('nora', 'Nora e Kelmendit'), ('mamica', 'Mamica'), ('jovanbregu', 'Jovan Bregu'), ('ollga', 'Teto Ollga'), ('bukura', 'E Bukura e Dheut')]
TRACKS = [('theth', 'THETH'), ('prizren', 'PRIZREN'), ('shkoder', 'SHKODËR'), ('kruje', 'KRUJË'), ('tirana', 'TIRANA'), ('durres', 'DURRËS'),
          ('pogradec', 'POGRADEC'), ('berat', 'BERAT'), ('valona', 'VLORË'), ('gjirokaster', 'GJIROKASTËR'), ('ksamil', 'KSAMIL'), ('gumenica', 'GUMENICË')]

# orologio virtuale messo a gara partita: requestAnimationFrame, performance.now e setTimeout avanzano solo con __adv(ms)
VCLOCK = """(()=>{if(window.__adv)return;let VT=performance.now(),tid=1e6;const RQ=[],TQ=[];performance.now=()=>VT;
window.requestAnimationFrame=f=>{RQ.push(f);return RQ.length};window.cancelAnimationFrame=()=>{};
window.setTimeout=(f,d,...a)=>{const id=tid++;TQ.push({id,t:VT+(+d||0),f,a});return id};
const ct=window.clearTimeout;window.clearTimeout=id=>{const i=TQ.findIndex(x=>x.id===id);if(i>=0)TQ.splice(i,1);else ct(id)};
window.__adv=ms=>{const end=VT+ms;for(;;){TQ.sort((x,y)=>x.t-y.t);const n=TQ[0];if(!n||n.t>end)break;TQ.shift();VT=Math.max(VT,n.t);if(typeof n.f==='function')n.f(...n.a)}
 VT=end;for(const f of RQ.splice(0))f(VT)}})()"""
HIDE = '*{visibility:hidden!important}#c{visibility:visible!important}'

async def png(b, body, w, h, name, bg='transparent'):
    pg = await b.new_page(viewport={'width': w, 'height': h})
    await pg.set_content(f'<html><head><style>{CSS}body{{width:{w}px;height:{h}px;background:{bg}}}</style></head><body>{body}</body></html>')
    await pg.wait_for_timeout(400); p = os.path.join(TMP, name + '.png'); await pg.screenshot(path=p, omit_background=bg == 'transparent'); await pg.close(); return p

def hook(sq, it, size=118, top=250):
    return (f'<div class="ab H" style="left:30px;right:30px;top:{top}px;font-size:{size}px">{sq}</div>'
            f'<div class="ab I" style="left:40px;right:40px;bottom:34px;font-size:50px">{it}</div>')

class Game:
    """una pagina del gioco: si apre una volta e si fanno partire più gare"""
    def __init__(self, b, q='', ql='alta'): self.b, self.q, self.ql = b, q, ql  # ql: qualità grafica (con «media» niente bagliore: i superpoteri non sbiancano lo schermo)
    async def open(self, w=1080, h=920):
        self.pg = await self.b.new_page(viewport={'width': w, 'height': h}); self.errs = []
        self.pg.on('pageerror', lambda e: self.errs.append(str(e)[:200]))
        await self.pg.goto(GAME + '&q=' + self.ql + self.q); await self.pg.wait_for_function('window.__game && window.__xkCore', timeout=600000)
        self.ids = await self.pg.evaluate('window.__xkCore.ZB.map(c=>c.id)'); return self
    async def race(self, pid, track):
        pg = self.pg
        if await pg.evaluate('!!window.__adv'):  # l'orologio virtuale c'è già: si riapre la pagina per ripartire pulita
            await pg.close(); await self.open()
        await pg_eval(self.pg, f"window.__xkCore.start('gara', {self.ids.index(pid)}, 'normale', '{track}')")
        await self.wait_go()
    async def wait_go(self):
        await self.pg.wait_for_function('window.__game.race && window.__game.race.go', timeout=600000)
        await self.pg.evaluate('window.__game.race.bot=true'); await self.pg.evaluate(VCLOCK)
    async def rec(self, secs, name, skip=0.0, at=None, probe='0', hide=HIDE):
        """skip secondi senza riprendere, poi secs secondi di fotogrammi; at = {fotogramma: js} eseguito prima di quel fotogramma"""
        pg = self.pg; d = os.path.join(TMP, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        st = await pg.add_style_tag(content=hide) if hide else None
        for _ in range(round(skip * FPS)): await pg.evaluate(f'__adv({1000 / FPS})')
        out = []
        for i in range(round(secs * FPS)):
            if at and i in at: await pg.evaluate(at[i])
            await pg.evaluate(f'__adv({1000 / FPS})')
            await pg.screenshot(path=os.path.join(d, f'{i:05d}.jpg'), type='jpeg', quality=93)
            out.append(await pg.evaluate(probe))
        if st: await st.evaluate('e=>e.remove()')
        if self.errs: print('  errori JS:', self.errs); self.errs.clear()
        return d, out
async def pg_eval(pg, js): return await pg.evaluate(js)

def clip(v, ss, dur, top, bot, out, still=None):
    o = os.path.join(TMP, out + '.mp4'); n = str(max(1, round(dur * FPS)))
    if still:
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', str(FPS), '-i', still, '-frames:v', n]
    else:
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-start_number', str(round(ss * FPS)), '-i', os.path.join(v, '%05d.jpg'), '-i', top, '-i', bot,
               '-filter_complex', '[0:v]setsar=1,fps=30[g];color=c=0x1A1A1A:s=1080x1920:r=30[bg];[bg][g]overlay=0:600:shortest=1[a];[a][1:v]overlay=0:0[b];[b][2:v]overlay=0:1520',
               '-frames:v', n]
    subprocess.run(cmd + ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', '-r', str(FPS), '-an', o], check=True)
    return o

def join(parts, out):
    lst = os.path.join(TMP, out + '.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', os.path.join(OUT, out)], check=True)
    print('  ->', out, flush=True)

def endcard(title_sq, title_it, extra=''):
    return f'''{extra}<div class="ab H" style="left:40px;right:40px;top:700px;font-size:112px">{title_sq}</div>
        <div class="ab I" style="left:40px;right:40px;top:1010px;font-size:56px">{title_it}</div>
        <div class="pill" style="left:50%;transform:translateX(-50%);top:1180px;font-size:46px">LUAJ FALAS · LINK NË BIO</div>
        <img src="{BADGE}" style="position:absolute;left:50%;top:1330px;width:260px;transform:translateX(-50%) rotate(-6deg)">'''

# a che punto della gara usare il superpotere (secondi dopo il via) e cosa scrivere
SUPERS = [('skenderbeu', 'Skënderbeu', 'SULMI!', 'kruje'), ('drangue', 'Drangue', 'RRUFEJA!', 'pogradec'),
          ('zana', 'Zana', 'FLUTURIM!', 'ksamil'), ('alipasha', 'Ali Pashë', 'ULËRIMA E LUANIT!', 'gjirokaster')]

async def main():
    want = set(sys.argv[1:]) or {'1', '2', '3', '4', '5'}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox', '--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        bot = await png(b, f'''<div class="pill" style="left:50%;transform:translateX(-50%);top:34px;font-size:46px">LUAJ FALAS · LINK NË BIO</div>
            <img src="{BADGE}" style="position:absolute;left:50%;top:140px;width:170px;height:170px;transform:translateX(-50%) rotate(-6deg)">''', 1080, 400, 'basso')
        g = None

        if '1' in want:  # 12 piste
            print('1 qyteti', flush=True); g = g or await Game(b).open(); parts = []
            pids = ['genti', 'shote', 'nora', 'skenderbeu', 'ollga', 'teuta', 'kostandini', 'babatomor', 'qemali', 'alipasha', 'zana', 'drangue']
            for k, ((tid, nm), pid) in enumerate(zip(TRACKS, pids)):
                await g.race(pid, tid); v, _ = await g.rec(.8, f'q{k}', skip=2.0)
                top = await png(b, hook('Qyteti yt është<br>në lojë?', 'La tua città è nel gioco?', 104, 120)
                                + f'<div class="tag" style="left:50%;transform:translateX(-50%) rotate(-3deg);top:345px;font-size:76px;background:#fff;color:{INK}">{nm}</div>'
                                + f'<div class="ab I" style="right:40px;top:40px;font-size:40px">{k + 1}/12</div>', 1080, 600, f'tq{k}')
                parts.append(clip(v, 0, .8, top, bot, f'q{k}')); print('  ', nm, flush=True)
            end = await png(b, f'''<div class="ab H" style="left:40px;right:40px;top:380px;font-size:150px">NUK E<br>GJETE?</div>
                <div class="ab I" style="left:40px;right:40px;top:740px;font-size:64px">Non l'hai trovata?</div>
                <div class="ab H" style="left:40px;right:40px;top:930px;font-size:120px;color:#fff">SHKRUAJE<br>👇</div>
                <div class="ab I" style="left:40px;right:40px;top:1240px;font-size:54px">Scrivila nei commenti</div>
                <img src="{BADGE}" style="position:absolute;left:50%;top:1420px;width:240px;transform:translateX(-50%) rotate(-6deg)">''', 1080, 1920, 'end1', SUN)
            parts.append(clip(None, 0, 2.2, None, None, 'q-end', still=end)); join(parts, '1-qyteti-yt.mp4')

        if '2' in want:  # Kuçedra: super pronto un secondo dopo il via, lo usa appena ha un kart davanti
            print('2 kucedra', flush=True); gm = await Game(b, ql='media').open()
            await gm.race('kulshedra', 'berat')
            v, st = await gm.rec(6.0, 'k', skip=.5, at={40: 'window.__game.race.player.byrek=10'}, probe='window.__game.race.player.byrek')
            await gm.pg.close()
            used = next((i for i, s in enumerate(st) if i > 40 and s < 10), None); print('  Zjarr! al fotogramma', used, flush=True)
            a = max(0, (used or 30) - round(1.2 * FPS))
            t1 = await png(b, hook('KUÇEDRA ËSHTË<br>E PADREJTË', 'Kuçedra è ingiusta', 116, 160), 1080, 600, 'tk1')
            t2 = await png(b, hook('ZJARR!', 'tre teste di fuoco su chi sta davanti', 170, 230), 1080, 600, 'tk2')
            u = used or 30
            parts = [clip(v, a / FPS, (u - a) / FPS, t1, bot, 'k1'), clip(v, u / FPS, (min(len(st), u + round(3.2 * FPS)) - u) / FPS, t2, bot, 'k2')]
            end = await png(b, endcard('NDRYSHO<br>MENDJE.', 'Cambia idea: chi la batte? 👇',
                                       f'<img src="{POR("kulshedra")}" style="position:absolute;left:50%;top:250px;width:400px;height:400px;transform:translateX(-50%) rotate(-4deg);border-radius:50%;border:12px solid {INK}">'), 1080, 1920, 'end2', '#FFE9A8')
            parts.append(clip(None, 0, 2.2, None, None, 'k-end', still=end)); join(parts, '2-kucedra-e-padrejte.mp4')

        if '3' in want:  # 4 superpoteri, uno dopo l'altro, numerati: si vota nei commenti
            print('3 fuqia', flush=True); g = await Game(b, ql='media').open(); parts = []
            for k, (pid, nm, sup, tr) in enumerate(SUPERS):
                await g.race(pid, tr)
                v, st = await g.rec(7.0, f's{k}', skip=.5, at={30: 'window.__game.race.player.byrek=10'}, probe='window.__game.race.player.byrek')
                used = next((i for i, s in enumerate(st) if i > 30 and s < 10), None); print(f'  {nm}: {sup} al fotogramma {used}', flush=True)
                u = used if used is not None else 30; a = max(0, u - round(.5 * FPS)); e = min(len(st), u + round(2.4 * FPS))
                top = await png(b, hook('CILA ËSHTË<br>MË E FORTA?', 'Quale superpotere è il più forte?', 108, 120)
                                + f'<div class="tag" style="left:50%;transform:translateX(-50%) rotate(-3deg);top:330px;font-size:64px;background:{SUN};color:{INK}">{k + 1}. {nm} · {sup}</div>', 1080, 600, f'ts{k}')
                parts.append(clip(v, a / FPS, (e - a) / FPS, top, bot, f's{k}'))
            cells = ''.join(f'''<div style="position:absolute;left:{90 + (k % 2) * 470}px;top:{260 + (k // 2) * 360}px;width:430px;text-align:center">
                <img src="{POR(pid)}" style="width:230px;height:230px;border-radius:50%;border:10px solid {INK};background:#fff">
                <div class="tag" style="position:relative;display:inline-block;font-size:44px;background:{SUN};color:{INK};margin-top:-10px">{k + 1}. {sup if len(sup) < 12 else 'ULËRIMA!'}</div></div>''' for k, (pid, nm, sup, tr) in enumerate(SUPERS))
            end = await png(b, cells + f'''<div class="ab H" style="left:40px;right:40px;top:1040px;font-size:104px">1, 2, 3 APO 4?</div>
                <div class="ab I" style="left:40px;right:40px;top:1170px;font-size:56px">Scrivi il numero nei commenti 👇</div>
                <div class="pill" style="left:50%;transform:translateX(-50%);top:1300px;font-size:46px">LUAJ FALAS · LINK NË BIO</div>
                <img src="{BADGE}" style="position:absolute;left:50%;top:1440px;width:230px;transform:translateX(-50%) rotate(-6deg)">''', 1080, 1920, 'end3', '#FFE9A8')
            parts.append(clip(None, 0, 2.6, None, None, 's-end', still=end)); join(parts, '3-cila-superfuqi.mp4'); await g.pg.close(); g = None

        if '4' in want:  # schermo diviso in 4 (prova senza rete, i "telefoni" guidano col computer)
            print('4 tv', flush=True)
            g4 = Game(b, '&mptest=4&city=durres'); await g4.open()
            await g4.wait_go()
            v, _ = await g4.rec(6.0, 't', skip=1.5, hide='#bPause,#bShot,.pbtn{visibility:hidden!important}')
            t1 = await png(b, hook('4 VETË · 1 TV<br>0 KONSOL', '4 persone, 1 TV, nessuna console', 112, 160), 1080, 600, 'tt1')
            t2 = await png(b, hook('TELEFONI<br>= TIMON', 'il telefono è il volante', 128, 160), 1080, 600, 'tt2')
            parts = [clip(v, 0, 3.0, t1, bot, 't1'), clip(v, 3.0, 3.0, t2, bot, 't2')]
            end = await png(b, endcard('ME KË DO<br>TË LUAJE?', 'Con chi giocheresti? Taggalo 👇',
                                       '<div class="ab H" style="left:40px;right:40px;top:300px;font-size:200px">📺</div>'), 1080, 1920, 'end4', SUN)
            parts.append(clip(None, 0, 2.2, None, None, 't-end', still=end)); join(parts, '4-nje-tv-kater-veta.mp4')
            await g4.pg.close()

        if '5' in want:  # i 18 piloti, poi il gioco
            print('5 heronjte', flush=True); g = await Game(b, ql='media').open(); parts = []
            for k, (pid, nm) in enumerate(PIL):
                c = await png(b, f'''<div class="ab H" style="left:30px;right:30px;top:230px;font-size:104px">BËRA NJË LOJË<br>ME HERONJTË TANË</div>
                    <div class="ab I" style="left:40px;right:40px;top:500px;font-size:50px">Ho fatto un gioco con i nostri eroi</div>
                    <img src="{POR(pid)}" style="position:absolute;left:50%;top:680px;width:540px;height:540px;transform:translateX(-50%) rotate({(-4, 3, -2, 4)[k % 4]}deg);border-radius:50%;border:12px solid {INK};box-shadow:0 14px 0 {INK};background:#fff">
                    <div class="tag" style="left:50%;transform:translateX(-50%) rotate(-3deg);top:1250px;font-size:72px;background:{SUN};color:{INK}">{nm}</div>
                    <div class="ab I" style="right:40px;top:60px;font-size:40px">{k + 1}/18</div>''', 1080, 1920, f'p{k}', '#FFE9A8')
                parts.append(clip(None, 0, .2 if k else .7, None, None, f'p{k}', still=c))
            for k, (pid, tr, sq, it) in enumerate([('teuta', 'durres', '12 PISTA', '12 piste delle nostre città'), ('kulshedra', 'berat', 'SUPERFUQI', 'ogni eroe ha il suo superpotere')]):
                await g.race(pid, tr)
                at = {0: 'window.__game.race.player.byrek=10'} if k == 1 else None
                v, _ = await g.rec(2.0, f'h{k}', skip=1.5, at=at)
                parts.append(clip(v, 0, 2.0, await png(b, hook(sq, it, 128, 230), 1080, 600, f'th{k}'), bot, f'h{k}'))
            end = await png(b, f'''<img src="{BADGE}" style="position:absolute;left:50%;top:330px;width:620px;transform:translateX(-50%) rotate(-6deg)">
                <div class="ab H" style="left:40px;right:40px;top:1020px;font-size:112px">FALAS.<br>EDHE NË TV.</div>
                <div class="ab I" style="left:40px;right:40px;top:1290px;font-size:54px">Gratis. Anche sulla TV.</div>
                <div class="pill" style="left:50%;transform:translateX(-50%);top:1420px;font-size:46px">LINK NË BIO</div>''', 1080, 1920, 'end5', SUN)
            parts.append(clip(None, 0, 2.4, None, None, 'h-end', still=end)); join(parts, '5-bera-nje-loje.mp4')
        await b.close()
    shutil.rmtree(TMP)
    print('promo/clickbait/:', ', '.join(sorted(os.listdir(OUT))))

if __name__ == '__main__':
    asyncio.run(main())
