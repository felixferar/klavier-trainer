"""v6.07: Aufwärmen – Tonleiter der Tonart, freiwillig und getrennt vom Lernen (Felix 27.11./09.12.2026).
Prüft: Tonart-Erkennung, Lehrbuch-Fingersatz aller 24 Tonleitern, Karte im Auswendig-Bereich, Start mit echtem Klick,
Warte-Modus, Lernstand/„Weiter mit“ unberührt, Zurück → Auswendig-Bereich, Durchspielen im Warte-Modus.
usage: python3 tools/bench/aufwaermtest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
SONGS = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
PRE = r"""()=>{localStorage.clear();save('kt_onb',1);return 1}"""
# Lehrbuch-Fingersatz (1 Oktave aufwärts), Dur und natürliches Moll
EXP = {'maj': {0: ['12312345', '54321321'], 1: ['23123412', '32143213'], 2: ['12312345', '54321321'], 3: ['31234123', '32143213'],
               4: ['12312345', '54321321'], 5: ['12341234', '54321321'], 6: ['23412312', '43213214'], 7: ['12312345', '54321321'],
               8: ['34123123', '32143213'], 9: ['12312345', '54321321'], 10: ['41231234', '32143213'], 11: ['12312345', '43214321']},
       'min': {0: ['12312345', '54321321'], 1: ['34123123', '32143213'], 2: ['12312345', '54321321'], 3: ['31234123', '21432132'],
               4: ['12312345', '54321321'], 5: ['12341234', '54321321'], 6: ['34123123', '43213214'], 7: ['12312345', '54321321'],
               8: ['34123123', '32132143'], 9: ['12312345', '54321321'], 10: ['41231234', '21321432'], 11: ['12312345', '43214321']}}
JS = r"""async (S)=>{window.toast=()=>{};window.AW_NOLOOP=true;window.playTone=()=>{};window.playClick=()=>{};const o={},wait=ms=>new Promise(r=>setTimeout(r,ms));
 /* Fingersatz aller 24 Tonleitern */
 o.fing={maj:{},min:{}};for(let t=0;t<12;t++)for(const mi of [false,true]){const p=wuPcs({tonic:t,minor:mi});o.fing[mi?'min':'maj'][t]=[(wuFingers(p,'R')||[]).join(''),(wuFingers(p,'L')||[]).join('')]}
 /* Tonart-Erkennung an gebauten Liedern */
 const mel=(tonic,minor,oct)=>{const st=minor?[0,2,3,5,7,8,10]:[0,2,4,5,7,9,11],seq=[0,2,4,0,4,2,1,0,3,4,5,4,2,0,6,4,2,0,1,2,0],ns=[];let t=0;
   for(const d of seq){ns.push({midi:60+tonic+st[d]+(oct||0),start:t,dur:d===0||d===4?0.8:0.4});t+=0.5}
   for(let i=0;i<8;i++)ns.push({midi:36+tonic+(i%2?st[4]:0),start:i*1.3,dur:1.2});return ns};
 o.keys={};for(const [n,t,m] of [['C-Dur',0,false],['G-Dur',7,false],['Bb-Dur',10,false],['A-Moll',9,true],['E-Moll',4,true],['Eb-Dur',3,false]]){o.keys[n]=wuName(wuKey(mel(t,m)))}
 /* Fly Me: Karte im Auswendig-Bereich */
 const it={id:'fly_me',type:'midi',title:'Fly Me to the Moon',artist:'Frank Sinatra',data:b64FromBuf(writeMidi(S.fly_me.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};
 LIB=[it];save('kt_lib',LIB);ST.last={id:'fly_me',am:null,bm:null};navStack=['home'];show('home');
 openMem(it);await wait(100);o.card=!$('#wuCard').classList.contains('hidden');o.txt=$('#wuTxt').textContent;o.btns=$$('#wuCard [data-wu]').length;
 o.memBefore=JSON.stringify(MEMS);return o}"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 412, 'height': 915}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(1500); await pg.evaluate(PRE)
        await pg.reload(); await pg.wait_for_timeout(2500)
        r = {}
        try:
            r = await pg.evaluate(JS, SONGS)
            # echter Klick auf „Beide“
            await pg.locator('#wuCard [data-wu="LR"]').scroll_into_view_if_needed()
            await pg.locator('#wuCard [data-wu="LR"]').click(); await pg.wait_for_timeout(400)
            r['play'] = await pg.evaluate("""()=>({top:navStack[navStack.length-1],title:song&&song.title,n:song.notes.length,
              fing:song.notes.every(n=>n.fing>=1&&n.fing<=5&&n.wu),hands:[...new Set(song.notes.map(n=>n.hand))].sort().join(''),
              wait:S.wait,last:ST.last&&ST.last.id,mem:JSON.stringify(MEMS),
              rh:song.notes.filter(n=>n.hand==='R').map(n=>n.fing).join(''),lh:song.notes.filter(n=>n.hand==='L').map(n=>n.fing).join('')})""")
            r['memSame'] = r['play']['mem'] == r['memBefore']
            # Durchspielen im Warte-Modus: jede Gruppe von Tönen drücken
            r['run'] = await pg.evaluate("""async()=>{const wait=ms=>new Promise(r=>setTimeout(r,ms));const groups={};
              for(const n of song.notes){const k=n.start.toFixed(2);(groups[k]=groups[k]||[]).push(n.midi)}
              const ks=Object.keys(groups).sort((a,b)=>a-b);if(!playing)setPlaying(true);await wait(200);
              let pressed=0;for(const k of ks){let g=0;while(t<+k-0.25&&g++<300)await wait(20);for(const m of groups[k]){kbNoteOn(m);pressed++}
                await wait(60);}
              await wait(1500);return {groups:ks.length,pressed,tEnd:t,dur:song.duration}}""")
            await pg.screenshot(path='/home/claude/aufwaermen-spiel.png')
            # zurück → Auswendig-Bereich, Lernstand unverändert
            await pg.evaluate("()=>{if(playing)setPlaying(false);back()}"); await pg.wait_for_timeout(400)
            r['back'] = await pg.evaluate("()=>({top:navStack[navStack.length-1],card:!$('#wuCard').classList.contains('hidden'),mem:JSON.stringify(MEMS),last:ST.last&&ST.last.id,log:(load('kt_wulog')||[]).length})")
            await pg.locator('#wuCard').scroll_into_view_if_needed(); await pg.wait_for_timeout(200)
            await pg.screenshot(path='/home/claude/aufwaermen-karte.png')
            r['ver'] = await pg.evaluate("()=>$('#verTxt').textContent")
        except Exception as e:
            r['crash'] = str(e)[:400]
        await br.close()
    out = {k: v for k, v in r.items() if k not in ('memBefore',)}
    if 'play' in out: out['play'] = {k: v for k, v in out['play'].items() if k != 'mem'}
    if 'back' in out: out['back'] = {k: v for k, v in out['back'].items() if k != 'mem'}
    print(json.dumps(out, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    fbad = [(mm, k) for mm in ('maj', 'min') for k in range(12) if t(lambda: r['fing'][mm][str(k)] != EXP[mm][k])]
    c = {'Lehrbuch-Fingersatz für alle 24 Tonleitern (Dur + Moll, beide Hände)': t(lambda: not fbad),
         'Tonart-Erkennung: C, G, Bb, Eb-Dur, A-, E-Moll': t(lambda: all(k == v for k, v in r['keys'].items())),
         'Auswendig-Bereich: Karte „Aufwärmen · freiwillig“ mit Tonart und 3 Knöpfen': t(lambda: r['card'] and r['btns'] == 3 and 'Tonleiter' in r['txt'] and ('Dur' in r['txt'] or 'Moll' in r['txt'])),
         'Klick „Beide“ öffnet den Player mit der Tonleiter': t(lambda: r['play']['top'] == 'player' and r['play']['title'].startswith('Aufwärmen') and r['play']['hands'] == 'LR'),
         'beide Hände: je 15 Tonleiter-Töne + 3 Akkord-Töne, jeder mit Finger': t(lambda: r['play']['n'] == 36 and r['play']['fing']),
         'Warte-Modus (das Lied wartet bei jedem Ton)': t(lambda: r['play']['wait'] is True),
         '„Weiter mit“ bleibt beim Song': t(lambda: r['play']['last'] == 'fly_me' and r['back']['last'] == 'fly_me'),
         'Lernstand des Songs unverändert': t(lambda: r['memSame'] and r['back']['mem'] == r['memBefore']),
         'Durchspielen im Warte-Modus läuft bis zum Ende': t(lambda: r['run']['groups'] == 16 and r['run']['tEnd'] >= r['run']['dur'] - 1.5),
         'Zurück → Auswendig-Bereich mit Karte': t(lambda: r['back']['top'] == 'mem' and r['back']['card']),
         'Aufwärmen wird mitgeschrieben (kt_wulog)': t(lambda: r['back']['log'] == 1),
         'keine JS-Fehler': not errs and 'crash' not in r}
    bad = [k for k, v in c.items() if not v]
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    if fbad: print('Fingersatz falsch:', fbad)
    print('errs', errs); sys.exit(1 if bad else 0)
asyncio.run(main())
