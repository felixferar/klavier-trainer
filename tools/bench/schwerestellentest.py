"""v6.06: schwere Stellen ohne Frust (Felix 08.12.2026, Rush E).
Befund: claude/befund-rush-e-frust-2026-12-08.md · Konzept: claude/konzept-schwere-stellen-2026-12-08.md
 1. Sprung-Übung: „Mit Noten im Takt“ scheitert an langem Suchen → der Wechsel mit dem längsten Suchen (Griff davor, Sprung, Griff danach) wird im Takt geübt,
    2× ohne Suchen → zurück zur ganzen Zeile. Kein Zurückfallen mehr auf „Griffe üben“ (Pingpong).
 2. Letzte Verblassen-Stufe nach Können: blass sichtbar bleiben nur Griffe, die zuletzt falsch/lange gesucht waren (höchstens die Hälfte); ohne Verlauf wie bisher jeder 2.
 3. Netz bei „Aus dem Kopf“: > 2 s über die Liedzeit gestockt → nächster Griff blass. Kein Fehler, aber „sitzt“ nur ohne Netz.
usage: python3 tools/bench/schwerestellentest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
SONGS = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
JS = r"""(S)=>{ZL.smartHide=false; /* v6.21: prüft das alte Muster (unsichere + jeder 2.); das neue prüft ausblendtest.py */window.toast=()=>{};window.AW_NOLOOP=true;window.playTone=()=>{};window.playClick=()=>{};const o={};
 const ns=S.fly_me,it={id:'fly_me',type:'midi',title:'Fly Me',artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};LIB=[it];save('kt_lib',LIB);MEMS={};save('kt_v8log',[]);
 openMem(it);{const z0=zlState();z0.st=[4,4,1,0,0,0,0,0].slice(0,z0.st.length);z0.kc=z0.st.map(x=>x>=4?2:0);z0.gq=z0.st.map(x=>x>=1?1:0);memSaveAll()}
 const gs=MEM.gs,R=()=>MEM.run,z=()=>zlState(),
   tick=(sec)=>{const r0=MEM.run;for(let t=0;t<sec;t+=0.02){const r=MEM.run;if(!r||r!==r0)break;zlTick(r,0.02)}},
   press=j=>{for(const m of gs[j].mids)memPress(m,'kb')},
   play=(r,from,to,o2)=>{o2=o2||{};for(let j=from;j<=to;j++){if(j>r.a){let n=0;while(r.vt<gs[j].start-0.01&&n++<3000)zlTick(r,0.02)}if(o2.wait&&o2.wait[j])tick(o2.wait[j]);for(let i=0;i<((o2.bad||{})[j]||0);i++)memPress(30,'kb');press(j)}},
   undemo=r=>{if(r.demo)zlDemoEnd(r)};
 const L2=zlLine(z(),2);o.L2=L2;
 /* 1a. Zeile 3 (k=2) im Takt, an la+2 und la+4 je 3 s gesucht → Sprung-Übung für la+2 */
 let r=zlStart({k:2,stage:2});undemo(r);o.gr=r.gr;play(r,r.a,r.b,{wait:{[r.la+2]:3,[r.la+4]:3}});
 o.f1={ok:r.res.ok,msg:r.res.msg,sub:r.res.sub,next:r.next,gq:z().gq[2]};tick(4);r=R();
 o.sp={spot:r.spot&&{type:r.spot.type,a:r.spot.a,b:r.spot.b,c:r.spot.c},a:r.a,b:r.b,gr:r.gr,demo:!!r.demo};undemo(r);zlUI(r);o.sp.stat=$('#zlStat').textContent;o.sp.alpha=zlAlpha(r,r.a+1);
 /* 1b. Sprung mit langem Suchen → nochmal derselbe Sprung, kein Vorspielen mehr */
 undemo(r);play(r,r.a,r.b,{wait:{[r.a+1]:3}});o.s1={ok:r.res.ok,msg:r.res.msg,sub:r.res.sub,fails:r.next.spot&&r.next.spot.fails,type:r.next.spot&&r.next.spot.type};tick(4);r=R();o.s1.demo=!!r.demo;
 /* 1c. zweimal ohne Suchen → zurück zur ganzen Zeile */
 undemo(r);play(r,r.a,r.b);o.s2={ok:r.res.ok,sub:r.res.sub,ok1:r.next.spot&&r.next.spot.ok};tick(4);r=R();undemo(r);play(r,r.a,r.b);o.s3={ok:r.res.ok,sub:r.res.sub,next:r.next};tick(4);r=R();
 o.back={k:r.k,stage:r.stage,spot:!!r.spot,gr:r.gr};memStop();
 /* 1d. dreimal hintereinander zu lange gesucht → nie mehr zurück zu „Griffe üben“ */
 const fl=[];for(let i=0;i<3;i++){r=zlStart({k:2,stage:2});undemo(r);play(r,r.a,r.b,{wait:{[r.la+3]:3,[r.la+5]:3}});fl.push({next:r.next.spot?r.next.spot.type:'zeile',gq:z().gq[2]});memStop()}o.fl=fl;
 /* 1e. lange gesucht nur 1× → geschafft wie bisher */
 r=zlStart({k:2,stage:2});undemo(r);play(r,r.a,r.b,{wait:{[r.la+3]:3}});o.f2={ok:r.res.ok,next:r.next,st:z().st[2]};memStop();
 /* 2. Verblassen nach Können: Verlauf der Zeile 3 enthält la+3 und la+5 (lange gesucht) */
 o.wk=(z().wk||{})[2];
 z().eh[2]=2;memSaveAll();r=zlStart({k:2,stage:3});undemo(r);const la=r.la;o.v={fade:r.fade,weak:r.weak?[...r.weak].sort((x,y)=>x-y):null,
   a3:zlAlpha(r,la+3),a5:zlAlpha(r,la+5),a2:zlAlpha(r,la+2),a4:zlAlpha(r,la+4),a1:zlAlpha(r,la+1)};
 play(r,r.a,r.b,{bad:{[la+1]:1}});o.v.res={ok:r.res.ok};o.v.wk=z().wk[2];memStop();
 /* 2b. ohne Verlauf (neue Zeile 4) → wie bisher jeder 2. Griff */
 delete z().wk[3];z().st[3]=2;z().eh[3]=2;memSaveAll();r=zlStart({k:3,stage:3});undemo(r);o.v0={weak:r.weak,a0:zlAlpha(r,r.la+2),a1:zlAlpha(r,r.la+1)};memStop();
 /* 2c. Obergrenze: höchstens die Hälfte der Zeile bleibt sichtbar */
 {const L=zlLine(z(),3),all=[];for(let j=L.a;j<=L.b;j++)all.push(j);z().wk[3]=[all,all];memSaveAll();r=zlStart({k:3,stage:3});undemo(r);o.cap={n:L.b-L.a+1,w:r.weak.size};memStop()}
 /* 3. Netz: Zeile 3 aus dem Kopf. 1 s stocken → kein Netz; 3 s → nächster Griff blass, kein Fehler, aber nicht „sauber“ */
 z().st[2]=3;z().kc[2]=0;memSaveAll();r=zlStart({k:2,stage:4});undemo(r);
 play(r,r.a,r.la+1,{wait:{[r.la+1]:1}});o.n0={netz:r.netz,netJ:r.netJ};o.n1gap=+((gs[r.pos].start-gs[r.pos-1].start)/r.tempo).toFixed(2);tick(o.n1gap+2.5);o.n1={netz:r.netz,netJ:r.netJ===r.pos,al:zlAlpha(r,r.pos),al2:zlAlpha(r,r.pos+1),wrong:r.wrong,help:r.help};
 play(r,r.pos,r.b);o.n1.res={ok:r.res.ok,msg:r.res.msg,sub:r.res.sub,next:r.next,kc:z().kc[2],st:z().st[2]};tick(4);r=R();
 o.n1.again={k:r.k,stage:r.stage,netz:r.netz,netJ:r.netJ};
 undemo(r);play(r,r.a,r.b);o.n2={ok:r.res.ok,kc:z().kc[2],sub:r.res.sub};memStop();
 const lg=(load('kt_v8log')||[]).filter(e=>e.zl);o.log={sprung:lg.filter(e=>e.why==='sprung').length,netz:lg.filter(e=>e.netz).length,weak:lg.filter(e=>e.weak).length};
 o.ver=$('#verTxt').textContent;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 800, 'height': 360}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(2500); await pg.evaluate("localStorage.clear()")
        try: r = await pg.evaluate(JS, SONGS)
        except Exception as e: r = {'crash': str(e)[:300]}
        await br.close()
    print(json.dumps(r, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    la = lambda: r['L2']['a']
    c = {'Zeile im Takt, 2× lange gesucht → nicht geschafft, „Kurz den Sprung üben: … → …“': t(lambda: not r['f1']['ok'] and 'Kurz den Sprung üben' in r['f1']['sub'] and '→' in r['f1']['sub']),
         'nächster Schritt = Sprung-Übung am schlimmsten Wechsel (Griff davor, Sprung, danach)': t(lambda: r['f1']['next']['spot']['type'] == 'sprung' and r['sp']['spot'] == {'type': 'sprung', 'a': la() + 1, 'b': la() + 3, 'c': la() + 2}),
         'Sprung-Übung: im Takt (nicht „Griffe üben“), Noten voll, zuerst vorgespielt, Leiste sagt „Sprung üben“': t(lambda: r['sp']['gr'] == 0 and r['sp']['alpha'] == 1 and r['sp']['demo'] and 'Sprung üben' in r['sp']['stat']),
         'Sprung mit langem Suchen → noch einmal, ohne neues Vorspielen': t(lambda: not r['s1']['ok'] and 'lange gesucht' in r['s1']['msg'] and r['s1']['fails'] == 1 and r['s1']['type'] == 'sprung' and not r['s1']['demo']),
         '2× ohne Suchen → zurück zur ganzen Zeile im Takt': t(lambda: r['s2']['ok'] and r['s2']['ok1'] == 1 and 'Noch 1×' in r['s2']['sub'] and r['s3']['ok'] and 'ganze Zeile' in r['s3']['sub'] and r['back'] == {'k': 2, 'stage': 2, 'spot': False, 'gr': 0}),
         'kein Pingpong: auch nach 3 Fehlversuchen bleibt „Griffe üben“ erledigt': t(lambda: [f['next'] for f in r['fl']] == ['sprung'] * 3 and all(f['gq'] == 1 for f in r['fl'])),
         '1× lange gesucht → geschafft, weiter Verblassen (wie bisher)': t(lambda: r['f2']['ok'] and r['f2']['next'] == {'k': 2, 'stage': 3} and r['f2']['st'] == 2),
         'Verlauf merkt unsichere Griffe (lange gesucht) der letzten 2 Durchgänge': t(lambda: len(r['wk']) == 2 and la() + 3 in r['wk'][-1] and la() + 5 not in r['wk'][-1]),
         'Verblassen 3/4: unsichere Griffe blass sichtbar, dazu jeder 2. Griff (v6.17)': t(lambda: r['v']['fade'] == 2 and la() + 3 in r['v']['weak'] and r['v']['a3'] == 0.3 and r['v']['a5'] == 0.3 and r['v']['a2'] == 0.3 and r['v']['a4'] == 0.3),
         'Fehler in der Stufe landet im Verlauf': t(lambda: la() + 1 in r['v']['wk'][-1]),
         'ohne Verlauf: wie bisher jeder 2. Griff': t(lambda: r['v0']['weak'] is None and r['v0']['a0'] == 0.3 and r['v0']['a1'] == 0),
         'höchstens die Hälfte der Zeile bleibt sichtbar': t(lambda: r['cap']['w'] == -(-r['cap']['n'] // 2)),
         'Netz: 1 s stocken → kein Netz': t(lambda: r['n0']['netz'] == 0 and r['n0']['netJ'] == -1),
         'Netz: lange gestockt → nur der nächste Griff blass, kein Fehler, keine Hilfe': t(lambda: r['n1']['netz'] == 1 and r['n1']['netJ'] and r['n1']['al'] == 0.45 and r['n1']['al2'] == 0 and r['n1']['wrong'] == 0 and r['n1']['help'] == 0),
         'Netz: alle richtig, aber nicht „sauber“ – nochmal ohne Netz, Zähler bleibt': t(lambda: not r['n1']['res']['ok'] and 'mit Netz' in r['n1']['res']['msg'] and 'ohne Netz' in r['n1']['res']['sub'] and r['n1']['res']['kc'] == 0 and r['n1']['again']['k'] == 2 and r['n1']['again']['stage'] == 4 and r['n1']['again']['netz'] == 0 and r['n1']['again']['netJ'] == -1),
         'Netz: danach ohne Netz → zählt als sauber (1 von 2)': t(lambda: r['n2']['ok'] and r['n2']['kc'] == 1),
         'Protokoll: Sprung, Netz und Verblassen nach Können': t(lambda: r['log']['sprung'] >= 3 and r['log']['netz'] >= 1 and r['log']['weak'] >= 1),
         'Version 6.25': t(lambda: r['ver'].startswith('Version 6.25')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
