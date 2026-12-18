"""v6.09: Der Vorgriff auf den fast gleichzeitig notierten Nachbargriff (≤ 0,16 s) zählt je Griff und Taste nur EINMAL.
Felix 14.12. („this is what falling in love feels like“): „Eine Note ist dran, ich drücke sie, sie ist richtig und leuchtet grün. Eigentlich müsste ich eine andere drücken –
aber wenn ich die Taste ganz oft drücke, wird sie jedes Mal grün.“
Stelle im Song: C#5 (0,13 s kurz) direkt vor D#5. Wer das C#5 auslässt und D#5 drückt, bekam bei JEDEM Anschlag Grün – kein Fehler, kein Weiter, kein Hinweis.
Prüft mit denselben Tönen und Zeiten wie im Song (Griffe 25–28): erster Vorgriff grün; zweiter Anschlag rot und als Fehlgriff gezählt; danach C#5 → weiter, D#5 muss neu
gegriffen werden; die unsaubere Reihenfolge (D#5 knapp vor C#5) geht weiter in einem Zug durch; ein alter Vorgriff (> 0,4 s) zählt nicht mehr.
usage: python3 tools/bench/vorgriffeinmaltest.py $PWD/web/index.html"""
import sys, os, asyncio
from playwright.async_api import async_playwright
app = 'file://' + os.path.abspath(sys.argv[1])
JS = r"""async()=>{window.toast=()=>{};window.playTone=()=>{};window.AW_NOLOOP=1;S.fingers=false;const o={};
 /* Zeiten aus dem Song: C3 19,44 · C#5 20,821 · D#5 20,955 · F#4 21,456 – davor zwei Töne als Anlauf, das Muster dreimal */
 const ns=[];for(let r=0;r<3;r++){const t=1+r*4;ns.push({m:75,start:t,dur:0.5,hand:'R'},{m:48,start:t+0.58,dur:1.3,hand:'L'},{m:73,start:t+1.961,dur:0.134,hand:'R'},{m:75,start:t+2.095,dur:0.5,hand:'R'},{m:66,start:t+2.596,dur:0.6,hand:'R'})}
 const it={id:'vg',type:'midi',title:'T',artist:'x',data:b64FromBuf(writeMidi(ns)),video:{v:2}};LIB=[it];openMem(it);const gs=MEM.gs;o.n=gs.length;
 const real=performance.now.bind(performance);let off=0;performance.now=()=>real()+off;
 const wait=s=>{const R=MEM.run;for(let i=0;i<Math.round(s/0.02);i++){off+=20;zlTick(R,0.02)}};
 const press=m=>{const R=MEM.run,g0=R.good.get(m),b0=R.bad.get(m),p0=R.pos,w0=R.wraw;KB.held.add(m);zlPress(m);const r={g:R.good.get(m)!==g0,b:R.bad.get(m)!==b0,adv:R.pos-p0,err:R.wraw-w0};wait(0.04);KB.held.delete(m);KB.rel.set(m,performance.now());return r};
 const start=()=>{zlStart({k:-1,stage:4,t:0,spot:{a:0,b:gs.length-1,type:'x',stage:4,fails:0,sv:1}});const R=MEM.run;if(R.demo)zlDemoEnd(R);press(75);wait(0.5);press(48);wait(1);return MEM.run};
 /* 1) C#5 ist dran, D#5 (der Griff danach) wird immer wieder gedrückt */
 let R=start();o.dran=[...gs[R.pos].mids].join()==='73';o.p=[];for(let i=0;i<5;i++){o.p.push(press(75));wait(0.5)}
 /* danach richtig: C#5, dann D#5 neu greifen */
 o.cis=press(73);wait(0.15);o.posNachCis=R.pos;o.dis=press(75);o.posNachDis=R.pos;memStop();
 /* 2) unsaubere Reihenfolge wie bisher erlaubt: D#5 knapp (0,08 s) vor C#5 → beide Griffe in einem Zug */
 R=start();o.q1=press(75);wait(0.04);o.q2=press(73);o.posQ=R.pos;o.errQ=R.wraw;memStop();
 /* 3) alter Vorgriff: D#5 einmal, 1,5 s später C#5 → nur EIN Griff weiter, D#5 muss noch kommen */
 R=start();o.a1=press(75);wait(1.5);o.a2=press(73);o.posA=R.pos;o.a3=press(75);o.posA2=R.pos;memStop();
 /* 4) Schalter aus = altes Verhalten (Gegenprobe) */
 window.PRE_ONCE=false;R=start();o.alt=[];for(let i=0;i<5;i++){o.alt.push(press(75));wait(0.5)}memStop();window.PRE_ONCE=undefined;
 o.ver=document.querySelector('#verTxt').textContent;performance.now=real;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = await br.new_page(viewport={'width': 780, 'height': 360}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(app); await pg.wait_for_timeout(400); r = await pg.evaluate(JS); await br.close()
    P = r['p']
    c = {'Aufbau: C#5 ist dran, D#5 kommt 0,13 s danach': r['dran'] and r['n'] == 15,
         'erster Vorgriff auf D#5: grün, kein Fehler': P[0]['g'] and not P[0]['b'] and P[0]['err'] == 0,
         'zweiter Anschlag derselben Taste: rot und als Fehlgriff gezählt': P[1]['b'] and P[1]['err'] == 1,
         'jeder weitere Anschlag bleibt rot (nie wieder grün, solange C#5 fehlt)': all(x['b'] and not x['g'] for x in P[1:]),
         'es geht dabei nicht weiter': all(x['adv'] == 0 for x in P),
         'danach C#5: grün und genau einen Griff weiter': r['cis']['g'] and r['cis']['adv'] == 1,
         'D#5 muss neu gegriffen werden und zählt dann': r['dis']['g'] and r['dis']['adv'] == 1,
         'unsaubere Reihenfolge (D#5 knapp vor C#5) geht weiter in einem Zug durch, ohne Fehler': r['q1']['g'] and r['q2']['adv'] == 2 and r['errQ'] == 0,
         'alter Vorgriff (1,5 s her) zählt nicht mehr: C#5 bringt nur einen Griff, D#5 danach den nächsten': r['a2']['adv'] == 1 and r['a3']['adv'] == 1 and r['a3']['g'],
         'Gegenprobe mit PRE_ONCE=false: altes Verhalten (immer grün)': all(x['g'] and not x['b'] for x in r['alt']),
         'Version 6.24': r['ver'].startswith('Version 6.24'),
         'keine JS-Fehler': not errs}
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    if not all(c.values()): print(r, errs)
    sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
