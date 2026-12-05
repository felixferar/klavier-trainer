"""v5.99: Liegt beim Fund das YouTube-Feld „Weitere Videos“ über einem Teil der schwarzen Tasten, liest die App in einer freien Zeile darüber (v5.66/v5.95).
Bisher war das die MITTE der freien Zeilen – bei „Test Piece“ (0iqbVD-VW4c, The Flaming Piano) nur 2,4 % der Bildhöhe unter der Oberkante der Tasten. Dort leuchten die
Flammen der Nachbartasten hinein: 727 statt 62 Aufleuchten schwarzer Tasten, 416 statt 24 Fehler (Emulator-Lauf 05.12. 20:47, v5.98).
Jetzt: die unterste freie Zeile, die alle schwarzen Tasten sieht (direkt über dem Feld).
fixtures/kb_flammen_feld.jpg = Fundbild dieses Laufs (nur der Tastaturbereich, der Rest geschwärzt).
usage: python3 tools/bench/kbflammentest.py $PWD/web/index.html"""
import sys, os, base64, asyncio
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); app = 'file://' + os.path.abspath(sys.argv[1])
src = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(HERE, 'fixtures/kb_flammen_feld.jpg'), 'rb').read()).decode()
JS = """async (s)=>{const i=await new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=s});const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);
 const img=x.getImageData(0,0,i.width,i.height),f=(low,cons)=>{window.KB_CONS_LOW=low;window.KB_CONSENSUS=cons;const t=tryKeyboard(img);return t&&{yA:t.rows.yA,yT:t.rows.yT,yC:t.rows.yC,lo:t.det.lo,hi:t.det.hi,nb:t.det.nb,res:t.det.res,uni:rowUni(img,t.rows.yA),pick:!!pickKb([t])}};
 const r={ohne:f(true,false),alt:f(false,true),neu:f(true,true)};window.KB_CONS_LOW=undefined;window.KB_CONSENSUS=undefined;return r}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(app); await pg.wait_for_timeout(300); r = await pg.evaluate(JS, src); await br.close()
    n = r['neu'] or {}; a = r['alt'] or {}; o = r['ohne'] or {}
    c = {'Gegenprobe: ohne die Regel „Zeilen darüber“ fehlen schwarze Tasten unter dem Feld (< 30 von 36)': o.get('nb', 99) < 30,
         'Gegenprobe: die alte Wahl (Mitte) liegt dicht unter der Tastenkante (< 3 % der Bildhöhe)': 0 < a.get('yA', 9) - a.get('yT', 0) < 0.03,
         'Tastatur wird gefunden, alle 36 schwarzen Tasten': bool(n.get('pick')) and n.get('nb') == 36,
         'volle Tastatur A0–C8 (lo 33, hi 120)': (n.get('lo'), n.get('hi')) == (33, 120),
         'Lesezeile liegt ≥ 4,5 % der Bildhöhe unter der Tastenkante': n.get('yA', 0) - n.get('yT', 9) >= 0.045,
         'Lesezeile liegt über der ursprünglich gewählten (unter dem Feld)': n.get('yA', 9) < o.get('yA', 0) - 0.005,
         'Lesezeile ist frei (weiße Tasten gleichmäßig hell, ≥ 0,8)': n.get('uni', 0) >= 0.8,
         'Balkenzeile liegt über der Tastatur': n.get('yC', 9) < n.get('yT', 0),
         'keine JS-Fehler': not errs}
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print(r); sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
