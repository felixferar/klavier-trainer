"""v5.94 Zeitbasis: Jedes Bild bekommt die Videozeit, zu der es AUFGENOMMEN wurde (Aufnahmezeit × Tempo + robuster Versatz), nicht mehr das gleitende Mittel
der letzten 40 YouTube-Zeiten – das wackelte, sobald Bilder verspätet ankamen (Noten-Vorschau, Emulator), um ±15–45 ms.
Geprüft wird in der echten Seite mit einer künstlichen Aufnahme, deren wahre Videozeit bekannt ist (0,25× am Anfang, dann 1×; Verspätungen bis 300 ms alle 2 s;
ein Stillstand): die neue Zeit liegt auf wenige ms an der Wahrheit, die alte nicht; jedes Bild wird genau einmal und in der richtigen Reihenfolge gelesen;
Stillstand-Bilder werden nicht gelesen; das Abspieltempo wird für das Nachspielen mitgeschrieben. Dazu (wenn eine echte Aufnahme da ist): der Weg am Handy
(scanFrame → Schlange → scanFlush) liefert dieselben Zeiten und Noten wie das Nachspielen der Messung (schnell/replay_node.js).
usage: python3 tools/bench/zeitbasistest.py $PWD/web/index.html"""
import sys, asyncio, json, os, glob, subprocess
from playwright.async_api import async_playwright
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""(old)=>{window.TB_OLD=old;window.toast=()=>{};window.nat=()=>Promise.resolve({ok:true});
 const got=[],dg=[];window.scanCore=(px,w,n,f)=>{got.push(f)};window.diagFrame=(raw,t,vt,st,f)=>{dg.push([t,f])};
 const cur={st:1,vt:0};ytp={getPlayerState:()=>cur.st,getCurrentTime:()=>cur.vt};
 let s=12345;const rnd=()=>{s|=0;s=s+0x6D2B79F5|0;let x=Math.imul(s^s>>>15,1|s);x=x+Math.imul(x^x>>>7,61|x)^x;return ((x^x>>>14)>>>0)/4294967296};
 const N=3000,SW=150,ST0=1500,ST1=1520,fr=[];let V=10,tp=null;
 for(let i=0;i<N;i++){const t=1e6+i*23+(rnd()-0.5)*2,rate=i<SW?0.25:1,stall=i>=ST0&&i<ST1;if(tp!=null&&!stall)V+=(t-tp)/1000*rate;tp=t;
   let lag=2+rnd()*3;if(rnd()<0.05)lag+=20+rnd()*40;const b=i%87;if(i>200&&b<13)lag+=300-b*23; /* alle 2 s ein Stau: 13 Bilder kommen gemeinsam an */
   fr.push({t,rate,V,st:stall?3:1,vt:V+(stall?0:rate*lag/1000)-rnd()*0.004})}
 Object.assign(SCAN,{on:true,keys:[{}],vtMap:[],natArgs:null,test:false});tbInit(0.25);const d=btoa('xyz');let ahead=null;
 for(let i=0;i<N;i++){const f=fr[i];ytRate=f.rate;cur.st=f.st;cur.vt=f.vt;scanFrame({t:f.t,d,w:1,n:1});
   if(i===1000)ahead={done:got.length,soll:fr.slice(0,1001).filter(x=>x.st===1&&x.t<=f.t-1500).length}}
 const before=got.length;scanFlush();SCAN.on=false;
 const val=fr.filter(x=>x.st===1),err=[];let k=0;
 for(let i=0;i<N;i++){const f=fr[i];if(f.st!==1)continue;const e=got[k++]-f.V;if(i>SW+20&&!(i>ST0-20&&i<ST1+20))err.push(e)}
 const srt=err.slice().sort((a,b)=>a-b),med=srt[srt.length>>1],dev=err.map(e=>Math.abs(e-med)).sort((a,b)=>a-b);
 return {n:got.length,val:val.length,dg:dg.length,nan:dg.filter(x=>Number.isNaN(x[1])).length,order:dg.every((x,i)=>x[0]===fr[i].t),before,ahead,
   rms:Math.sqrt(err.reduce((a,e)=>a+(e-med)*(e-med),0)/err.length)*1000,p99:dev[Math.floor(dev.length*0.99)]*1000,max:dev[dev.length-1]*1000,log:TB.log,t0:fr[0].t,tsw:fr[SW].t}}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        res = {}; errs = []
        for old in (False, True):
            pg = await br.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(1500)
            try: res[old] = await pg.evaluate(JS, old)
            except Exception as e: res[old] = {'crash': str(e)[:300]}
            await pg.close()
        await br.close()
    ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    a, b = res[False], res[True]
    if 'crash' in a or 'crash' in b or errs: print('FEHL  Absturz', a.get('crash'), b.get('crash'), errs[:2]); return print('FEHLER')
    chk('jedes gültige Bild wird genau einmal gelesen', a['n'] == a['val'] == 2980, f"{a['n']} von {a['val']}")
    chk('Aufnahme behält alle Bilder in der Reihenfolge der Aufnahme', a['dg'] == 3000 and a['order'], f"{a['dg']} Bilder")
    chk('Stillstand-Bilder werden nicht gelesen (NaN in der Aufnahme)', a['nan'] == 20, f"{a['nan']}")
    chk('Bilder warten 1,5 s in der Schlange (Blick voraus)', a['ahead']['done'] == a['ahead']['soll'] and a['before'] < a['n'], f"gelesen {a['ahead']['done']}, soll {a['ahead']['soll']}; vor dem Ende {a['before']} von {a['n']}")
    chk('neue Zeit trifft die wahre Videozeit', a['rms'] <= 3 and a['p99'] <= 8, f"Streuung {a['rms']:.1f} ms, 99 % innerhalb {a['p99']:.1f} ms, größte Abweichung {a['max']:.0f} ms")
    chk('alte Zeit (gleitendes Mittel) wackelt deutlich mehr', b['rms'] >= 2.5 * a['rms'] and b['rms'] >= 8, f"alt {b['rms']:.1f} ms, neu {a['rms']:.1f} ms")
    chk('Abspieltempo wird mitgeschrieben', a['log'] == [[a['t0'], 0.25], [a['tsw'], 1]], str(a['log']))
    # echte Aufnahme: Weg am Handy = Nachspielen
    D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag'); c = sorted(glob.glob(D + '/*_mHEWSfudL_w_done.ktd.gz'), key=os.path.getsize)
    if c:
        r = subprocess.run(['node', '--max-old-space-size=3000', os.path.join(H, 'schnell', 'zeitbasis_live.js'), sys.argv[1], c[0]], capture_output=True, text=True, timeout=280)
        try: j = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception: j = {'err': (r.stderr or r.stdout)[-300:]}
        chk('echte Aufnahme: Weg am Handy liefert dieselben Bildzeiten wie das Nachspielen', j.get('order') and j.get('maxd') == 0, f"{j.get('frames')} Bilder, Abweichung {j.get('maxd')}, {j.get('err','')}")
        chk('echte Aufnahme: dieselben Noten', j.get('sameNotes') and j.get('notesA', 0) > 100, f"{j.get('notesA')} / {j.get('notesB')} Noten")
    else: print('     (keine echte Aufnahme gefunden – Vergleich mit dem Nachspielen ausgelassen)')
    print('OK' if all(ok) else 'FEHLER')
asyncio.run(main())
