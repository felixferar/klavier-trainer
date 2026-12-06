"""v6.02 (ersetzt die Regel aus v5.99): Liegt beim Fund das YouTube-Feld „Weitere Videos“ über einem Teil der schwarzen Tasten, bestimmen die freien Zeilen darüber,
WO die Tasten liegen (v5.66/v5.95). GELESEN wird aber in der Mitte der schwarzen Tasten – 40 % des Wegs von der Tastenkante zur Zeile der weißen Tasten –, auch wenn
dort beim Fund noch das Feld liegt (es verschwindet nach wenigen Sekunden).
Bisher wurde in der Mitte der FREIEN Zeilen gelesen. Am Handy ist das Feld groß: frei bleibt nur der oberste Rand der schwarzen Tasten (2,4 % unter der Kante).
- Can't Wait am Handy (06.12., v6.00, halbes Tempo): 165 Fehler, davon 120 verschmolzene Töne (alte Aufnahme mit der Zeile in der Mitte: 55).
- Test Piece am Emulator (05.12., v5.98): 416 statt 24 Fehler (Flammen-Schein am oberen Rand).
fixtures/kb_handy_feld.jpg, kb_flammen_feld.jpg = Fundbilder dieser Läufe (nur der Tastaturbereich, der Rest geschwärzt).
usage: python3 tools/bench/kbflammentest.py $PWD/web/index.html"""
import sys, os, base64, asyncio
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); app = 'file://' + os.path.abspath(sys.argv[1])
FIX = [('Handy, Can\'t Wait', 'kb_handy_feld.jpg'), ('Emulator, Test Piece', 'kb_flammen_feld.jpg')]
JS = """async (s)=>{const i=await new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=s});const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);
 const img=x.getImageData(0,0,i.width,i.height),f=(read,cons)=>{window.KB_CONS_READ=read;window.KB_CONSENSUS=cons;const t=tryKeyboard(img);return t&&{yA:t.rows.yA,yT:t.rows.yT,yB:t.rows.yB,yC:t.rows.yC,lo:t.det.lo,hi:t.det.hi,nb:t.det.nb,res:t.det.res,pick:!!pickKb([t])}};
 const r={ohne:f(true,false),alt:f(false,true),neu:f(true,true)};window.KB_CONS_READ=undefined;window.KB_CONSENSUS=undefined;return r}"""
async def main():
    ok = []
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(app); await pg.wait_for_timeout(300)
        for name, fn in FIX:
            src = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(HERE, 'fixtures', fn), 'rb').read()).decode()
            r = await pg.evaluate(JS, src); n = r['neu'] or {}; a = r['alt'] or {}; o = r['ohne'] or {}
            frac = (n.get('yA', 0) - n.get('yT', 9)) / max(1e-9, n.get('yB', 0) - n.get('yT', 9))
            c = {'Gegenprobe: ohne die Zeilen darüber fehlen schwarze Tasten unter dem Feld (< 30 von 36)': o.get('nb', 99) < 30,
                 'Gegenprobe: die alte Lesezeile (Mitte der freien Zeilen) liegt dicht unter der Tastenkante (< 3 % der Bildhöhe)': 0 < a.get('yA', 9) - a.get('yT', 0) < 0.03,
                 'Tastatur gefunden: volle Tastatur A0–C8 (lo 33, hi 120), alle 36 schwarzen Tasten': bool(n.get('pick')) and (n.get('lo'), n.get('hi'), n.get('nb')) == (33, 120, 36),
                 'Lesezeile liegt ≥ 6 % der Bildhöhe unter der Tastenkante': n.get('yA', 0) - n.get('yT', 9) >= 0.06,
                 'Lesezeile liegt in der Mitte der schwarzen Tasten (35–45 % des Wegs zur Zeile der weißen Tasten)': 0.35 <= frac <= 0.45,
                 'Balkenzeile liegt über der Tastatur': n.get('yC', 9) < n.get('yT', 0)}
            for k, v in c.items(): ok.append(v); print(('OK   ' if v else 'FEHL ') + name + ': ' + k)
            print('    ', {k: {x: (round(y, 4) if isinstance(y, float) else y) for x, y in v.items()} if v else v for k, v in r.items()})
        await br.close()
    v = not errs; ok.append(v); print(('OK   ' if v else 'FEHL ') + 'keine JS-Fehler', errs or '')
    sys.exit(0 if all(ok) else 1)
asyncio.run(main())
