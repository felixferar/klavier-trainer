"""v5.87 R1 in der App (Felix 28.11.: gleicher Ton hintereinander = gleicher Finger).
1. neuer Fingersatz: in Fly Me keine Tonwiederholung mit Fingerwechsel
2. gespeicherter Fingersatz (alt, mit Fingerwechsel auf derselben Taste) → nur diese Stellen werden neu gerechnet, alle anderen Finger bleiben
usage: python3 tools/bench/r1apptest.py $PWD/web/index.html"""
import sys, os, json, asyncio
from playwright.async_api import async_playwright
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'echte_songs.json')))
JS = r"""(D)=>{window.toast=()=>{};S.fingers=true;S.fingStyle='einfach';
 const mk=(id,ns)=>({id,type:'midi',title:id,artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h})))),video:{v:2}});
 const it=mk('fly',D.fly_me);LIB=[it];save('kt_lib',LIB);
 const viol=s=>fingR1Viol(s.notes.map(n=>({midi:n.midi,start:n.start,h:n.fingH,f:n.fing}))).size;
 const o={};let s=songForItem(it);fingSong(s);o.neu=viol(s);o.mv=it.fing.mv;
 /* alten Fingersatz vortäuschen: an jeder Tonwiederholung den zweiten Finger ändern */
 const before=s.notes.map(n=>n.fing);let changed=0;const ix=s.notes.map((n,i)=>i).filter(i=>s.notes[i].fingH==='R').sort((a,b)=>s.notes[a].start-s.notes[b].start);
 for(let k=1;k<ix.length;k++){const a=s.notes[ix[k-1]],b=s.notes[ix[k]];if(a.midi===b.midi&&b.start-a.start>0.07&&b.start-a.start<2&&changed<3){b.fing=b.fing===1?2:b.fing-1;changed++}}
 it.fing.d=fingEnc(s);save('kt_lib',LIB);o.tampered=changed;
 const s2=songForItem(it);s2.itemId=it.id;fingSong(s2);o.nachher=viol(s2);o.fest=s2.fingFest;o.r1=s2.fingR1;
 o.gleich=s2.notes.filter((n,i)=>n.fing===before[i]).length;o.n=s2.notes.length;o.ver=$('#verTxt').textContent;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = await br.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + os.path.abspath(sys.argv[1])); await pg.wait_for_timeout(500)
        r = await pg.evaluate(JS, D); await br.close(); return r, errs
r, errs = asyncio.run(main()); print(r)
c = {'Modul ab 0.9.0 in der App': tuple(map(int, r['mv'].split('.'))) >= (0, 9, 0),
     'neu gerechnet: keine Tonwiederholung mit Fingerwechsel': r['neu'] == 0,
     'alter Fingersatz mit Fingerwechsel wird repariert': r['tampered'] > 0 and r['nachher'] == 0 and r['fest'] == 'ergänzt',
     'alle anderen Finger bleiben (höchstens die Wiederholungen ändern sich)': r['gleich'] >= r['n'] - 2 * r['tampered'] - 4,
     'Version ab 5.93': r['ver'][8:12] >= '5.93', 'keine JS-Fehler': not errs}
for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
sys.exit(0 if all(c.values()) else 1)
