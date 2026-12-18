"""v6.07: Songs-Liste als Regale (wie Bookie, Felix 04.12./09.12.2026): Am Lernen · Neu · Sitzt.
Prüft Einteilung, Reihenfolge (zuletzt geübt zuerst), Fortschritt, kurze Titel ohne Video-Anhängsel, Suche, Wischen und ⋯.
usage: python3 tools/bench/regaltest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
S = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
PRE = r"""()=>{localStorage.clear();save('kt_onb',1);return 1}"""
JS = r"""(S)=>{window.toast=()=>{};const mk=(id,title,key)=>({id,type:'midi',title,artist:'x',data:b64FromBuf(writeMidi(S[key].map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}))))});
 LIB=[mk('fly','Fly Me to the Moon','fly_me'),mk('elise','Für Elise','fuer_elise'),mk('rush','Rush E – Advanced Piano Tutorial (Synthesia)','fly_me'),mk('sing','Sing (Piano Tutorial)','fly_me'),mk('wish','We Wish You a Merry Christmas – Easy Piano','fuer_elise')];save('kt_lib',LIB);
 const now=Date.now(),D=864e5;MEMS={fly:{zl:{st:[4,4,4,4,4,4,3,1],bd:{},song:0}},rush:{zl:{st:[4,4,2,1,0,0,0,0,0,0],bd:{},song:0}},elise:{zl:{st:[4,4,4,4],bd:{},song:3}}};memSaveAll();
 for(const [id,ago] of [['fly',D],['rush',0.1*D],['elise',6*D]])songStat(id).last=now-ago;
 navStack=['home'];show('home');setTab('songs');$('#q').value='';renderHome();const o={};
 const read=()=>{const out=[];let cur=null;for(const el of $('#songList').querySelectorAll('.shelfH,.song')){if(el.classList.contains('shelfH'))out.push(cur={h:el.firstChild.textContent.trim(),n:+el.querySelector('span').textContent,s:[]});else cur.s.push({t:el.querySelector('.ttl').textContent,big:el.classList.contains('big'),segs:el.querySelectorAll('.prog i').length,done:el.querySelectorAll('.prog i.d').length,sub:el.querySelector('.sub2').textContent,menu:!!el.querySelector('.menu'),swipe:!!el.closest('.swW')})}return out};
 o.all=read();o.filt=$('#filt').classList.contains('hidden');
 $('#q').value='rush';renderHome();o.q=read();$('#q').value='zzz';renderHome();o.none=$('#songList').textContent;$('#q').value='';renderHome();
 o.keep=LIB.find(x=>x.id==='rush').title;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 412, 'height': 915}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(1500); await pg.evaluate(PRE)
        await pg.reload(); await pg.wait_for_timeout(2500)
        try: r = await pg.evaluate(JS, S)
        except Exception as e: r = {'crash': str(e)[:300]}
        await br.close()
    print(json.dumps(r, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    A = {x['h']: x for x in r.get('all', [])}
    c = {'Regale in der Reihenfolge Lerne ich gerade · Will ich lernen · Kann ich schon (v6.24), Filter-Leiste weg': t(lambda: [x['h'] for x in r['all']] == ['Lerne ich gerade', 'Will ich lernen', 'Kann ich schon'] and r['filt']),
         'Am Lernen: zuletzt geübt zuerst (Rush E heute, dann Fly Me)': t(lambda: [x['t'] for x in A['Lerne ich gerade']['s']] == ['Rush E', 'Fly Me to the Moon']),
         'Am Lernen: Karte mit Fortschritt je Zeile (Fly Me 6 von 8)': t(lambda: A['Lerne ich gerade']['s'][1]['big'] and A['Lerne ich gerade']['s'][1]['segs'] == 8 and A['Lerne ich gerade']['s'][1]['done'] == 6 and '6 von 8' in A['Lerne ich gerade']['s'][1]['sub']),
         'Neu: Sing, We Wish, Demo zuletzt': t(lambda: [x['t'] for x in A['Will ich lernen']['s']] == ['Sing', 'We Wish You a Merry Christmas', 'Ode an die Freude']),
         'Sitzt: Für Elise mit Stern': t(lambda: A['Kann ich schon']['s'][0]['t'] == 'Für Elise' and '⭐' in A['Kann ich schon']['s'][0]['sub']),
         'Zahl am Regal stimmt': t(lambda: all(x['n'] == len(x['s']) for x in r['all'])),
         'Titel ohne Video-Anhängsel, gespeicherter Name bleibt': t(lambda: r['keep'] == 'Rush E – Advanced Piano Tutorial (Synthesia)'),
         'Wischen und ⋯ an jedem Song außer Demo': t(lambda: all(s['menu'] == s['swipe'] == (s['t'] != 'Ode an die Freude') for x in r['all'] for s in x['s'])),
         'Suche „rush“: nur Rush E, nur sein Regal': t(lambda: len(r['q']) == 1 and [x['t'] for x in r['q'][0]['s']] == ['Rush E']),
         'Suche ohne Treffer: Hinweis': t(lambda: 'Keine Songs gefunden' in r['none']),
         'keine JS-Fehler': not errs and 'crash' not in r}
    bad = [k for k, v in c.items() if not v]
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(1 if bad else 0)
asyncio.run(main())
