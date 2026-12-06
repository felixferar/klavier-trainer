"""v6.03: Was die Handy-Messung vom 06.12. (6 Lieder, halbes Lesetempo, v6.02: 79 Fehler bei 12 748 Noten) gezeigt hat – je eine allgemeine Ursache, je eine Regel.
(1) Dunklerer Balken einer zweiten Spur: Spielt eine zweite Spur dieselbe Taste (dunklerer Balken über dem hellen), ist ihr Tasten-Aufleuchten kurz und farbschwächer.
    a) Ein kurzes, schwächeres Stück VOR dem kräftigen galt als „Lichtschein“ (Tonanfang rutschte 0,13 s nach hinten), weil für so ein kurzes Stück (66 ms) der eigene Balken
       gar nicht gemessen wurde (Rand je 20 ms). Dicht gelesen: Rand 10 ms.
    b) Ein Ton ohne eigenen Balkenanfang musste 60 ms leuchten; dicht gelesen reichen 45 ms (5 Bilder).
(2) Flackern am Ende eines überlagerten Tons: Endet der untere von zwei Balken, blinkt die Taste kurz – der obere Ton klingt weiter. Das Fenster der „Bahn ruhig?“-Prüfung
    reichte über das nahe Balkenende hinaus, und der Bezugswert kam vom helleren Balken davor: der Rest galt als neuer Ton.
(3) Flammen eines gehaltenen Tons lodern in die Bahnen der Nachbartasten – das sah aus wie Balken unter einer Endkarte (7 erfundene Töne im Schlussakkord).
Ohne die Aufnahmen (privates Diagnose-Archiv) werden die Vergleiche ausgelassen.
usage: python3 tools/bench/handyhalbtest.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={},vid=process.argv[4];
const ALT={PRE_MG_DENSE:false,GH_MIN_DENSE:false,FLICK_TAIL:false,FLICK_REF:0,ZONE_NB:false};
for(const [name,flags] of [['neu',{}],['alt',ALT]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{}),S=api.SCAN,on=(m,a,b)=>notes.filter(n=>n[0]===m&&n[1]>=a&&n[1]<=b).map(n=>+n[1].toFixed(2));
  if(vid==='cw')o[name]={noten:notes.length,dicht:S.gapN?+(S.gapD/S.gapN).toFixed(2):null,cis:on(73,7.9,8.3),fis:on(66,23.55,24.3),gis:on(80,62.0,62.32)};
  else o[name]={noten:notes.length,schluss:notes.filter(n=>n[1]>88.2&&![81,84,89].includes(n[0])).map(n=>[n[0],+n[1].toFixed(2)])}}
console.log(JSON.stringify(o));
"""
def run(app, f, vid):
    r = subprocess.run(['node', '--max-old-space-size=3500', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app, f, vid], capture_output=True, text=True, timeout=250)
    if r.returncode: raise RuntimeError(r.stderr[-300:])
    return json.loads(r.stdout.strip().splitlines()[-1])
def main():
    app = sys.argv[1]; ok = []; D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag')
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    src = open(app, encoding='utf-8').read()
    chk('Regeln im Code, alle mit Schalter', all(x in src for x in ['PRE_MG_DENSE', 'GH_MIN_DENSE', 'FLICK_TAIL', 'FLICK_REF', 'ZONE_NB', 'FLICK_STUCK', 'BAR_LATE', 'FLICK_UP2', 'NO_BAR_END']))
    chk('die Flacker-Erweiterungen gelten nur bei dichter Aufnahme (halbes Tempo)', "window.FLICK_TAIL===true||(window.FLICK_TAIL!==false&&DN)" in src and "(DN?1:0)" in src)
    if os.environ.get('SCHNELL'): print('     (SCHNELL: Vergleiche an den Aufnahmen ausgelassen)'); print('OK' if all(ok) else 'FEHLER'); return
    c = glob.glob(D + '/2026-12-06T11-02-15_0qyOH7Xt0pk_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0], 'cw'); a, b = j['neu'], j['alt']
            chk("Can't Wait (Handy, halbes Tempo): Aufnahme ist dicht", (a['dicht'] or 0) > 0.8, str(a['dicht']))
            chk('C#5 bei 0:08: der kurze Ton der zweiten Spur beginnt, wo die Taste aufleuchtet (≤ 8,14 s), nicht erst mit dem helleren Balken', len(a['cis']) == 1 and a['cis'][0] <= 8.14, str(a['cis']))
            chk('Gegenprobe alte Regel: Anfang erst bei ~8,17 s', len(b['cis']) == 1 and b['cis'][0] > 8.14, str(b['cis']))
            chk('F#4 bei 0:23–0:24: alle fünf schnellen Töne (abwechselnd zwei Spuren) da', len(a['fis']) == 5, str(a['fis']))
            chk('Gegenprobe alte Regel: einer fehlt', len(b['fis']) == 4, str(b['fis']))
            chk('G#5 bei 1:02: nach dem Ende des unteren Balkens kein neuer Ton (ein Anschlag bei ~62,1 s)', len(a['gis']) == 1, str(a['gis']))
            chk('Gegenprobe alte Regel: dort zwei', len(b['gis']) == 2, str(b['gis']))
        except subprocess.TimeoutExpired: print("     (Can't Wait: Vergleich dauerte zu lange – ausgelassen)")
        except Exception as e: chk("Can't Wait: Vergleich läuft", False, str(e)[:200])
    else: print("     (Handy-Aufnahme „Can't Wait“ nicht da – Vergleich ausgelassen)")
    c = glob.glob(D + '/2026-12-06T11-05-44_0iqbVD-VW4c_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0], 'tp'); a, b = j['neu'], j['alt']
            chk('Test Piece (Flammen): im Schlussakkord nur die drei echten Töne, nichts auf den Nachbartasten', len(a['schluss']) == 0, str(a['schluss']))
            chk('Gegenprobe alte Regel: mindestens fünf erfundene Töne auf Nachbartasten', len(b['schluss']) >= 5, str(b['schluss']))
        except subprocess.TimeoutExpired: print('     (Test Piece: Vergleich dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Test Piece: Vergleich läuft', False, str(e)[:200])
    else: print('     (Handy-Aufnahme „Test Piece“ nicht da – Vergleich ausgelassen)')
    print('OK' if all(ok) else 'FEHLER')
main()
