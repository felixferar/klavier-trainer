"""v5.05: Abtastung alle 22 ms; kommt die App nicht hinterher (Bilder > 0,25 s verspätet), schaltet sie auf 40 ms zurück.
v6.03 (Handy-Messung 06.12.): Zurückgeschaltet wird nur noch, wenn der Rückstand ANHÄLT (≥ 10 Bilder in Folge UND ≥ 3 s). Eine einzelne Rechenpause von einer halben
Sekunde (die Vorschau der Notenzahl bei langen Liedern) schaltete sonst für den Rest des Videos auf die halbe Bilddichte – am Handy im letzten Viertel jedes langen Lieds.
Dazu: Dauert die Vorschau länger als 120 ms, wird die Notenzahl ab da nur noch hochgerechnet (keine weiteren Rechenpausen).
usage: python3 tools/bench/lagtest.py $PWD/web/index.html"""
import sys, asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(1500)
        src = await pg.evaluate("()=>{const a=document.documentElement.innerHTML;return {i22:/interval:22/.test(a),fb:/SCAN\\.slow=true/.test(a)}}")
        r = await pg.evaluate("""()=>{const sent=[];window.nat=(c,x)=>{sent.push([c,x&&x.interval]);return Promise.resolve({ok:true})};
          window.scanCore=()=>{};window.diagFrame=()=>{};window.ytp={getPlayerState:()=>1,getCurrentTime:()=>0};
          Object.assign(SCAN,{on:true,keys:[{}],vtMap:[],natArgs:{interval:22},lagMin:null,lagN:0,lagT:null,slow:false});
          const d=btoa('x');
          for(let i=0;i<30;i++)scanFrame({t:performance.now()-5,d,w:1,n:1}); const okFast=!SCAN.slow&&sent.length===0;
          // eine Rechenpause: 25 verspätete Bilder kurz hintereinander – das ist kein langsames Gerät
          for(let i=0;i<25;i++)scanFrame({t:performance.now()-400,d,w:1,n:1}); const burst=!SCAN.slow&&sent.length===0&&SCAN.lagT!=null;
          // ein pünktliches Bild: Zähler und Uhr zurück
          scanFrame({t:performance.now()-5,d,w:1,n:1}); const reset=SCAN.lagN===0&&SCAN.lagT==null;
          // anhaltender Rückstand: seit 3,1 s verspätet, aber erst 9 Bilder in Folge → noch nicht
          for(let i=0;i<9;i++){scanFrame({t:performance.now()-400,d,w:1,n:1});SCAN.lagT=performance.now()-3100} const not9=!SCAN.slow;
          scanFrame({t:performance.now()-400,d,w:1,n:1}); const slow=SCAN.slow&&sent.length===1&&sent[0][0]==='scanStart'&&sent[0][1]===40;
          for(let i=0;i<20;i++)scanFrame({t:performance.now()-400,d,w:1,n:1}); const once=sent.length===1;
          // Vorschau: teuer → ab dann hochrechnen
          let calls=0;window.finishScan=()=>{calls++;const t=performance.now();while(performance.now()-t<150);return new Array(100)};
          SCAN.okT=1;SCAN.events=new Array(200);liveN.t=-1e6;liveN.ms=0;liveN.n=0;liveN.ext=null;
          const n1=liveNotes(),ext1=liveN.ext;SCAN.events=new Array(400);const n2=liveNotes(),c2=calls;SCAN.events=new Array(390);const n3=liveNotes();
          // billige Vorschau: bleibt echt
          let cheap=0;window.finishScan=()=>{cheap++;return new Array(7)};liveN.t=-1e6;liveN.ms=0;liveN.n=0;liveN.ext=null;SCAN.events=new Array(200);const m1=liveNotes(),extC=liveN.ext;
          return {okFast,burst,reset,not9,slow,once,n1,ext1,n2,c2,n3,m1,extC,cheap}}""")
        await br.close()
    ok = True
    for k, v in [('Code: Intervall 22 ms', src['i22']), ('Code: Rückschaltung vorhanden', src['fb']), ('pünktliche Bilder: bleibt schnell', r['okFast']),
                 ('eine Rechenpause (25 verspätete Bilder in Folge, aber keine 3 s): bleibt schnell', r['burst']), ('ein pünktliches Bild setzt Zähler und Uhr zurück', r['reset']),
                 ('3 s Rückstand, aber erst 9 Bilder in Folge: noch schnell', r['not9']), ('anhaltender Rückstand (≥ 10 Bilder und ≥ 3 s): zurück auf 40 ms', r['slow']), ('nur einmal umschalten', r['once']),
                 ('teure Vorschau (150 ms): einmal echt gerechnet (100 Noten), Verhältnis gemerkt', r['n1'] == 100 and abs((r['ext1'] or 0) - 0.5) < 1e-9),
                 ('…danach nur noch hochgerechnet (200 bei doppelt so vielen Ereignissen), keine zweite Rechenpause', r['n2'] == 200 and r['c2'] == 1),
                 ('…und die Zahl läuft nie rückwärts', r['n3'] == 200),
                 ('billige Vorschau: bleibt echt gerechnet', r['m1'] == 7 and r['extC'] is None and r['cheap'] == 1), ('keine Seitenfehler', not errs)]:
        print(('OK  ' if v else 'FEHLER ') + k); ok &= bool(v)
    if errs: print(errs[:3])
    print('ALLES OK' if ok else 'FEHLGESCHLAGEN'); sys.exit(0 if ok else 1)
asyncio.run(main())
