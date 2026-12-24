#!/usr/bin/env python3
"""Meme per Instagram (1080x1350), in albanese, con i piloti illustrati. uso: meme.py -> NN-nome.png"""
import os, re
from playwright.sync_api import sync_playwright
Q = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(Q))
FONT = '\n'.join(re.findall(r"@font-face\s*\{[^}]*?\}", open(f'{R}/src/shell.html').read())[:4])
S = lambda n: f'file://{R}/docs/arte/scelta/{n}.webp'; K = lambda n: f'file://{R}/docs/arte/kart/{n}.webp'; F = lambda n: f'file://{Q}/foto/{n}.jpg'; C = lambda n: f'file://{R}/assets/04-game/citta/{n}.webp'
CSS = FONT + """*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;background:#f4ecdd;padding:44px;font-family:Fredoka;display:flex;flex-direction:column;gap:22px;position:relative}
h1{font:700 66px/1.12 Fredoka;color:#1a1a1a;letter-spacing:-.01em;padding:0 6px}.g{flex:1;display:grid;gap:18px;min-height:0}.p{position:relative;overflow:hidden;border:7px solid #1a1a1a;background:#5c1f97 center/cover;background-repeat:no-repeat;border-radius:10px;min-height:0}
.t{position:absolute;left:0;right:0;bottom:0;background:#fff;border-top:7px solid #1a1a1a;padding:12px 16px 14px;font:700 37px/1.12 Fredoka;color:#1a1a1a;text-align:center}.e{position:absolute;left:14px;top:14px;background:#ffc93c;border:5px solid #1a1a1a;border-radius:12px;padding:8px 18px 9px;font:700 36px/1.1 Fredoka;color:#1a1a1a}
.b{position:absolute;background:#fff;border:6px solid #1a1a1a;border-radius:38px;padding:16px 30px 20px;font:700 46px/1.12 Fredoka;color:#1a1a1a;text-align:center}.logo{position:absolute;right:26px;top:26px;width:104px}h1{padding-right:110px}
.sh{font-family:'Luckiest Guy';font-weight:400;font-size:62px;line-height:1;color:#e41e20;padding-top:20px;padding-bottom:6px}"""
def p(img, t='', e='', zoom='cover', pos='50% 20%', x='', cl=''): return f'<div class="p" style="background-image:url({img});background-size:{zoom};background-position:{pos}">' + (f'<div class="e">{e}</div>' if e else '') + (f'<div class="t {cl}">{t}</div>' if t else '') + x + '</div>'
def q(*pp, r='1fr 1fr', c='1fr 1fr'): return f'<div class="g" style="grid-template-rows:{r};grid-template-columns:{c}">' + ''.join(pp) + '</div>'
GARA = p(K('06-genti'), 'BRRRUUUM!', 'Radari: 140', '100%', '50% 12%', cl='sh')
MEME = {
 '01-gishtat': ("Pa më trego ç’di të bësh me gishta…", q(
    '<div style="grid-column:1/3;display:grid;grid-template-columns:1fr 1fr;border:7px solid #1a1a1a;border-radius:10px;overflow:hidden">' + f'<div style="background:url({S("10-mamica")}) 50% 22%/112%"></div><div style="background:url({S("06-genti")}) 50% 22%/112%;border-left:7px solid #1a1a1a"></div></div>',
    p(K('15-skenderbeu'), 'Marr kthesën', pos='50% 12%'), p(K('05-drangue'), 'Ndez turbon', pos='50% 12%'), p(F('salto'), 'E hedh shokun në qiell', pos='50% 14%'), p(F('pari'), 'Dal i pari', pos='50% 32%'), r='1.12fr 1fr 1fr')),
 '02-e-verdha': ("Kur semafori bëhet i verdhë:", q(p(S('18-zana'), 'Frenon', 'Zvicër'), p(S('13-qemali'), 'Ndalon që 100 metra larg', 'Gjermani'), p(S('06-genti'), 'Mendohet pak', 'Itali'), p(K('09-kulshedra'), 'TURBOOO!', 'Shqipëri', zoom='125%', pos='50% 25%', cl='sh'))),
 '03-shoferet': ("4 llojet e shoferëve në Tiranë. Cili je ti?", q(p(S('01-alipasha'), 'Parkon në mes të rrugës. «Dy minuta e kam»'), p(S('13-qemali'), 'Ecën me 20. Në korsinë e majtë'), p(S('03-boletini'), 'Ka humbur rrugën, por s’e pranon'), p(S('14-shote'), 'I bie borisë para se të bëhet jeshile'))),
 '04-vetem-nje-gare': ("«Vetëm një garë, zemër, dhe erdha»", q(p(S('14-shote'), '«Mirë, shpirt»', '20:00', '100%', '50% 0'), p(S('14-shote'), '«…»', '22:00', '165%', '50% 24%'), p(S('14-shote'), '«Po të pres»', '00:00', '250%', '50% 27%'), p(S('14-shote'), 'Sonte fle në ballkon', '03:00', '400%', '49% 26.5%'))),
 '05-pese-minuta': ("Shoku yt: «Jam 5 minuta larg!»", q(p(S('06-genti') + '),linear-gradient(#4b1583,#3b0f6b', zoom='auto 112%,cover', x='<div style="position:absolute;top:0;bottom:0;left:30%;width:12%;background:linear-gradient(90deg,#45137a 28%,#45137a00)"></div><div class="b" style="left:26px;top:150px;font-size:42px">Erdha, erdha!<br>Jam te semafori!</div>', pos='100% 20%'), p(C('ksamil'), 'Ku është në të vërtetë: Ksamil', pos='60% 50%'), r='1.25fr 1fr', c='1fr')),
 '06-kusheriri': ("Kushëriri që jeton në Gjermani:", q(p(K('13-qemali'), 'Me rrip. Me 30. U lë rrugën këmbësorëve', 'Në Gjermani', '100%', '50% 5%'), p(K('09-kulshedra'), 'HAPUNI SE ERDHAAA!', 'Sapo kalon kufirin', '100%', '50% 8%', cl='sh'), c='1fr')),
 '07-gps': ("GPS: «Kthehu djathtas»", q(p(S('03-boletini'), '«Ç’di ai? E di vetë rrugën»', 'Ora 10:00'), p(S('03-boletini'), '«Është rrugë e shkurtër»', 'Ora 12:00', '165%', '50% 24%'), p(S('03-boletini'), '«Mos fol, po mendoj»', 'Ora 15:00', '250%', '50% 30%'), p(C('theth'), '«Kush e vuri këtë mal këtu?!»', 'Ora 18:00', pos='50% 50%'))),
 '08-mami': ("Mami: «Po ecën ngadalë, apo jo?»", q(p(S('05-drangue'), '«Po, mami. Shumë ngadalë»', 'Në telefon', pos='50% 52%'), p(K('05-drangue'), 'BRRRUUUM!', 'Në të vërtetë', '100%', '50% 20%', cl='sh'), c='1fr')),
 '09-skam-asgje': ("Kur ajo thotë «S’kam asgjë»:", q(p(S('17-teuta'), '«S’kam asgjë»', '1'), p(S('17-teuta'), '«Bëj si të duash»', '2', '165%', '46% 24%'), p(S('17-teuta'), '«Mirë»', '3', '250%', '44% 28%'), p(K('08-kostandini'), 'VRAPO!', '4', '118%', '50% 25%', cl='sh'))),
 '10-pasagjeret': ("4 llojet e pasagjerëve. Cili je ti?", q(p(S('14-shote'), '«Ngadalë! NGADALËËË!»'), p(S('06-genti'), 'Ndërron këngën çdo 10 sekonda'), p(S('13-qemali'), '«Unë do ta merrja nga rruga tjetër»'), p(S('08-kostandini'), 'S’flet. Vetëm të shikon'))),
 '11-benzina': ("U ndez drita e benzinës:", q(p(S('06-genti'), '«Ka akoma»', 'Dita 1'), p(S('06-genti'), '«E njoh unë makinën time»', 'Dita 2', '165%', '50% 24%'), p(S('06-genti'), '«Mban edhe pak»', 'Dita 3', '250%', '50% 33%'), p(K('08-kostandini'), 'Me kalë', 'Dita 4', '118%', '50% 40%'))),
 '12-parkimi': ("Skënderbeu në Tiranë:", q(p(S('15-skenderbeu'), '«E lehtë»', '25 vjet luftë', pos='50% 50%'), p(S('15-skenderbeu'), '«Jo, faleminderit. Iki me këmbë»', 'Të gjesh parkim', '150%', '50% 47%'), c='1fr')),
 '13-dasma': ("«Jam gati, zemër. Dy minuta!»", q(p(S('13-qemali'), '«Mirë, shpirt»', '19:00'), p(S('13-qemali'), '«Zemër?»', '20:00', '165%', '50% 28%'), p(S('13-qemali'), '«…»', '21:30', '250%', '50% 36%'), p(S('13-qemali'), 'Dasma mbaroi', '23:00', '400%', '50% 37%'))),
 '14-profili': ("Kur e takon për herë të parë:", q(p(S('05-drangue'), 'I gjatë, sportiv, 28 vjeç', 'Fotoja e profilit', pos='50% 52%'), p(S('01-alipasha'), '«Fotoja është pak e vjetër»', 'Në kafe', pos='50% 48%'), c='1fr')),
 '15-gjyshja': ("Shitet makinë. «E ngiste vetëm gjyshja»", q(p(K('13-qemali'), 'Vetëm të dielave. Vetëm deri te furra', 'Shpallja', '100%', '50% 5%'), p(K('09-kulshedra'), 'BRRRUUUM!', 'Gjyshja', '100%', '50% 8%', cl='sh'), c='1fr')),
 '16-policia': ("«Me sa po ecje?»", q(p(S('06-genti'), '«Me 40, shef. Për kokë të nënës»', 'Ti', pos='50% 26%'), GARA, c='1fr')),
 '17-lart': ("«Ngjitemi lart?»", q(p(S('06-genti'), '«Ngjitemi lart?»'), p(S('10-mamica'), '«Ngjitemi…»'), p(C('theth'), 'Theth. Katër orë në këmbë', 'Ku më çoi', pos='50% 50%').replace('class="p" style="', 'class="p" style="grid-column:1/3;'))),
 '18-sa-zgjat': ("«Sa zgjat ti zakonisht?»", q(p(S('10-mamica'), '«Sa zgjat?»'), p(S('06-genti'), '«Tri xhiro»'), p(K('06-genti'), 'E kishte fjalën për garën', pos='50% 14%').replace('class="p" style="', 'class="p" style="grid-column:1/3;'))),
}
with sync_playwright() as w:
    b = w.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    for k, (h, g) in MEME.items():
        f = f'{Q}/x.html'; open(f, 'w').write(f'<meta charset=utf-8><style>{CSS}</style><h1>{h}</h1>{g}<img class="logo" src="file://{R}/promo/calendario/strumenti/logo.png">'); pg.goto('file://' + f); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150); pg.screenshot(path=f'{Q}/{k}.png')
    os.remove(f); b.close()
