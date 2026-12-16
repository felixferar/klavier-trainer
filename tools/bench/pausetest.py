"""v6.12/v6.14: Nach dem Neu-Öffnen der App (v6.12: nach 30 Min. Pause) fängt ein angefangener Teil wieder von vorn an.
Felix 16.12.: „Ich fange einen Teil an, höre in der Mitte auf und will ein paar Stunden später weitermachen. Wenn die Noten ausgeblendet sind
(komplett oder teilweise), komme ich gar nicht rein in den Flow – ich will immer von vorne mit einem Teil beginnen, falls ich ihn nicht abgeschlossen habe.“
usage: python3 tools/bench/pausetest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
SONGS = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
JS = r"""(S)=>{const T=[];window.toast=(m)=>{T.push(m)};window.AW_NOLOOP=true;window.playTone=()=>{};window.playClick=()=>{};const o={};
 const ns=S.fly_me,it={id:'fly_me',type:'midi',title:'Fly Me',artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};LIB=[it];save('kt_lib',LIB);MEMS={};save('kt_v8log',[]);
 openMem(it);const z=()=>zlState(),H=36e5,now=Date.now(),cuts=[0,13,26,35,46,59,72,81];
 const set=(x)=>{MEM.rec[zlKey()]=Object.assign({cv:2,n:89,cuts,st:[4,4,0,0,0,0,0,0],eh:[0,0,0,0,0,0,0,0],stars:[2,2,0,0,0,0,0,0],song:0,kc:[2,2,0,0,0,0,0,0],nd:{1:1,2:1,3:1,4:1,5:1,6:1,7:1},bd:{'0-1':1},bh:{'b0-1':1},bc:{},lf:{},lw:{}},x);memSaveAll()};
 const snap=()=>{const q=z();zlHome();return {go:$('#zlGo').textContent,st:q.st.join(''),eh:q.eh.join(''),kc:q.kc.join(''),bh:Object.keys(q.bh||{}).sort().join(','),bc:Object.keys(q.bc||{}).length,toast:T.splice(0).join(' | ')}};
 window.AW_NOW=now;
 /* 1) Zeile 3 mitten im Verblassen (2/3), 3 Stunden Pause → wieder „Mit Noten“ */
 set({st:[4,4,2,0,0,0,0,0],eh:[0,0,1,0,0,0,0,0],lt:now-3*H,sid:1});o.fade=snap();
 /* 2) Zeile 3 bei „aus dem Kopf“ (1× sauber), Pause → wieder „Mit Noten“ */
 set({st:[4,4,3,0,0,0,0,0],kc:[2,2,1,0,0,0,0,0],lt:now-3*H,sid:1});o.kopf=snap();
 /* 3) App nicht zu gewesen (gleiche Sitzung) → weiter, wo du warst */
 set({st:[4,4,2,0,0,0,0,0],eh:[0,0,1,0,0,0,0,0],lt:now-6e5,sid:ZL_SID});o.kurz=snap();
 /* 4) alter Stand ohne Zeitstempel (vor v6.12 geübt) → ebenfalls neu anfangen (v6.16) */
 set({st:[4,4,2,0,0,0,0,0],eh:[0,0,1,0,0,0,0,0]});o.ohne=snap();
 /* 5) Zeile 3 nur „Hören“ geschafft (noch Noten voll) → nichts zurückzusetzen */
 set({st:[4,4,1,0,0,0,0,0],lt:now-3*H,sid:1});o.hoeren=snap();
 /* 6) Stück 1–4 am Stück: blasser Durchgang geschafft, aus dem Kopf angefangen (Zeile 1 ✓) → wieder mit blassen Noten */
 set({st:[4,4,4,4,0,0,0,0],kc:[2,2,2,2,0,0,0,0],stars:[2,2,2,2,0,0,0,0],bd:{'0-1':1,'2-3':1},bh:{'b0-1':1,'b2-3':1,'b0-3':1},bc:{'b0-3':[0]},lt:now-3*H,sid:1});o.blk=snap();
 /* 7) ganzer Song, noch nicht gesessen: weiter ab Zeile 5 → nach der Pause wieder blass ab Zeile 1 */
 const all={st:[4,4,4,4,4,4,4,4],kc:[2,2,2,2,2,2,2,2],stars:[2,2,2,2,2,2,2,2]},bd={};for(const b of zlBlocks(8))bd[zlBK(b)]=1;const bh={s0:1};for(const k in bd)bh['b'+k]=1;
 set(Object.assign({},all,{bd,bh,bc:{s0:[0,1,2,3,4,5]},lt:now-3*H,sid:1}));o.song=snap();
 /* 8) Song sitzt schon → nichts ändern (immer der ganze Song von vorn, wie bisher) */
 set(Object.assign({},all,{bd,bh,song:1,lt:now-3*H,sid:1}));o.sitzt=snap();
 /* 9) Weg über „Los“ direkt (ohne Übersicht) und Zeitstempel beim Start */
 set({st:[4,4,2,0,0,0,0,0],eh:[0,0,2,0,0,0,0,0],lt:now-3*H,sid:1});zlGo();const r=MEM.run;o.go={stage:r.stage,k:r.k,alpha:zlAlpha(r,r.la+2),lt:z().lt===now,toast:T.splice(0).join(' | ')};memStop();
 /* 10) App in den Hintergrund und zurück, ohne Zeit dazwischen → Neustart */
 set({st:[4,4,2,0,0,0,0,0],eh:[0,0,1,0,0,0,0,0]});zlStart({k:2,stage:3});const vis=v=>{Object.defineProperty(document,'visibilityState',{value:v,configurable:true});document.dispatchEvent(new Event('visibilitychange'))};
 T.splice(0);vis('hidden');vis('visible');{const q=z();o.bg={st:q.st.join(''),go:$('#zlGo').textContent,toast:T.splice(0).join(' | '),run:!!MEM.run}}
 /* 11) v6.19: nach dem Neustart ist „Mit Noten“ Aufwärmen – 3× lange gesucht zählt nicht */
 set({st:[4,4,2,0,0,0,0,0],eh:[0,0,1,0,0,0,0,0],lt:now-3*H,sid:1});zlHome();T.splice(0);{const gs=MEM.gs;let r=zlStart(zlPick(z()));const txt=zlStageTxt(r);{let n=0;while(r.demo&&n++<5000)zlTick(r,0.02)}
  for(let j=r.pos;j<=r.b;j++){if(j>r.a){let n=0;while(r.vt<gs[j].start-0.01&&n++<2000)zlTick(r,0.02)}if(j===r.la+2||j===r.la+4||j===r.la+6)for(let t=0;t<3;t+=0.02)zlTick(r,0.02);for(const m of gs[j].mids)memPress(m,'kb')}
  o.wu={txt,ok:r.res.ok,sub:r.res.sub,next:r.next,st:z().st[2]};memStop()}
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
    c = {'Verblassen 2/3 + 3 Std. Pause → Zeile 3 wieder „Mit Noten“, Hinweis': t(lambda: r['fade']['st'] == '44100000' and r['fade']['eh'] == '00000000' and 'Mit Noten' in r['fade']['go'] and 'Zeile 3 wieder mit Noten' in r['fade']['toast']),
         'aus dem Kopf (1× sauber) + Pause → wieder „Mit Noten“, Zähler auf 0': t(lambda: r['kopf']['st'] == '44100000' and r['kopf']['kc'] == '22000000' and 'Mit Noten' in r['kopf']['go']),
         'gleiche Sitzung → weiter beim Verblassen': t(lambda: r['kurz']['st'] == '44200000' and r['kurz']['eh'] == '00100000' and 'Verblassen' in r['kurz']['go'] and not r['kurz']['toast']),
         'ohne Zeitstempel (alter Stand) → auch wieder „Mit Noten“': t(lambda: r['ohne']['st'] == '44100000' and r['ohne']['eh'] == '00000000' and 'Mit Noten' in r['ohne']['go']),
         'nur „Hören“ geschafft → kein Hinweis, Noten ohnehin voll': t(lambda: r['hoeren']['st'] == '44100000' and not r['hoeren']['toast']),
         'Stück am Stück angefangen → wieder mit blassen Noten, ✓ weg': t(lambda: r['blk']['go'] == 'Weiter: Zeilen 1–4 am Stück · mit blassen Noten' and 'b0-3' not in r['blk']['bh'].split(',') and r['blk']['bc'] == 0 and 'Zeilen 1–4' in r['blk']['toast']),
         'ganzer Song (sitzt noch nicht) → blass ab Zeile 1': t(lambda: r['song']['go'] == 'Weiter: Ganzer Song · 60 % · mit blassen Noten' and r['song']['bc'] == 0 and 'ganzer Song' in r['song']['toast']),
         'Song sitzt → nichts ändern': t(lambda: not r['sitzt']['toast'] and 'Bonus' in r['sitzt']['go']),
         'direkt über Los: Zeile 3 mit vollen Noten, Zeitstempel gesetzt': t(lambda: r['go']['k'] == 2 and r['go']['stage'] == 2 and r['go']['alpha'] == 1 and r['go']['lt'] and 'Zeile 3' in r['go']['toast']),
         'App weg und zurück → Übersicht zeigt gleich „Mit Noten“': t(lambda: r['bg']['st'] == '44100000' and 'Mit Noten' in r['bg']['go'] and 'Zeile 3' in r['bg']['toast'] and not r['bg']['run']),
         'Aufwärmen nach Neustart: Suchen zählt nicht, danach Verblassen': t(lambda: 'Aufwärmen' in r['wu']['txt'] and r['wu']['ok'] and 'Aufgewärmt' in r['wu']['sub'] and r['wu']['next']['stage'] == 3 and r['wu']['st'] == 2),
         'Version 6.20': t(lambda: r['ver'].startswith('Version 6.20')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    bad = [k for k, v in c.items() if not v]
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(1 if bad else 0)
asyncio.run(main())
