"""v6.04: Schneller Lauf ist kein Akkord. Felix 05.12. (Rush E am Handy): „komische Fehler mit den Akkorden … man weiß gar nicht, was man spielen muss“.
Ursache: memGroups fasste Töne bis 0,09 s Abstand zu einem Griff zusammen – der Bass-Lauf E2–F#2–G#2 (je 0,07 s, nacheinander) wurde zu den „Akkorden“ E2+F#2 und G#2+A1+A2.
Neu: Ein Ton derselben Hand gehört nur zum Griff, wenn er mit dessen Tönen mindestens zur Hälfte gleichzeitig klingt. Echte Akkorde (gleicher Start, leicht versetzt) bleiben.
 1. Rush E (Handy-Umwandlung 05.12.): E2, F#2, G#2 je eigener Griff, A1+A2 zusammen
 2. echter Akkord mit 0,03 s Versatz bleibt ein Griff; zwei Hände 0,05 s versetzt bleiben ein Griff
 3. Lernstand: alter Stand (alte Griffzahl) wird über die Zeit übernommen – Zeilen-Stufen bleiben, kein Neustart
usage: python3 tools/bench/laeufetest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
NS = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'rush_e_handy.json')))
JS = r"""(ns)=>{window.toast=()=>{};window.AW_NOLOOP=true;window.playTone=()=>{};window.playClick=()=>{};const o={};
 const mk=a=>a.map(([m,s,d,h])=>({midi:m,start:s,dur:d,hand:h}));
 const gs=memGroups(mk(ns)),near=t=>gs.filter(g=>g.start>t-0.02&&g.start<t+0.25).slice(0,5).map(g=>[...g.mids].sort((a,b)=>a-b).join('+'));
 o.run=near(14.88);
 o.chord=memGroups(mk([[60,1,0.5,'R'],[64,1.03,0.47,'R'],[67,1.02,0.5,'R']])).length;
 o.hands=memGroups(mk([[48,1,0.3,'L'],[72,1.05,0.1,'R']])).length;
 const it={id:'re',type:'midi',title:'Rush E',artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};LIB=[it];save('kt_lib',LIB);MEMS={};
 openMem(it);const N=MEM.gs.length,og=memGroups(MEM.notes,true);o.N=N;o.oldN=og.length;
 /* alten Stand anlegen: Schnitte nach alter Zählung, Zeile 1 sitzt (4), Zeile 2 bei Stufe 2 */
 const z0=zlState();const tc=z0.cuts.map(c=>MEM.gs[c].start),oc=tc.map(t=>og.findIndex(g=>g.start>=t-0.001));
 const st=z0.cuts.map((c,i)=>i===0?4:i===1?2:0);MEM.rec[zlKey()]=Object.assign({},z0,{n:og.length,cuts:oc,st:st.slice()});
 const z=zlState();o.mig={n:z.n===N,cuts:JSON.stringify(z.cuts)===JSON.stringify(z0.cuts),st:z.st.slice(0,3).join('')};
 o.ver=$('#verTxt').textContent;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 753, 'height': 360}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(2500); await pg.evaluate("localStorage.clear()")
        try: r = await pg.evaluate(JS, NS)
        except Exception as e: r = {'crash': str(e)[:300]}
        await br.close()
    print(json.dumps(r, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    c = {'Rush E: E2, F#2, G#2 einzeln, dann A1+A2': t(lambda: r['run'] == ['40', '42', '44', '33+45']),
         'echter Akkord (0,03 s versetzt) bleibt ein Griff': t(lambda: r['chord'] == 1),
         'zwei Hände 0,05 s versetzt bleiben ein Griff': t(lambda: r['hands'] == 1),
         'neue Zählung hat mehr Griffe als die alte': t(lambda: r['N'] > r['oldN']),
         'alter Lernstand übernommen (Schnitte über die Zeit, Stufen 4-2-0 bleiben)': t(lambda: r['mig']['n'] and r['mig']['cuts'] and r['mig']['st'] == '420'),
         'Version 6.08': t(lambda: r['ver'].startswith('Version 6.08')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
