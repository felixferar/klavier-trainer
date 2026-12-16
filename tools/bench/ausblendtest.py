"""v6.21: Kluges Ausblenden beim Verblassen.
Felix 16.12.: „immer andere Noten ausblenden – aber mit festem Konzept, damit man am besten lernt“.
Sichere Griffe zuerst, unsichere zuletzt; Anker (erster Griff, Sprung > 7) bleiben; vom Zeilenende her; Zufall wechselt unter gleich sicheren; nie mehr als 2 (Stufe 3–4: 3) am Stück.
usage: python3 tools/bench/ausblendtest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
SONGS = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
JS = r"""(S)=>{window.toast=()=>{};window.AW_NOLOOP=true;window.playTone=()=>{};const o={};
 const ns=S.fly_me,it={id:'fly_me',type:'midi',title:'Fly Me',artist:'x',data:b64FromBuf(writeMidi(ns.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};LIB=[it];save('kt_lib',LIB);MEMS={};
 openMem(it);MEM.rec[zlKey()]={cv:2,n:89,cuts:[0,13,26,35,46,59,72,81],st:[4,4,2,0,0,0,0,0],eh:[0,0,0,0,0,0,0,0],stars:[2,2,0,0,0,0,0,0],song:0,kc:[2,2,0,0,0,0,0,0],sid:ZL_SID};memSaveAll();
 const z=zlState(),r=zlStart({k:2,stage:3});memStop();const la=r.la,b=r.b,n=b-la+1;o.n=n;
 /* alle sicher bis auf zwei unsichere */ z.gk={};for(let j=la;j<=b;j++)z.gk[j]=3;const uns=[la+3,la+6];for(const j of uns)z.gk[j]=0;
 let seed=1;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
 const run=(f,R0)=>{const R=Object.assign({},r,{fade:f});return [...zlHideSet(z,R,rnd)].sort((x,y)=>x-y)};
 const maxRun=h=>{let m=0,c=0;for(let j=la;j<=b;j++){if(h.includes(j)){c++;m=Math.max(m,c)}else c=0}return m};
 o.lv=[0,1,2,3].map(f=>{const h=run(f);return {f,cnt:h.length,first:h.includes(la),uns:uns.filter(j=>h.includes(j)).length,run:maxRun(h)}});
 const sets=new Set();for(let i=0;i<6;i++)sets.add(run(1).join(','));o.variants=sets.size;
 /* vom Ende her: ohne Zufall (rnd=0) bei 25 % fehlen die letzten sicheren Griffe */ {const R=Object.assign({},r,{fade:0});o.end=[...zlHideSet(z,R,()=>0)].sort((x,y)=>x-y).map(j=>j-la)}
 /* Wissen wird nach einem Durchgang gemerkt */ {const R2=zlStart({k:2,stage:2});memStop();R2.pos=R2.b+1;R2.wset=new Set([la+1]);R2.hset=new Set();R2.waits=[];R2.netJ=-1;R2.demo=null;z.gk={};zlKnow(z,R2);o.know={bad:z.gk[la+1],good:z.gk[la+2]}}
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
    L = r.get('lv', [])
    c = {'Anteil wächst je Stufe': t(lambda: L[0]['cnt'] < L[1]['cnt'] < L[2]['cnt'] <= L[3]['cnt']),
         'erster Griff der Zeile bleibt immer sichtbar (Anker)': t(lambda: not any(x['first'] for x in L)),
         'unsichere Griffe bleiben, solange sichere übrig sind (Stufe 1–2)': t(lambda: L[0]['uns'] == 0 and L[1]['uns'] == 0),
         'nie mehr als 2 (Stufe 1–2) bzw. 3 (Stufe 3–4) am Stück': t(lambda: L[0]['run'] <= 2 and L[1]['run'] <= 2 and L[2]['run'] <= 3 and L[3]['run'] <= 3),
         'jeder Durchgang blendet andere Griffe aus': t(lambda: r['variants'] >= 3),
         'ohne Zufall: vom Zeilenende her': t(lambda: max(r['end']) == r['n'] - 1),
         'Wissen gemerkt: Fehler → 0, sauber → 1': t(lambda: r['know']['bad'] == 0 and r['know']['good'] == 1),
         'Version 6.22': t(lambda: r['ver'].startswith('Version 6.22')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(0 if all(c.values()) else 1)
asyncio.run(main())
