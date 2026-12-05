"""v5.89 „ehrliches Geschafft“ (Felix 04.12.: „Hab das Gefühl ich kann es, verspiel mich aber trotzdem noch“; Plan: „hört sich gut an“).
Ganzer Song: „Durchgespielt“ bleibt wie bisher. NEU „sauber“ = ab Griff 1, ≤ 3 Stocker über 1,5 s, ≤ 6 % falsche Griffe (Für Elise: 8).
 1. sauberer Lauf → +10 % Tempo, Text „Kalt-Test sauber – sitzt wirklich“, lila Stern (z.master), Protokoll clean=1, cold=1
 2. zweiter sauberer Lauf am selben Tag → +10 %, „Sauber ✓ (heute 2×)“, kein neuer Kalt-Test
 3. geschafft, aber 11 falsche Griffe → nicht sauber, Tempo bleibt, Text nennt, was fehlt
 4. geschafft, aber 4 Stocker von 2 s → nicht sauber, Tempo bleibt
 5. neuer Tag, erster Lauf unsauber → Kalt-Test nicht sauber (kein lila Stern); ein späterer sauberer Lauf am selben Tag gibt Tempo, aber keinen Stern
 6. Übersicht zeigt den lila Stern bzw. den Kalt-Test
usage: python3 tools/bench/sauberetest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
SONGS = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
JS = r"""async (SG)=>{window.toast=()=>{};window.AW_NOLOOP=true;window.playTone=()=>{};window.fxKnock=()=>{};window.fxLine=()=>{};window.fxBig=()=>{};
 const o={};const it={id:'fe',type:'midi',title:'Für Elise',artist:'x',data:b64FromBuf(writeMidi(SG.fuer_elise.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};
 LIB=[it];save('kt_lib',LIB);MEMS={};save('kt_v8log',[]);openMem(it);const gs=MEM.gs,z=()=>zlState(),N=z().st.length;
 const press=j=>{for(const m of gs[j].mids)memPress(m,'kb')};
 /* jeder Griff im Lied-Takt: Wartezeit = Abstand im Lied / Tempo (+ extra[j]) */
 const play=(r,bad,extra)=>{bad=bad||{};extra=extra||{};{let n=0;while(r.demo&&n++<5000)zlTick(r,0.02)}
   for(let j=r.pos;j<=r.b;j++){if(j>r.a){const g=(gs[j].start-gs[j-1].start)/r.tempo+(extra[j]||0);for(let t=0;t<g;t+=0.02)zlTick(r,0.02)}for(let i=0;i<(bad[j]||0);i++)memPress(30,'kb');press(j)}};
 const reset=ts=>{const y=z();y.st=Array(N).fill(4);y.song=1;y.ts=ts;y.tf={};y.tu={};y.bc={};y.lf={};y.lw={};y.nj={};y.nq=null;y.rep=null;for(let q=1;q<N;q++)y.nd[q]=1;for(const bb of zlBlocks(N))y.bd[zlBK(bb)]=1;y.bh={s0:1};delete y.cold;delete y.cleanD;delete y.master;memSaveAll()};
 const last=()=>(load('kt_v8log')||[]).slice(-1)[0];
 const run=(bad,extra)=>{const r=zlStart(zlPick(z()));play(r,bad,extra);const x={ok:r.res.ok,sub:r.res.sub,tempo:r.tempo,ts:z().ts,master:z().master||0,cold:z().cold,log:last()};memStop();return x};
 reset(6);o.n=gs.length;
 o.r1=run();o.r2=run();
 const ten={};for(let j=5;j<gs.length;j+=13)ten[j]=1;o.wrongN=Object.keys(ten).length;o.r3=run(ten);
 const st4={};for(const j of [20,50,90,120])st4[j]=2;o.r4=run({},st4);
 /* neuer Tag */
 {const y=z();y.cold.d='2000-01-01';y.cleanD.d='2000-01-01';delete y.master;memSaveAll()}
 o.r5=run(ten);o.r6=run();
 zlHome();o.sum=$('#zlSum').textContent;
 {const y=z();y.master=1;memSaveAll()}zlHome();o.sum2=$('#zlSum').textContent;o.node=!!document.querySelector('#zlPathH .zlN.song.master');
 o.ver=$('#verTxt').textContent;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 800, 'height': 360}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(2500); await pg.evaluate("localStorage.clear()")
        try: r = await pg.evaluate(JS, SONGS)
        except Exception as e: r = {'crash': str(e)[:400]}
        await br.close()
    print(json.dumps({k: (v if k not in ('r1','r2','r3','r4','r5','r6') else {a: v[a] for a in v if a != 'log'} | {'clean': v['log'].get('clean'), 'cold': v['log'].get('cold'), 's15': v['log'].get('s15')}) for k, v in r.items()}, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    c = {'sauberer Lauf → +10 % (60 → 70 %)': t(lambda: r['r1']['ok'] and r['r1']['ts'] == 7),
         'erster Lauf des Tages sauber → „sitzt wirklich“, lila Stern, Protokoll clean=1 cold=1': t(lambda: 'sitzt wirklich' in r['r1']['sub'] and r['r1']['master'] == 1 and r['r1']['log']['clean'] == 1 and r['r1']['log']['cold'] == 1),
         'zweiter sauberer Lauf → +10 %, „heute 2×“, kein neuer Kalt-Test': t(lambda: r['r2']['ts'] == 8 and 'heute 2×' in r['r2']['sub'] and not r['r2']['log'].get('cold')),
         '11 falsche Griffe (> 8) → durchgespielt, nicht sauber, Tempo bleibt, Text nennt was fehlt': t(lambda: r['wrongN'] == 11 and r['r3']['ok'] and r['r3']['ts'] == 8 and 'Sauber wäre' in r['r3']['sub'] and r['r3']['log']['clean'] == 0),
         '4 Stocker von 2 s → durchgespielt, nicht sauber, Tempo bleibt': t(lambda: r['r4']['ok'] and r['r4']['ts'] == 8 and r['r4']['log']['s15'] == 4 and r['r4']['log']['clean'] == 0),
         'neuer Tag, erster Lauf unsauber → Kalt-Test nicht sauber, kein lila Stern': t(lambda: r['r5']['cold']['clean'] == 0 and r['r5']['master'] == 0 and 'Kalt-Test heute: noch nicht sauber' in r['r5']['sub']),
         'danach sauber am selben Tag → +10 %, aber kein lila Stern': t(lambda: r['r6']['ts'] == 9 and r['r6']['master'] == 0),
         'Übersicht: Kalt-Test „noch nicht sauber“, mit Stern „Sitzt wirklich“ + lila Punkt im Pfad': t(lambda: 'noch nicht sauber' in r['sum'] and 'Sitzt wirklich' in r['sum2'] and r['node']),
         'Version 5.99': t(lambda: r['ver'].startswith('Version 5.99')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
