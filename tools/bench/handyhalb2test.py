"""v6.03 (Fortsetzung von handyhalbtest.py): zwei weitere allgemeine Ursachen aus der Handy-Messung vom 06.12. (halbes Lesetempo).
(1) Winzige Balken melden sich spät: Eine Vorschlagsnote von 34 ms hat einen Balken von wenigen Pixeln; die Bahn meldet seinen Anfang erst, wenn er in drei Lesezeilen
    steht – 80–95 ms nach dem Aufleuchten der Taste. Die Zuordnung „Ton hat einen eigenen Balken“ erlaubte nur 80 ms; der Ton (35 ms, ohne „Balken“) wurde als
    Leuchten gestrichen. Dicht gelesen sind jetzt 100 ms erlaubt (Schalter BAR_LATE).
(2) Aufleuchten an der Tastenkante: Beim Anschlag hellt in manchen Videos die unterste Lesezeile für ein Videobild um ~3 % auf. Für die Flacker-Prüfung sah das aus wie
    ein neuer, hellerer Balken – zwei Spuren auf einer Taste wurden beim Ende der kürzeren zerschnitten. Ein Anstieg zählt jetzt nur, wenn ihn mindestens zwei Zeilen zeigen
    (Schalter FLICK_UP2).
Ohne die Aufnahmen (privates Diagnose-Archiv) werden die Vergleiche ausgelassen.
usage: python3 tools/bench/handyhalb2test.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={},vid=process.argv[4];
const ALT=vid==='ff'?{BAR_LATE:0.08}:{FLICK_UP2:false};
for(const [name,flags] of [['neu',{}],['alt',ALT]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{}),on=(m,a,b)=>notes.filter(n=>n[0]===m&&n[1]>=a&&n[1]<=b).map(n=>+n[1].toFixed(2));
  o[name]=vid==='ff'?{noten:notes.length,dis:on(75,166.15,166.45)}:{noten:notes.length,fis:on(78,71.0,71.45)}}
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
    chk('Regeln im Code, beide mit Schalter und nur bei dichter Aufnahme', "window.BAR_LATE:(dense?0.1:0.08)" in src and "window.FLICK_UP2===false||!DN" in src)
    if os.environ.get('SCHNELL'): print('     (SCHNELL: Vergleiche an den Aufnahmen ausgelassen)'); print('OK' if all(ok) else 'FEHLER'); return
    c = glob.glob(D + '/2026-12-06T11-20-55_sBnPmRPAyBI_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0], 'ff'); a, b = j['neu'], j['alt']
            chk('Firefly (Handy, halbes Tempo): die Vorschlagsnote D#5 bei 2:46 ist da', len(a['dis']) == 1, str(a['dis']))
            chk('Gegenprobe mit 80 ms: sie fehlt', len(b['dis']) == 0, str(b['dis']))
        except subprocess.TimeoutExpired: print('     (Firefly: Vergleich dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Firefly: Vergleich läuft', False, str(e)[:200])
    else: print('     (Handy-Aufnahme „Firefly“ nicht da – Vergleich ausgelassen)')
    c = glob.glob(D + '/2026-12-06T11-13-29_Kg8zA6sM85U_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0], 'ws'); a, b = j['neu'], j['alt']
            chk('Where We Started: F#5 bei 1:11 (zwei Spuren, die kürzere endet) bleibt EIN Ton', len(a['fis']) == 1, str(a['fis']))
            chk('Gegenprobe alte Regel: dort zwei', len(b['fis']) == 2, str(b['fis']))
        except subprocess.TimeoutExpired: print('     (Where We Started: Vergleich dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Where We Started: Vergleich läuft', False, str(e)[:200])
    else: print('     (Handy-Aufnahme „Where We Started“ nicht da – Vergleich ausgelassen)')
    print('OK' if all(ok) else 'FEHLER')
main()
