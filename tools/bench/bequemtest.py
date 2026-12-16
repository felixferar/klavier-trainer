"""v6.15 (Felix 16.12.: „alle Noten möglichst bequem – wenn es nicht anders geht, auch mal gestreckt“):
F#4 G#4 F#4 D#5 C#5 D#5 F#4 → 1 2 1 5 4 5 1 (Hand bleibt in der Lage) und ein gespeicherter Fingersatz aus Modul 0.11 wird einmal neu gerechnet.
v6.22 (Modul 0.13, Felix 16.12. am Klavier: „lieber mit den inneren Fingern spreizen als den kleinen Finger“, G – E oben – C = 1-3-2 fühlt sich gut an):
dieselbe Stelle jetzt 1 2 1 3 2 3 1 – Daumen bleibt liegen, Mittelfinger spreizt zur Sexte. Bei Felix nachgefragt.
usage: python3 tools/bench/bequemtest.py $PWD/web/index.html"""
import sys, asyncio, json
from playwright.async_api import async_playwright
JS=r"""()=>{window.toast=()=>{};S.fingers=true;const ns=[[66,0,0.4,'R'],[68,0.5,0.4,'R'],[66,1,0.4,'R'],[75,1.5,0.4,'R'],[73,2,0.4,'R'],[75,2.5,0.4,'R'],[66,3,0.4,'R']];
 const it={id:'mv',type:'midi',title:'x',artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};LIB=[it];save('kt_lib',LIB);
 const sg=parseMidi?null:null;openMem(it);const s=MEM.song;fingSong(s,true);const f0=s.notes.map(n=>n.fing).join('');
 /* alten Satz vortäuschen: Modul 0.11, absichtlich andere Finger */
 s.notes.forEach(n=>n.fing=2);it.fing={mv:'0.11.0',st:'einfach',key:fingKey(s),d:fingEnc(s)};save('kt_lib',LIB);s._fingKey=null;fingSong(s);const f1=s.notes.map(n=>n.fing).join('');
 const mv1=it.fing.mv;s._fingKey=null;fingSong(s);return {f0,f1,mv1,fest:s.fingFest}}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=await br.new_page()
        await pg.goto('file://'+sys.argv[1]);await pg.wait_for_timeout(2000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));r=await pg.evaluate(JS);await br.close()
    print(json.dumps(r))
    c={'innen gespreizt: 1 2 1 3 2 3 1':r['f0']=='1213231','alter Satz (0.11) neu gerechnet':r['f1']=='1213231' and r['mv1']=='0.13.0','neuer Satz wird gelesen':r['fest']=='gelesen','keine JS-Fehler':not errs}
    for k,v in c.items():print(('OK   ' if v else 'FEHL ')+k)
    sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
