"""v5.88: Töne verschiedener Hände im selben Griff sind kein strenger Akkord.
Felix 04.12.: „Akkorde werden fälschlicherweise angenommen, sobald 2 Töne gleichzeitig sind, obwohl Akkorde eigentlich nur Töne mit derselben Hand wären –
a mit links und b mit rechts wird als Akkord gewertet, wodurch Fehler entstehen.“  Für Elise: alle Griffe mit 2 Tönen sind links + rechts.
 1. links, 0,25 s später rechts → zählt (vorher: 0,12 s Grenze, Griff nicht geschafft)
 2. links, 0,6 s später rechts → nicht geschafft, Hinweis „Beide Hände zusammen“, kein Fehler; danach beide zusammen → weiter
 3. rechts zuerst, dann links nach 0,3 s → zählt (Reihenfolge egal)
 4. Zeile sauber zu Ende → geschafft, zs = 1 (nur Fall 2)
 5. Markierung: Griffe mit mehreren Tönen sind unten mit einer weißen Linie verbunden (Bild tools/bench/out/akkordhaende.png)
usage: python3 tools/bench/akkordhaendetest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
SONGS = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
JS = r"""(S)=>{const msgs=[];window.toast=(t)=>msgs.push(t);window.AW_NOLOOP=true;window.playTone=()=>{};window.playClick=()=>{};const o={};
 const ns=S.fuer_elise,it={id:'fe',type:'midi',title:'Für Elise',artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};LIB=[it];save('kt_lib',LIB);MEMS={};save('kt_v8log',[]);
 openMem(it);const gs=MEM.gs;
 const tick=sec=>{const r0=MEM.run;for(let t=0;t<sec;t+=0.02){if(MEM.run!==r0)break;zlTick(r0,0.02)}};
 const two=G=>{const c={L:[],R:[]};for(const m of G.mids)c[G.hands.get(m)].push(m);return c.L.length===1&&c.R.length===1?c:null};
 let k=-1,j=-1;for(let q=0;q<MEM.C.length&&k<0;q++){const r=zlStart({k:q,stage:2});for(let i=r.a+1;i<=r.b;i++)if(two(gs[i])){k=q;j=i;break}memStop()}
 o.found={k,j};if(k<0)return o;const H=two(gs[j]);
 const upTo=r=>{for(let i=r.a;i<j;i++){for(const m of gs[i].mids)memPress(m,'kb');tick(0.3)}};
 let r=zlStart({k,stage:2});upTo(r);o.at=r.pos===j;
 memPress(H.L[0],'kb');tick(0.25);memPress(H.R[0],'kb');o.c1={pos:r.pos===j+1,apart:r.apart||0,wrong:r.wrong};
 memStop();msgs.length=0;r=zlStart({k,stage:2});upTo(r);
 memPress(H.L[0],'kb');tick(0.6);memPress(H.R[0],'kb');o.c2={pos:r.pos===j,apart:r.apart||0,wrong:r.wrong,msg:msgs.some(t=>t.includes('Beide Hände'))};
 memPress(H.L[0],'kb');memPress(H.R[0],'kb');o.c2b=r.pos===j+1;
 for(let i=j+1;i<=r.b;i++){for(const m of gs[i].mids)memPress(m,'kb');tick(0.3)}
 o.fin={done:!!r.res,ok:r.res&&r.res.ok,wrong:r.wrong};tick(4);memStop();
 r=zlStart({k,stage:2});upTo(r);memPress(H.R[0],'kb');tick(0.3);memPress(H.L[0],'kb');o.c3={pos:r.pos===j+1,apart:r.apart||0};memStop();
 const lg=(load('kt_v8log')||[]).filter(e=>e.zl&&e.ok!=null&&!e.abort);o.zs=lg.map(e=>e.zs||0);
 /* für das Bild: Zeile starten, bis kurz vor den Griff spielen und stehen lassen */
 S.fingers=true;r=zlStart({k,stage:2});for(let i=r.a;i<j-1;i++){for(const m of gs[i].mids)memPress(m,'kb');tick(0.3)}tick(0.5);
 o.ver=$('#verTxt').textContent;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 800, 'height': 360}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(2500); await pg.evaluate("localStorage.clear()")
        try: r = await pg.evaluate(JS, SONGS)
        except Exception as e: r = {'crash': str(e)[:300]}
        os.makedirs(os.path.join(os.path.dirname(__file__), 'out'), exist_ok=True)
        await pg.wait_for_timeout(600)
        try: await pg.screenshot(path=os.path.join(os.path.dirname(__file__), 'out', 'akkordhaende.png'))
        except Exception: pass
        await br.close()
    print(json.dumps(r, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    c = {'Zeile mit Griff links + rechts gefunden': t(lambda: r['found']['j'] >= 0 and r['at']),
         'links, 0,25 s später rechts → zählt, kein Fehler, kein „nicht gleichzeitig“': t(lambda: r['c1']['pos'] and r['c1']['apart'] == 0 and r['c1']['wrong'] == 0),
         'links, 0,6 s später rechts → wartet, Hinweis „Beide Hände zusammen“, kein Fehler': t(lambda: r['c2']['pos'] and r['c2']['apart'] == 1 and r['c2']['wrong'] == 0 and r['c2']['msg']),
         'danach beide zusammen → weiter': t(lambda: r['c2b']),
         'Zeile sauber zu Ende → geschafft': t(lambda: r['fin']['done'] and r['fin']['ok'] and r['fin']['wrong'] == 0),
         'rechts zuerst, links 0,3 s später → zählt': t(lambda: r['c3']['pos'] and r['c3']['apart'] == 0),
         'Protokoll zs = 1 (nur der 0,6-s-Fall)': t(lambda: r['zs'] and r['zs'][0] == 1),
         'Version 5.99': t(lambda: r['ver'].startswith('Version 5.99')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
