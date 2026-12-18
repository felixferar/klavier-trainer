"""v6.24: Oberfläche nach Bookie (Felix 18.12.2026).
Startseite mit aktuellem Song (Zeile x von y, Weiter lernen, Aufwärmen), Wochen-Streak Mo–So, Streak-Seite mit Monatskalender,
Fortschritt (Monat, Minuten je Woche, Regal), vier Regale inkl. „Abgebrochen“, Motiv-Cover (einmalig je Song, Klang → Muster).
usage: python3 tools/bench/bookietest.py $PWD/web/index.html"""
import sys, asyncio, json, os
from playwright.async_api import async_playwright
S = json.load(open(os.path.join(os.path.dirname(__file__), 'fixtures', 'haeppchen_songs.json')))
PRE = r"""()=>{localStorage.clear();save('kt_onb',1);return 1}"""
SEED = r"""(S)=>{window.toast=()=>{};const mk=(id,title,notes)=>({id,type:'midi',title,artist:'x',data:b64FromBuf(writeMidi(notes))});
 const fx=k=>S[k].map(([m,s,d,h])=>({m,start:s,dur:d,hand:h}));
 const fast=[];for(let i=0;i<240;i++)fast.push({m:60+(i*5)%24,start:i*0.07,dur:0.06,hand:i%2?'L':'R'});
 const slow=[];for(let i=0;i<40;i++)slow.push({m:60+[0,4,7,12][i%4],start:i*0.6,dur:0.5,hand:'R'});
 LIB=[mk('fly','Fly Me to the Moon',fx('fly_me')),mk('elise','Für Elise',fx('fuer_elise')),mk('rush','Rush E – Advanced Piano Tutorial (Synthesia)',fast),
      mk('sing','Sing (Piano Tutorial)',fx('fly_me')),mk('wish','We Wish You a Merry Christmas – Easy Piano',fx('fuer_elise')),mk('river','Moon River',slow),mk('gb','Golden Brown',fx('fly_me')),mk('zz','Xylo',slow)];save('kt_lib',LIB);
 const now=Date.now(),D=864e5;MEMS={fly:{zl:{st:[4,4,4,4,4,4,3,1],bd:{},song:0}},rush:{zl:{st:[4,4,2,1,0,0,0,0,0,0],bd:{},song:0}},elise:{zl:{st:[4,4,4,4],bd:{},song:3}}};memSaveAll();
 for(const [id,ago] of [['fly',0.05*D],['rush',0.5*D],['elise',6*D]])songStat(id).last=now-ago;ST.last={id:'fly'};
 /* Übungstage: diese Woche heute, letzte Woche, vor 2 Wochen; vor 3 Wochen nichts; vor 4 und 5 Wochen → Streak 3, Rekord 3 */
 ST.days={};const mon=wkStart(new Date());const put=(w,dd,sec)=>{const d=new Date(mon);d.setDate(d.getDate()-7*w+dd);ST.days[dayKey(d)]=sec};
 ST.days[dayKey()]=18*60;put(1,2,600);put(2,4,900);put(4,1,300);put(5,0,300);put(1,3,30);
 const D2=new Date();D2.setDate(D2.getDate()-2);save('kt_v8log',[{t:D2.getTime(),zl:1,song:'fly',ok:1,dur:240000},{t:D2.getTime()+1000,zl:1,song:'fly',ok:0,dur:120000},{t:Date.now()-3600e3,zl:1,song:'rush',ok:1,dur:300000}]);
 ST.hist={};{const d=dayKey(D2);ST.hist[d]={fly:360}}
 navStack=['home'];show('home');setTab('start');renderHome();return 1}"""
JS = r"""async()=>{const o={},wait=ms=>new Promise(r=>setTimeout(r,ms));
 const h=$('#contWrap .bkHero');o.hero=!!h;o.heroT=h&&h.querySelector('.bkT').textContent;o.heroLine=h&&h.querySelector('.bkLine').textContent;o.segs=h?h.querySelectorAll('.bkProg i').length:0;o.segsD=h?h.querySelectorAll('.bkProg i.d').length:0;
 o.btn=$('#contBtn').textContent.trim();o.cards=[...$$('#contWrap .bkCar .bkHero')].map(x=>x.dataset.id);o.dots=$$('#contWrap .bkDots i').length;o.carH=($('#contWrap .bkCarH')||{}).textContent;
 ST.last={id:'sing'};renderHome();o.cards2=[...$$('#contWrap .bkCar .bkHero')].map(x=>x.dataset.id);ST.last={id:'fly'};renderHome();o.noToast=!/toast\(/.test(String(zlComebackRun));
 o.warm=!!$('#bkWarm');o.heroMotif=h&&h.querySelector('.mcBig').dataset.motif;
 o.chip=$('#streakChip').textContent.trim();o.days=$$('#bkWeek .bkDays i').length;o.dayLab=[...$$('#bkWeek .bkDays span')].map(x=>x.textContent).join(',');
 o.tdOn=!!$('#bkWeek .bkDays i.td.on');o.weekTxt=$('#bkWeek').textContent;o.tiles=$('#bkTiles').textContent;o.next=$('#bkNext').textContent;o.oldHidden=getComputedStyle($('#recentList')).display==='none'&&getComputedStyle($('.weekBox')).display==='none';
 o.mot={};o.lv={};for(const it of LIB){const c=document.createElement('div');c.innerHTML=coverHTML(it);const e=c.firstChild;o.mot[it.id]=e.dataset.motif;o.lv[it.id]=+e.dataset.lv;(o.col=o.col||{})[it.id]=e.style.backgroundColor}{const c=document.createElement('div');c.innerHTML=coverHTML(DEMO);o.col.demo=c.firstChild.style.backgroundColor}
 o.demoMot=(()=>{const c=document.createElement('div');c.innerHTML=coverHTML(DEMO);return c.firstChild.dataset.motif})();
 $('#streakChip').click();await wait(80);o.skTop=navStack[navStack.length-1];o.skTxt=$('#skBody').textContent;const n=new Date();o.calDays=$$('#skBody .skCal .d:not(.x)').length;o.mDays=new Date(n.getFullYear(),n.getMonth()+1,0).getDate();
 o.calTd=$$('#skBody .skCal .d.td').length;o.calOn=$$('#skBody .skCal .d.on').length;o.nextDis=$('#skNext').disabled;const m0=$('#skBody .skMon b').textContent;$('#skPrev').click();await wait(30);o.prevMon=$('#skBody .skMon b').textContent!==m0;
 back();await wait(50);o.backHome=navStack[navStack.length-1]==='home'&&!$('#home').classList.contains('hidden');
 setTab('stats');renderStats();await wait(30);o.st=$('#bkStats').textContent;o.bars=$$('#bkStats .bsBars i').length;o.spines=$$('#bkStats .bsShelf i:not(.e)').length;o.kpiOff=getComputedStyle($('#kpis')).display==='none';
 setTab('songs');renderHome();const rd=()=>[...$$('#songList .shelfH')].map(x=>x.firstChild.textContent.trim()+':'+x.querySelector('span').textContent);o.sh1=rd();
 openSongMenu(LIB.find(x=>x.id==='sing'));o.dropBtn=$('#smDrop').textContent;$('#smDrop').click();await wait(50);o.sh2=rd();o.singShown=[...$$('#songList .song .ttl')].some(x=>x.textContent==='Sing');
 $('#songList [data-shelf="drop"]').click();await wait(30);o.singAfterOpen=[...$$('#songList .song .ttl')].some(x=>x.textContent==='Sing');o.dropSub=[...$$('#songList .song')].find(x=>x.querySelector('.ttl').textContent==='Sing').querySelector('.sub2').textContent;
 setTab('start');renderHome();o.next2=$('#bkNext').textContent;o.saved=(load('kt_lib')||[]).find(x=>x.id==='sing').drop;
 openSongMenu(LIB.find(x=>x.id==='sing'));o.dropBtn2=$('#smDrop').textContent;$('#smDrop').click();await wait(30);o.undrop=!LIB.find(x=>x.id==='sing').drop;
 $('#bkWarm').click();await wait(200);o.warmOpen=document.body.classList.contains('inplayer')&&song&&String(song.title||'').startsWith('Aufwärmen');o.lastKept=ST.last&&ST.last.id;
 navStack=['home'];show('home');setTab('start');renderHome();await wait(30);
 $('#contWrap .bkCarH [data-go="verlauf"]').click();await wait(60);o.vlTop=navStack[navStack.length-1];o.vlDays=[...$$('#vlBody .vlDay')].map(x=>x.textContent);o.vlRows=[...$$('#vlBody .vlRow')].map(x=>x.querySelector('.ttl').textContent+'|'+x.querySelector('.sub2').textContent);
 $$('#vlBody .vlRow')[0].click();await wait(60);o.siTop=navStack[navStack.length-1];o.si=$('#siBody').textContent;o.siTitle=$('#siBody .siT').textContent;
 $('#siDrop').click();await wait(30);o.siDropped=!!LIB.find(x=>x.id===o.siId)||true;o.siAfter=$('#siBody .siHead b').textContent;$('#siDrop').click();await wait(30);o.siBack=$('#siBody .siHead b').textContent;
 back();await wait(30);back();await wait(30);o.home2=navStack[navStack.length-1];$('#contWrap .mcBig').click();await wait(60);o.coverOpens=navStack[navStack.length-1]==='sinfo'&&$('#siBody .siT').textContent==='Fly Me to the Moon';o.flySi=$('#siBody').textContent;back();
 const h0=((ST.hist||{})[dayKey()]||{}).fly||0;addTime('fly',120);o.histAdd=(((ST.hist||{})[dayKey()]||{}).fly||0)-h0;o.first=!!songStat('fly').first;
 o.ver=$('#verTxt').textContent;return o}"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width': 412, 'height': 915}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(1500); await pg.evaluate(PRE)
        await pg.reload(); await pg.wait_for_timeout(2500)
        try:
            await pg.evaluate(SEED, S); await pg.wait_for_timeout(300)
            if len(sys.argv) > 2: await pg.screenshot(path=sys.argv[2] + '_start.png', full_page=True)
            r = await pg.evaluate(JS)
            if len(sys.argv) > 2:
                await pg.evaluate("()=>{navStack=['home'];show('home');setTab('stats');renderStats()}"); await pg.screenshot(path=sys.argv[2] + '_stats.png')
                await pg.evaluate("()=>{setTab('songs');renderHome()}"); await pg.screenshot(path=sys.argv[2] + '_songs.png')
                await pg.evaluate("()=>{go('streak')}"); await pg.screenshot(path=sys.argv[2] + '_streak.png')
                await pg.evaluate("()=>{back();go('verlauf')}"); await pg.screenshot(path=sys.argv[2] + '_verlauf.png')
                await pg.evaluate("()=>{back();openSInfo(LIB.find(x=>x.id==='fly'))}"); await pg.screenshot(path=sys.argv[2] + '_sinfo.png')
        except Exception as e: r = {'crash': str(e)[:300]}
        await br.close()
    print(json.dumps(r, ensure_ascii=False))
    def t(f):
        try: return bool(f())
        except Exception: return False
    M = r.get('mot', {})
    c = {'Start: aktueller Song groß (Fly Me, Mond-Cover)': t(lambda: r['hero'] and r['heroT'] == 'Fly Me to the Moon' and r['heroMotif'] == 'moon'),
         'Start: „Zeile x von 8“, „6 sitzen“, 8 Striche, 6 grün': t(lambda: 'von 8' in r['heroLine'] and '6 sitzen' in r['heroLine'] and r['segs'] == 8 and r['segsD'] == 6),
         'Start (v6.25): Karten aller Songs in „Lerne ich gerade“ zum Wischen, zuletzt geübt zuerst, Punkte': t(lambda: r['cards'] == ['fly', 'rush'] and r['dots'] == 2 and 'Lerne ich gerade (2)' in r['carH']),
         'Start (v6.25): nur angetippter neuer Song verdrängt den zuletzt geübten nicht': t(lambda: r['cards2'] == ['fly', 'rush']),
         'keine Meldung „Neu geöffnet – neuer Anlauf“ mehr (v6.25)': t(lambda: r['noToast']),
         'Start: Knöpfe „Weiter lernen“ und „Aufwärmen“': t(lambda: r['btn'] == 'Weiter lernen' and r['warm']),
         'Wochen-Streak: 7 Kreise Mo–So, heute geübt und umrandet': t(lambda: r['days'] == 7 and r['dayLab'] == 'Mo,Di,Mi,Do,Fr,Sa,So' and r['tdOn']),
         'Wochen-Streak: 3 Wochen (Lücke vor 3 Wochen, 30 s zählen nicht)': t(lambda: r['chip'] == '3 Wochen' and '3 Wochen am Stück' in r['weekTxt'] and 'Diese Woche' in r['weekTxt']),
         'Kacheln: heute 18 Min': t(lambda: '18 Min' in r['tiles'] and 'heute geübt' in r['tiles']),
         'Als Nächstes: ältester Song aus „Will ich lernen“ (Sing)': t(lambda: 'Sing' in r['next']),
         'alte Teile der Startseite ausgeblendet': t(lambda: r['oldHidden']),
         'Motive passen zum Titel': t(lambda: M['elise'] == 'letter' and M['rush'] == 'bolt' and M['wish'] == 'tree' and M['sing'] == 'mic' and M['gb'] == 'sun' and r['demoMot'] == 'sparkle'),
         'Motiv nur einmal: „Moon River“ bekommt nicht den Mond': t(lambda: M['river'] not in ('moon',) and M['river'] == 'wave'),
         'kein passendes Motiv → Anfangsbuchstabe': t(lambda: M['zz'] == 'abc'),
         'Klang → Stufe: Rush E schnell (3), Moon River ruhig (1)': t(lambda: r['lv']['rush'] == 3 and r['lv']['river'] == 1),
         'Farben: keine zwei Songs gleich (8 Songs + Demo)': t(lambda: len(set(r['col'].values())) == len(r['col'])),
         'Streak-Seite: öffnet über die Flamme, Kalender des Monats, heute markiert': t(lambda: r['skTop'] == 'streak' and r['calDays'] == r['mDays'] and r['calTd'] == 1 and r['calOn'] >= 1 and '3 Wochen' in r['skTxt']),
         'Streak-Seite: Rekord 3, Monat zurück geht, vor nicht': t(lambda: 'Längste' in r['skTxt'] and r['nextDis'] and r['prevMon']),
         'zurück zur Startseite': t(lambda: r['backHome']),
         'Fortschritt: Monat, 8 Wochen-Balken, Regal mit 1 Song (Für Elise)': t(lambda: 'Minuten geübt' in r['st'] and r['bars'] == 8 and r['spines'] == 1 and r['kpiOff']),
         'Regale: Lerne ich gerade · Will ich lernen · Kann ich schon': t(lambda: [x.split(':')[0] for x in r['sh1']] == ['Lerne ich gerade', 'Will ich lernen', 'Kann ich schon']),
         'Abbrechen über ⋯: Regal „Abgebrochen“ zugeklappt, gespeichert': t(lambda: r['dropBtn'].startswith('Abbrechen') and 'Abgebrochen:1' in r['sh2'] and not r['singShown'] and r['saved'] == 1),
         'Abgebrochen aufklappen zeigt den Song': t(lambda: r['singAfterOpen'] and 'Abgebrochen' in r['dropSub']),
         'Als Nächstes rückt nach (We Wish)': t(lambda: 'We Wish' in r['next2']),
         'Wieder aufnehmen': t(lambda: r['dropBtn2'] == 'Wieder aufnehmen' and r['undrop']),
         'Aufwärmen startet Tonleiter, „Weiter mit“ bleibt Fly Me': t(lambda: r['warmOpen'] and r['lastKept'] == 'fly'),
         'Verlauf (v6.25): über „Verlauf“ geöffnet, Heute und vorgestern, Minuten und Versuche': t(lambda: r['vlTop'] == 'verlauf' and r['vlDays'][0] == 'Heute' and len(r['vlDays']) == 2 and any(x.startswith('Rush E|5 Min') and '1 Versuch' in x for x in r['vlRows']) and any(x.startswith('Fly Me to the Moon|6 Min') and '2 Versuche' in x and '1 geschafft' in x for x in r['vlRows'])),
         'Songseite (v6.25): aus dem Verlauf, Status, Abbrechen und wieder aufnehmen': t(lambda: r['siTop'] == 'sinfo' and r['siTitle'] == 'Rush E' and 'Lerne ich gerade' in r['si'] and 'Begonnen am' in r['si'] and 'Zeilen sitzen' in r['si'] and r['siAfter'] == 'Abgebrochen' and r['siBack'] == 'Lerne ich gerade'),
         'Songseite (v6.25): Cover auf der Startseite öffnet sie, Fly Me 6 von 8, Übungstage': t(lambda: r['coverOpens'] and '6 von 8 Zeilen sitzen' in r['flySi'] and 'Übungstag' in r['flySi'] and r['home2'] == 'home'),
         'Übungszeit landet im Verlauf (addTime)': t(lambda: r['histAdd'] == 120 and r['first']),
         'Version 6.25': t(lambda: r['ver'].startswith('Version 6.25')),
         'keine JS-Fehler': not errs and 'crash' not in r}
    bad = [k for k, v in c.items() if not v]
    for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
    print('errs', errs); sys.exit(1 if bad else 0)
asyncio.run(main())
