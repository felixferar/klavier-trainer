"""v5.94 Sinn-Regeln im Fingersatz (Modul 0.10, Felix 05.12.: „dass der Fingersatz immer richtig ist und keine Fehler mehr kommen“).
1. Modul 0.10 eingebettet, Fingering.checkRules vorhanden
2. neu gerechnet: Fly Me und Für Elise ohne Regel-Verstoß (checkRules leer, beide Hände)
3. gespeicherter Fingersatz mit Unsinn-Stellen (Kreuzen ohne Daumen, Taste wechselt in ruhiger Lage den Finger) → beim Öffnen werden nur
   diese Stellen (±1 s) neu gerechnet, danach 0 Verstöße; Töne weit weg von den Stellen behalten ihre Finger
usage: python3 tools/bench/regelapptest.py $PWD/web/index.html"""
import sys, os, json, asyncio
from playwright.async_api import async_playwright
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'echte_songs.json')))
JS = r"""(D)=>{window.toast=()=>{};S.fingers=true;S.fingStyle='einfach';
 const mk=(id,ns)=>({id,type:'midi',title:id,artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h})))),video:{v:2}});
 const viol=s=>fingRuleViol(s.notes.map(n=>({midi:n.midi,start:n.start,dur:n.dur,h:n.fingH,f:n.fing}))).size;
 const o={mv:Fingering.VERSION,api:typeof Fingering.checkRules==='function'};
 const fly=mk('fly',D.fly_me),el=mk('el',D.fuer_elise);LIB=[fly,el];save('kt_lib',LIB);
 let s=songForItem(fly);fingSong(s);o.fly=viol(s);const s1=songForItem(el);fingSong(s1);o.elise=viol(s1);
 /* alten, unsinnigen Fingersatz vortäuschen: rechts an 3 Stellen (weit auseinander) den Finger eines Tons ändern, sodass er nicht mehr passt */
 const before=s.notes.map(n=>n.fing),ix=s.notes.map((n,i)=>i).filter(i=>s.notes[i].fingH==='R').sort((a,b)=>s.notes[a].start-s.notes[b].start);
 const hit=[];for(const k of [Math.floor(ix.length*0.2),Math.floor(ix.length*0.5),Math.floor(ix.length*0.8)]){const n=s.notes[ix[k]];n.fing=n.fing>=4?1:5;hit.push(n.start)}
 o.vorher=viol(s);fly.fing.d=fingEnc(s);save('kt_lib',LIB);
 const s2=songForItem(fly);s2.itemId=fly.id;fingSong(s2);o.nachher=viol(s2);o.fest=s2.fingFest;
 const far=s2.notes.map((n,i)=>i).filter(i=>hit.every(t=>Math.abs(s2.notes[i].start-t)>2.5));
 o.weit=far.length;o.weitGleich=far.filter(i=>s2.notes[i].fing===before[i]).length;o.ver=$('#verTxt').textContent;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = await br.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + os.path.abspath(sys.argv[1])); await pg.wait_for_timeout(500)
        r = await pg.evaluate(JS, D); await br.close(); return r, errs
r, errs = asyncio.run(main()); print(r, errs[:2])
c = {'Modul 0.10 mit checkRules': r['mv'].startswith('0.10') and r['api'],
     'Fly Me neu: 0 Regel-Verstöße': r['fly'] == 0, 'Für Elise neu: 0 Regel-Verstöße': r['elise'] == 0,
     'alter Fingersatz mit Unsinn wird erkannt': r['vorher'] > 0,
     'beim Öffnen repariert (0 Verstöße, ergänzt)': r['nachher'] == 0 and r['fest'] == 'ergänzt',
     'Töne weit weg behalten ihre Finger': r['weit'] > 20 and r['weitGleich'] >= r['weit'] - 2,
     'Version 5.94': r['ver'].startswith('Version 5.94'), 'keine JS-Fehler': not errs}
for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
sys.exit(0 if all(c.values()) else 1)
