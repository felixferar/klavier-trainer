"""v6.07: Schneller zum Üben (Felix 26.11./09.12.2026).
Song antippen öffnet direkt den Auswendig-Modus; die Song-Seite gibt es über ⋯ → „Song-Seite öffnen“.
Echte Klicks (Playwright), Bildschirm wie am Handy.
usage: python3 tools/bench/schnelluebentest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
SONGS = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
PRE = r"""()=>{localStorage.clear();save('kt_onb',1);return 1}"""
SETUP = r"""(S)=>{window.toast=()=>{};window.AW_NOLOOP=true;window.playTone=()=>{};window.playClick=()=>{};
 const it={id:'fly_me',type:'midi',title:'Fly Me to the Moon',artist:'Frank Sinatra',data:b64FromBuf(writeMidi(S.fly_me.map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))};
 LIB=[it];save('kt_lib',LIB);navStack=['home'];show('home');setTab('songs');renderHome();return 1}"""
TOP = "()=>({top:navStack[navStack.length-1],stack:navStack.slice(),memOn:!!document.querySelector('#mem.on, #mem:not(.hidden)')})"

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 412, 'height': 915}, has_touch=True); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(1500); await pg.evaluate(PRE)
        await pg.reload(); await pg.wait_for_timeout(2500)
        r = {}
        try:
            await pg.evaluate(SETUP, SONGS)
            rows = await pg.evaluate("()=>[...document.querySelectorAll('#songList .song')].map(d=>d.querySelector('.ttl').textContent)")
            r['rows'] = rows
            # 1) Fly Me antippen -> Auswendig-Modus
            await pg.locator('#songList .song', has_text='Fly Me').locator('.ttl').click(); await pg.wait_for_timeout(400)
            r['tap'] = await pg.evaluate(TOP)
            # 2) zurück -> Startseite
            await pg.evaluate("()=>{memStop&&MEM.run&&memStop();back()}"); await pg.wait_for_timeout(300)
            r['back'] = await pg.evaluate(TOP)
            await pg.evaluate("()=>{setTab('songs');renderHome()}")
            # 3) ⋯ -> Menü mit „Song-Seite öffnen“ -> Song-Seite
            await pg.locator('#songList .song', has_text='Fly Me').locator('.menu').click(); await pg.wait_for_timeout(300)
            r['menuTop'] = await pg.evaluate(TOP)
            r['pageBtn'] = await pg.evaluate("()=>!$('#smPage').classList.contains('hidden')&&$('#songMenu').classList.contains('on')")
            await pg.locator('#smPage').click(); await pg.wait_for_timeout(300)
            r['page'] = await pg.evaluate(TOP)
            r['spGo'] = await pg.evaluate("()=>$('#spGo').textContent")
            # 4) auf der Song-Seite: ⋯ zeigt „Song-Seite öffnen“ nicht
            await pg.locator('#spMenu').click(); await pg.wait_for_timeout(300)
            r['pageBtnOnPage'] = await pg.evaluate("()=>$('#smPage').classList.contains('hidden')")
            await pg.evaluate("()=>closeSheets()")
            # 5) Song-Seite -> Auswendig lernen geht weiter
            await pg.locator('#spGo').click(); await pg.wait_for_timeout(300)
            r['spGoTop'] = await pg.evaluate(TOP)
            await pg.evaluate("()=>{if(MEM.run)memStop();navStack=['home'];show('home');setTab('songs');renderHome()}")
            # 6) Demo -> wie bisher Song-Seite
            demo = await pg.locator('#songList .song').count()
            r['hasDemo'] = await pg.evaluate("()=>allItems().some(x=>x.type==='demo')")
            if r['hasDemo']:
                await pg.evaluate("()=>{const d=allItems().find(x=>x.type==='demo');openQuick(d)}"); await pg.wait_for_timeout(300)
                r['demo'] = await pg.evaluate(TOP)
                await pg.evaluate("()=>{navStack=['home'];show('home')}")
            # 7) Startseite: zuletzt geübt hat ⋯, Weiter-Karte -> Auswendig
            await pg.evaluate("()=>{ST.last={id:'fly_me'};setTab('start');renderHome()}")
            r['recentMenu'] = await pg.evaluate("()=>[...document.querySelectorAll('#recentList .song')].filter(d=>d.textContent.includes('Fly Me')).every(d=>!!d.querySelector('.menu'))")
            await pg.locator('#contBtn').click(); await pg.wait_for_timeout(300)
            r['cont'] = await pg.evaluate(TOP)
            await pg.evaluate("()=>{if(MEM.run)memStop();navStack=['home'];show('home')}")
            # 8) Song ohne Noten (kaputt) -> fällt auf Song-Seite zurück, kein Hängen
            await pg.evaluate("()=>{const b={id:'kaputt',type:'midi',title:'Kaputt',data:'AAAA'};LIB.push(b);openQuick(b)}"); await pg.wait_for_timeout(300)
            r['broken'] = await pg.evaluate(TOP)
            r['ver'] = await pg.evaluate("()=>$('#verTxt').textContent")
        except Exception as e:
            r['crash'] = str(e)[:400]
        await br.close()
    print(json.dumps(r, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    c = {'Song antippen öffnet direkt den Auswendig-Modus': t(lambda: r['tap']['top'] == 'mem' and r['tap']['stack'] == ['home', 'mem']),
         'Zurück führt zur Startseite (nicht zur Song-Seite)': t(lambda: r['back']['top'] == 'home'),
         '⋯ öffnet das Menü, nicht den Song': t(lambda: r['menuTop']['top'] == 'home' and r['pageBtn']),
         '„Song-Seite öffnen“ zeigt die Song-Seite': t(lambda: r['page']['top'] == 'songp'),
         'auf der Song-Seite kein „Song-Seite öffnen“ im Menü': t(lambda: r['pageBtnOnPage']),
         'Song-Seite: „Auswendig lernen“ geht weiter': t(lambda: r['spGoTop']['top'] == 'mem'),
         'Demo: wie bisher Song-Seite': t(lambda: not r['hasDemo'] or r['demo']['top'] == 'songp'),
         'Startseite: zuletzt geübte Songs haben ⋯': t(lambda: r['recentMenu']),
         'Weiter-Karte öffnet direkt den Auswendig-Modus': t(lambda: r['cont']['top'] == 'mem'),
         'Song, der nicht lädt: Song-Seite statt Hängen': t(lambda: r['broken']['top'] == 'songp'),
         'keine JS-Fehler': not errs and 'crash' not in r}
    bad = [k for k, v in c.items() if not v]
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(1 if bad else 0)
asyncio.run(main())
