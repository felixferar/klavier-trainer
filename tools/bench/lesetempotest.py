"""v5.98 Lesetempo (Versuch): Die Zeile „#tempo 0,5“ in der Warteschlangen-Datei lässt das Video beim Lesen langsamer laufen – nur dann; sonst bleibt alles bei 1×.
Geprüft wird in der echten Seite: (1) die Zeile wird richtig gelesen (Komma oder Punkt, nur 0,25/0,5/0,75; alles andere = normales Tempo);
(2) scanRate liefert das Tempo nur, solange die Warteschlange läuft; (3) nach der Tastatur-Prüfung wird der Player auf genau dieses Tempo gestellt
(ohne die Zeile: 1×) und die Zeitbasis schreibt das Tempo für das Nachspielen mit.
usage: python3 tools/bench/lesetempotest.py $PWD/web/index.html"""
import sys, asyncio, json
from playwright.async_api import async_playwright
JS = r"""()=>{const o={};
 o.p=[rqTempo('#geraet sdk_gphone\n#tempo 0,5\nhttps://youtu.be/abcdefghijk'),rqTempo('# tempo 0.25'),rqTempo('#tempo 0,75\n'),rqTempo('#tempo 2'),rqTempo('#tempo 0,6'),rqTempo('https://youtu.be/abcdefghijk'),rqTempo('text #tempo 0,5')];
 Q.on=false;Q.rate=0.5;o.aus=scanRate();Q.on=true;o.an=scanRate();Q.rate=null;o.ohne=scanRate();Q.on=false;
 /* Zeitbasis: Tempo-Wechsel 0,25 → 0,5 wird mitgeschrieben */
 tbInit(0.25);const got=[];for(let i=0;i<200;i++){const rate=i<60?0.25:0.5,t=1e6+i*23;for(const fr of tbPush({t,vt:10+(i<60?i*23*0.25:60*23*0.25+(i-60)*23*0.5)/1000,st:1,raw:null,w:1,n:1},rate))got.push(fr.f)}
 for(const fr of tbReset())got.push(fr.f);o.log=TB.log.map(x=>x[1]);o.n=got.length;o.mono=got.every((f,i)=>i===0||f>got[i-1]);o.dauer=got[got.length-1]-got[0];
 return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(1500)
        try: r = await pg.evaluate(JS)
        except Exception as e: r = {'crash': str(e)[:300]}
        src = open(sys.argv[1], encoding='utf-8').read()
        await br.close()
    ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    if 'crash' in r: chk('Seite läuft', False, r['crash']); print('FEHLER'); return
    chk('Zeile „#tempo“ gelesen: 0,5 / 0.25 / 0,75', r['p'][:3] == [0.5, 0.25, 0.75], str(r['p'][:3]))
    chk('ungültiges Tempo, keine Zeile oder mitten im Text → normales Tempo', r['p'][3:] == [None, None, None, None], str(r['p'][3:]))
    chk('Tempo gilt nur, solange die Warteschlange läuft', r['aus'] == 1 and r['an'] == 0.5 and r['ohne'] == 1, f"aus {r['aus']}, an {r['an']}, ohne Zeile {r['ohne']}")
    chk('nach der Tastatur-Prüfung wird der Player auf scanRate() gestellt', 'const sr=scanRate();try{ytp.setPlaybackRate(sr)}catch(e){}ytRate=sr' in src)
    chk('Zeitbasis schreibt den Tempo-Wechsel mit und bleibt in der Reihenfolge', r['log'] == [0.25, 0.5] and r['n'] == 200 and r['mono'], f"{r['log']}, {r['n']} Bilder")
    chk('Videozeit läuft mit dem Tempo (60 Bilder 0,25× + 139 Bilder 0,5× ≈ 1,94 s)', abs(r['dauer'] - (60 * 0.023 * 0.25 + 139 * 0.023 * 0.5)) < 0.03, f"{r['dauer']:.3f} s")
    chk('keine Fehler in der Seite', not errs, str(errs)[:200])
    print('OK' if all(ok) else 'FEHLER')
asyncio.run(main())
