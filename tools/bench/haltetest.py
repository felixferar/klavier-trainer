"""v5.83: Haltedauer im Auswendig-Modus (Felix 28.11.: „Wenn die App auf einen wartet … es wird nur erkannt, okay, du hast die richtige Note gespielt,
aber nicht, wie lange man sie drücken muss. Das sollte strenger gemacht werden.“)
Jeder Ton ab 0,3 s muss gehalten werden, bis sein Balken an der Tastenkante vorbei ist (Spielraum 25 %, mind. 0,15 s). Nur am Klavier (Loslassen kommt an).
 1. Griffe üben: zu früh losgelassen → 1 Fehler, das Lied geht zu diesem Griff zurück
 2. danach lange genug gehalten → kein neuer Fehler, es geht weiter
 3. kurze Töne (< 0,3 s) dürfen sofort losgelassen werden
 4. ein Bass, der unter den nächsten Griff hinein klingt, muss weiter gehalten werden
 5. Mikrofon/Bildschirm (kein Loslassen) → keine Prüfung
 6. im Takt: zu früh losgelassen → 1 Fehler, aber kein Zurückspringen
 7. letzter Griff: der Durchgang endet erst, wenn sein Ton lange genug gehalten ist; Ergebnis nennt „zu kurz gehalten“
usage: python3 tools/bench/haltetest.py $PWD/web/index.html"""
import sys, asyncio, json
from playwright.async_api import async_playwright
JS = r"""()=>{window.toast=()=>{};window.AW_NOLOOP=true;window.playTone=()=>{};window.fxKnock=()=>{};const o={};S.fingers=false;
 const ns=[];let t=1;for(let r=0;r<14;r++){const m=[60,62,64,65,67][r%5],d=r%4===1?0.2:0.9;ns.push({m,start:t,dur:d,hand:'R'});if(r===4)ns.push({m:48,start:t,dur:2.4,hand:'L'});t+=1}
 ns.push({m:72,start:t,dur:2.0,hand:'R'});
 const it={id:'halt',type:'midi',title:'Halten',artist:'x',data:b64FromBuf(writeMidi(ns)),video:{v:2}};LIB=[it];save('kt_lib',LIB);MEMS={};
 openMem(it);const gs=MEM.gs,z=zlState();z.st=z.st.map(()=>1);memSaveAll();
 const tick=(r,sec)=>{for(let x=0;x<sec;x+=0.02){if(MEM.run!==r||r.done)break;zlTick(r,0.02)}},
   down=m=>{KB.held.add(m);memPress(m,'kb')},up=m=>{KB.held.delete(m);KB.rel.set(m,performance.now());memRelease(m)},
   until=(r,T)=>{let n=0;while(r.vt<T&&n++<3000&&!r.done)zlTick(r,0.02)};
 let r=zlStart({k:0,stage:2});if(r.demo)zlDemoEnd(r);o.gr=r.gr;o.a=r.a;o.b=r.b;o.n=gs.length;
 const mOf=j=>[...gs[j].mids][0];
 /* 1. Griff a (0,9 s) gedrückt und sofort losgelassen */
 const j0=r.a;down(mOf(j0));o.p1=r.pos;up(mOf(j0));o.s1={short:r.short,wrong:r.wrong,pos:r.pos,vt:+(r.vt-gs[j0].start).toFixed(3)};
 /* 2. noch einmal, jetzt gehalten, bis der Balken vorbei ist */
 down(mOf(j0));until(r,gs[j0].start+0.9);up(mOf(j0));o.s2={short:r.short,wrong:r.wrong,pos:r.pos};
 /* weiter bis zum kurzen Ton (r%4==3 → Griff j0+3) – jeder lange Ton ordentlich gehalten */
 const play=(j)=>{until(r,gs[j].start);for(const m of gs[j].mids)down(m)};
 const rel=(j)=>{const e=Math.max(...MEM.notes.filter(n=>Math.abs(n.start-gs[j].start)<0.05).map(n=>n.start+n.dur));until(r,e);for(const m of gs[j].mids)up(m)};
 /* 3. kurzer Ton sofort losgelassen */
 play(j0+1);for(const m of gs[j0+1].mids)up(m);o.s3={short:r.short,wrong:r.wrong,pos:r.pos,j:j0+1,dur:MEM.notes.find(n=>Math.abs(n.start-gs[j0+1].start)<0.05).dur};
 for(const j of [j0+2,j0+3]){play(j);rel(j)}
 /* 4. Bass + Melodie (Griff j0+4), Melodie gehalten, nächster Griff gespielt, Bass zu früh losgelassen */
 const jb=j0+4;play(jb);o.bassIn=gs[jb].mids.has(48);const mel=[...gs[jb].mids].find(m=>m!==48);until(r,gs[jb].start+0.9);up(mel);play(jb+1);up(48);
 o.s4={short:r.short,wrong:r.wrong,pos:r.pos,jb,wset:r.wset.has(jb)};memStop();KB.held.clear();
 /* 5. ohne Klavier (Mikrofon): nichts wird geprüft */
 r=zlStart({k:0,stage:2});if(r.demo)zlDemoEnd(r);memPress(mOf(r.a),'mic');memRelease(mOf(r.a));o.s5={short:r.short,wrong:r.wrong,pos:r.pos,a:r.a};memStop();
 /* 6. im Takt (Griffe geübt) */
 z.gq=z.gq||[];z.gq[0]=1;memSaveAll();r=zlStart({k:0,stage:2});if(r.demo)zlDemoEnd(r);o.s6gr=r.gr;down(mOf(r.a));up(mOf(r.a));o.s6={short:r.short,wrong:r.wrong,pos:r.pos,a:r.a};memStop();KB.held.clear();
 /* 7. letzter Griff: Song am Stück ab der vorletzten Zeile reicht nicht – eigene Mini-Prüfung über zlAdv am letzten Griff */
 r=zlStart({k:0,stage:2});if(r.demo)zlDemoEnd(r);const L=r.b;
 for(let j=r.a;j<L;j++){until(r,gs[j].start);for(const m of gs[j].mids)memPress(m,'mic')}
 until(r,gs[L].start);const mL=mOf(L),dL=MEM.notes.find(n=>Math.abs(n.start-gs[L].start)<0.05&&n.midi===mL).dur;down(mL);o.s7={dur:dL,doneAtPress:r.done,endWait:!!r.endWait};
 tick(r,0.3);o.s7.doneEarly=r.done;up(mL);o.s7.short=r.short;o.s7.done=r.done;o.s7.msg=r.res&&r.res.msg;memStop();
 /* 7b. letzter Griff ordentlich gehalten → endet von selbst */
 r=zlStart({k:0,stage:2});if(r.demo)zlDemoEnd(r);for(let j=r.a;j<r.b;j++){until(r,gs[j].start);for(const m of gs[j].mids)memPress(m,'mic')}until(r,gs[r.b].start);down(mOf(r.b));
 tick(r,dL+0.5);o.s7b={done:r.done,short:r.short};up(mOf(r.b));memStop();
 o.log=(load('kt_v8log')||[]).filter(e=>e.zl&&e.short).length;
 o.ver=$('#verTxt').textContent;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 800, 'height': 360}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(2000); await pg.evaluate("localStorage.clear()")
        try: r = await pg.evaluate(JS)
        except Exception as e: r = {'crash': str(e)[:300]}
        await br.close()
    print(json.dumps(r, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    c = {'Griffe üben läuft': t(lambda: r['gr'] == 1),
         '1. zu früh losgelassen → 1 Fehler, zurück zu diesem Griff': t(lambda: r['p1'] == r['a'] + 1 and r['s1'] == {'short': 1, 'wrong': 1, 'pos': r['a'], 'vt': 0}),
         '2. danach lange genug gehalten → kein neuer Fehler, weiter': t(lambda: r['s2']['short'] == 1 and r['s2']['wrong'] == 1 and r['s2']['pos'] == r['a'] + 1),
         '3. kurzer Ton (0,2 s) sofort losgelassen ist in Ordnung': t(lambda: r['s3']['dur'] < 0.3 and r['s3']['short'] == 1 and r['s3']['pos'] == r['s3']['j'] + 1),
         '4. Bass klingt unter den nächsten Griff – zu früh losgelassen → Fehler am Bass-Griff, zurück': t(lambda: r['bassIn'] and r['s4']['short'] == 2 and r['s4']['wset'] and r['s4']['pos'] == r['s4']['jb']),
         '5. Mikrofon: keine Haltedauer-Prüfung': t(lambda: (r['s5']['short'] or 0) == 0 and r['s5']['wrong'] == 0 and r['s5']['pos'] == r['s5']['a'] + 1),
         '6. im Takt: zu früh losgelassen → 1 Fehler, kein Zurückspringen': t(lambda: r['s6gr'] == 0 and r['s6']['short'] == 1 and r['s6']['wrong'] == 1 and r['s6']['pos'] == r['s6']['a'] + 1),
         '7. letzter Griff: nicht sofort fertig, wartet auf das Halten': t(lambda: r['s7']['dur'] >= 0.8 and not r['s7']['doneAtPress'] and r['s7']['endWait'] and not r['s7']['doneEarly']),
         '7. letzter Ton zu früh losgelassen → fertig, Ergebnis nennt „zu kurz gehalten“': t(lambda: r['s7']['short'] == 1 and r['s7']['done'] and 'zu kurz gehalten' in r['s7']['msg']),
         '7b. letzter Ton gehalten → endet von selbst ohne Fehler': t(lambda: r['s7b']['done'] and not r['s7b']['short']),
         'Protokoll zählt „short“': t(lambda: r['log'] >= 1),
         'Version 5.83': t(lambda: r['ver'].startswith('Version 5.83')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
