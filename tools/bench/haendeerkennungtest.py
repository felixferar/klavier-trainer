"""v5.83: Eine Hand oder zwei Hände? (Felix 28.11.: „Die App kann nicht unterscheiden zwischen Songs, die mit 2 Händen und die mit einer Hand gespielt werden.
Dementsprechend muss dann auch die Bezifferung mit den Fingern neu gemacht werden.“)
Vorher: einfarbiges Video → alle Töne rechts, aber der Fingersatz teilte jeden Song mit > 14 Halbtönen Umfang auf zwei Hände auf (auch eine Melodie für eine Hand).
Prüft an echten Songs aus dem Prüfstand:
 1. Melodie (nur rechte Hand eines echten Songs, einfarbig) mit großem Umfang → eine Hand, Fingersatz nur rechts (keine „L“-Zahlen)
 2. beide Hände einfarbig → zwei Hände, die App verteilt selbst (Farben + Fingersatz dieselbe Zuordnung)
 3. zwei Farben → zwei Hände wie gefärbt
 4. von Hand umstellen (Song bearbeiten → Hände) → Lernmodus und Fingersatz folgen sofort
 5. gespeicherter Fingersatz mit der alten falschen Zwei-Hand-Teilung → wird einmal ganz neu gerechnet
 6. alle 7 echten Songs ohne Farbe: alle zwei Hände; jede rechte Hand allein: eine Hand
usage: python3 tools/bench/haendeerkennungtest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
D = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'echte_songs.json')))
JS = r"""(D)=>{window.toast=()=>{};window.AW_NOLOOP=true;window.playTone=()=>{};const o={};S.fingers=true;
 const mk=(id,ns,extra)=>Object.assign({id,type:'midi',title:id,artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h})))),video:{v:2}},extra||{});
 const melR=D.fly_me.filter(x=>x[3]==='R').map(([m,s,d])=>[m-5,s,d,'R']); /* 5 Halbtöne tiefer: die Melodie geht unter C4 (früher dort geteilt) */
 const lo=Math.min(...melR.map(x=>x[0])),hi=Math.max(...melR.map(x=>x[0]));o.melSpan=hi-lo;o.melLo=lo;
 const both1=D.fly_me.map(([m,s,d])=>[m,s,d,'R']);
 const A=mk('mel',melR,{oneColor:true}),B=mk('beide1',both1,{oneColor:true}),C=mk('farbe',D.fly_me);LIB=[A,B,C];save('kt_lib',LIB);MEMS={};
 const info=it=>{const s=songForItem(it);fingSong(s);return {mode:s.handMode,why:s.handWhy,L:s.notes.filter(n=>n.hand==='L').length,R:s.notes.filter(n=>n.hand==='R').length,
   fL:s.notes.filter(n=>n.fingH==='L').length,mism:s.notes.filter(n=>n.fing&&n.fingH!==n.hand).length,fz:s.notes.filter(n=>!n.fing).length}};
 o.A=info(A);o.B=info(B);o.C=info(C);
 /* farbe: Zuordnung genau wie gefärbt */
 {const s=songForItem(C),src=D.fly_me.slice().sort((a,b)=>a[1]-b[1]||a[0]-b[0]);o.Cexact=s.notes.every((n,i)=>n.hand===src[i][3])}
 /* 4. von Hand umstellen im Song-Menü, während der Lernmodus offen ist */
 openMem(A);o.memL0=MEM.notes.filter(n=>n.hand==='L').length;openSongMenu(A);o.menu=$('#smHandsTxt').textContent;o.menuOn=[...$$('#smHands button')].filter(b=>b.classList.contains('on')).map(b=>b.dataset.h);closeSheets();memStop();
 /* beide Hände einfarbig: erkannt zwei Hände → von Hand „Eine Hand“ → zurück auf Automatisch */
 openMem(B);o.memBL0=MEM.notes.filter(n=>n.hand==='L').length;openSongMenu(B);
 [...$$('#smHands button')].find(b=>b.dataset.h==='1').click();o.after1={hands:LIB.find(x=>x.id==='beide1').hands,memL:MEM.notes.filter(n=>n.hand==='L').length,fL:MEM.notes.filter(n=>n.fingH==='L').length,txt:$('#smHandsTxt').textContent};
 [...$$('#smHands button')].find(b=>b.dataset.h==='auto').click();o.afterAuto={hands:LIB.find(x=>x.id==='beide1').hands||'auto',memL:MEM.notes.filter(n=>n.hand==='L').length,fL:MEM.notes.filter(n=>n.fingH==='L').length};
 closeSheets();memStop();
 /* 5. alter gespeicherter Fingersatz (v5.82: Melodie auf zwei Hände geteilt) */
 {const s=songForItem(A);const h=s.notes.map(n=>n.midi<64?'L':'R'); /* so sah eine falsche Teilung aus: tiefe Melodietöne links */s.notes.forEach((n,i)=>{n.fing=1+(i%5);n.fingH=h[i];n.fingCue='';n.fingMark=''});
  const x=LIB.find(q=>q.id==='mel');x.fing={mv:'alt',st:'einfach',key:12345,d:fingEnc(s)};save('kt_lib',LIB);o.oldL=h.filter(q=>q==='L').length;
  const s2=songForItem(x);fingSong(s2);o.re={fest:s2.fingFest,neu:!!s2.fingHandNew,fL:s2.notes.filter(n=>n.fingH==='L').length};
  const s3=songForItem(LIB.find(q=>q.id==='mel'));fingSong(s3);o.re2=s3.fingFest}
 /* 6. alle echten Songs */
 o.all={};for(const k in D){const all=D[k].map(([m,s,d])=>({midi:m,start:s,dur:d})),r=D[k].filter(x=>x[3]==='R').map(([m,s,d])=>({midi:m,start:s,dur:d}));o.all[k]=[handOneTest(all).one,handOneTest(r).one]}
 o.ver=$('#verTxt').textContent;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 800, 'height': 600}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(2000); await pg.evaluate("localStorage.clear()")
        try: r = await pg.evaluate(JS, D)
        except Exception as e: r = {'crash': str(e)[:300]}
        await br.close()
    print(json.dumps(r, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    c = {'Melodie hat großen Umfang (> 14 Halbtöne) und geht unter C4 – früher geteilt': t(lambda: r['melSpan'] > 14 and r['melLo'] < 60),
         'einfarbige Melodie → eine Hand, alles rechts': t(lambda: r['A']['mode'] == '1' and r['A']['L'] == 0),
         'einfarbige Melodie → Fingersatz nur rechte Hand, jede Note hat eine Zahl': t(lambda: r['A']['fL'] == 0 and r['A']['mism'] == 0 and r['A']['fz'] == 0),
         'beide Hände einfarbig → zwei Hände, Farben und Fingersatz gleich verteilt': t(lambda: r['B']['mode'] == '2' and r['B']['why'] == 'passt nicht in eine Hand' and r['B']['L'] > 10 and r['B']['R'] > 10 and r['B']['mism'] == 0),
         'zwei Farben → zwei Hände genau wie gefärbt': t(lambda: r['C']['mode'] == '2' and r['C']['why'] == 'Farben im Video' and r['Cexact'] and r['C']['mism'] == 0),
         'Song bearbeiten zeigt „Erkannt: Eine Hand (rechts)“, Automatisch ist an': t(lambda: 'Eine Hand (rechts)' in r['menu'] and r['menuOn'] == ['auto'] and r['memL0'] == 0),
         '„Eine Hand“ von Hand → Lernmodus und Fingersatz sofort nur rechts': t(lambda: r['memBL0'] > 0 and r['after1']['hands'] == '1' and r['after1']['memL'] == 0 and r['after1']['fL'] == 0 and 'Automatisch wäre: Zwei Hände – passt nicht in eine Hand' in r['after1']['txt']),
         'zurück auf Automatisch → wieder zwei Hände': t(lambda: r['afterAuto']['hands'] == 'auto' and r['afterAuto']['memL'] == r['memBL0'] and r['afterAuto']['fL'] > 0),
         'alter Fingersatz mit falscher Zwei-Hand-Teilung → ganz neu gerechnet (keine L-Zahlen mehr)': t(lambda: r['oldL'] > 0 and r['re']['neu'] and r['re']['fest'] == 'neu' and r['re']['fL'] == 0),
         'danach wieder fest gespeichert (gelesen statt gerechnet)': t(lambda: r['re2'] == 'gelesen'),
         'alle 7 echten Songs: beide Hände zusammen → zwei Hände': t(lambda: all(not v[0] for v in r['all'].values())),
         'echte Songs: rechte Hand allein → eine Hand (außer Stücken, deren rechte Hand selbst springt)': t(lambda: sum(1 for v in r['all'].values() if v[1]) >= 5),
         'Version 6.01': t(lambda: r['ver'].startswith('Version 6.01')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
