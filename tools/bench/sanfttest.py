"""v6.17: Verblassen sanfter und erst, wenn es sicher sitzt.
Felix 16.12.: „Ich sehe fast alle Noten, dann ein paar, auf einmal alle weg – ich bleib stuck. Wie kann die App nicht erkennen, dass ich noch nicht so weit bin?“
Je Stufe 2 sichere Durchgänge (≤ 1 Fehler, ≤ 1× lange gesucht); 4 Stufen: alle 50 % → alle 30 % → jeder 2. Griff → jeder 4. Griff (Anker), dann aus dem Kopf.
usage: python3 tools/bench/sanfttest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
SONGS = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
JS = r"""(S)=>{window.toast=()=>{};window.AW_NOLOOP=true;window.playTone=()=>{};window.playClick=()=>{};const o={};
 const ns=S.fly_me,it={id:'fly_me',type:'midi',title:'Fly Me',artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};LIB=[it];save('kt_lib',LIB);MEMS={};save('kt_v8log',[]);
 openMem(it);const gs=MEM.gs,R=()=>MEM.run,z=()=>zlState(),
   tick=(sec)=>{const r0=MEM.run;for(let t=0;t<sec;t+=0.02){const r=MEM.run;if(!r||r!==r0)break;zlTick(r,0.02)}},
   play=(r,bad,slow)=>{bad=bad||{};slow=slow||{};{let n=0;while(r.demo&&n++<5000)zlTick(r,0.02)}for(let j=r.pos;j<=r.b;j++){if(j>r.a){let n=0;while(r.vt<gs[j].start-0.01&&n++<2000)zlTick(r,0.02)}if(slow[j]){for(let t=0;t<slow[j];t+=0.02)zlTick(r,0.02)}for(let i=0;i<(bad[j]||0);i++)memPress(30,'kb');for(const m of gs[j].mids)memPress(m,'kb')}};
 MEM.rec[zlKey()]={cv:2,n:89,cuts:[0,13,26,35,46,59,72,81],st:[4,4,2,0,0,0,0,0],eh:[0,0,0,0,0,0,0,0],stars:[2,2,0,0,0,0,0,0],song:0,kc:[2,2,0,0,0,0,0,0],sid:ZL_SID};memSaveAll();
 const steps=[];let r=zlStart(zlPick(z()));
 const vis=r=>{let v=0,n=0;for(let j=r.la;j<=r.b;j++){n++;if(zlAlpha(r,j)>0)v++}return v+'/'+n};
 for(let i=0;i<9&&r&&r.stage===3;i++){steps.push({fade:r.fade,vis:vis(r),txt:zlStageTxt(r)});play(r,i===0?{[r.la+2]:1}:{});steps[steps.length-1].res={ok:r.res.ok,sub:r.res.sub,kind:r.res.kind};tick(4);r=R()}
 o.steps=steps;o.after={stage:r&&r.stage,k:r&&r.k};memStop();
 /* geschafft, aber 3× lange gesucht → Stufe bleibt, kein Fehlversuch */
 const q=z();q.st[2]=2;q.eh[2]=1;q.eg={};q.ef={};memSaveAll();r=zlStart({k:2,stage:3});play(r,{},{[r.la+2]:3,[r.la+4]:3,[r.la+6]:3});o.slow={ok:r.res.ok,sub:r.res.sub,eh:z().eh[2],ef:(z().ef||{})[2]||0,next:r.next};memStop();
 /* 2× klar daneben auf Stufe 2 → wieder Stufe 1 */
 q.eh[2]=1;q.eg={};q.ef={};memSaveAll();for(let i=0;i<2;i++){r=zlStart({k:2,stage:3});play(r,{[r.la+1]:1,[r.la+3]:1,[r.la+5]:1})}o.back={eh:z().eh[2],sub:r.res.sub};memStop();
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
    st = r.get('steps', [])
    c = {'je Stufe 2 sichere Durchgänge: Stufen 0,0,1,1,2,2,3,3, dann aus dem Kopf': t(lambda: [x['fade'] for x in st] == [0, 0, 1, 1, 2, 2, 3, 3] and r['after']['stage'] == 4 and r['after']['k'] == 2),
         'Anzeige „1/4“ … „4/4“': t(lambda: 'Verblassen 1/4' in st[0]['txt'] and 'Verblassen 4/4' in st[6]['txt']),
         'sichtbar (v6.21): es fehlen von Stufe zu Stufe mehr Griffe, ein paar Anker bleiben': t(lambda: (lambda v: v[0] < 9 and v[2] < v[0] and v[4] < v[2] and v[6] <= v[4] and v[6] >= 1)([int(x['vis'].split('/')[0]) for x in st])),
         'erster sicherer Lauf: „Sicher! Noch 1× so“, kein Fehlversuch': t(lambda: not st[0]['res']['ok'] and 'Noch 1× so' in st[0]['res']['sub'] and st[0]['res']['kind'] == 'better'),
         'letzte Stufe: „dann aus dem Kopf“': t(lambda: 'aus dem Kopf' in st[6]['res']['sub']),
         'durch, aber 3× lange gesucht → Stufe bleibt, kein Fehlversuch': t(lambda: not r['slow']['ok'] and 'länger gesucht' in r['slow']['sub'] and r['slow']['eh'] == 1 and r['slow']['ef'] == 0 and r['slow']['next']['stage'] == 3),
         '2× klar daneben → wieder deutlicher': t(lambda: r['back']['eh'] == 0 and 'deutlicher' in r['back']['sub']),
         'Version 6.25': t(lambda: r['ver'].startswith('Version 6.25')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    bad = [k for k, v in c.items() if not v]
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(1 if bad else 0)
asyncio.run(main())
