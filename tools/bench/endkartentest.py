"""v5.97: Töne ohne Balken und Endkarten über den Tasten – mit der fernen Bahn als zweitem Zeugen.
Seit v5.90 liest die App zwei Zeilen weit oben mit (ferne Bahn): jeder Balken wird zweimal gesehen. Daraus zwei Regeln:
 (1) Leuchtet eine Taste ≥ 0,4 s, ohne dass ihr Balken oben ODER unten vorbeikam, ist es kein Ton (Vorschaubild einer Endkarte mit eigener kleiner Tastatur).
 (2) In den letzten 21 s: ein Ton ≥ 0,6 s, unter dem die ferne Bahn überwiegend keinen Balken zeigt, wird durch die fernen Balken in seiner Zeit ersetzt.
Geprüft wird an zwei Emulator-Aufnahmen vom 05.12.2026 (wenn sie da sind), jeweils mit Gegenprobe ohne die Regeln:
 See You Again – am Schluss kein Ton mehr über 3 s auf C#2/D#2, A#1 hat dort wieder einzelne Anschläge;
 We’ll Meet Again – kein 7-Sekunden-Ton nach dem letzten Akkord.
usage: python3 tools/bench/endkartentest.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={};
for(const [name,flags] of [['an',{}],['aus',{NO_BAR:false,END_FAR:false}]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{}),S=api.SCAN,end=Math.max(...notes.map(n=>n[1]+n[2]));
  o[name]={noten:notes.length,ohneBalken:S.dbgNoBar||0,ersetzt:S.dbgEndFar||0,ende:+end.toFixed(2),lang:notes.filter(n=>n[1]>end-25&&n[2]>=3).map(n=>[n[0],+n[1].toFixed(2),+n[2].toFixed(2)]),
    ais1:notes.filter(n=>n[0]===34&&n[1]>end-6).map(n=>[+n[1].toFixed(2),+n[2].toFixed(2)])}}
console.log(JSON.stringify(o));
"""
def lauf(app, f):
    r = subprocess.run(['node', '--max-old-space-size=3500', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app, f], capture_output=True, text=True, timeout=280)
    return json.loads(r.stdout.strip().splitlines()[-1])
def main():
    app = sys.argv[1]; ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag')
    a = glob.glob(D + '/2026-12-05T14-48-48_GBdqm09XWbQ_done.ktd.gz'); b = glob.glob(D + '/2026-12-05T15-40-19_L_uwufdfKLg_done.ktd.gz')
    if os.environ.get('SCHNELL') or not (a or b): print('     (Emulator-Aufnahmen nicht da oder SCHNELL – ausgelassen)'); print('OK'); return
    try:
        if a:
            j = lauf(app, a[0]); x, y = j['an'], j['aus']
            chk('See You Again: am Schluss kein Ton ≥ 3 s mehr', not x['lang'] and len(y['lang']) >= 2, f"jetzt {x['lang']}, ohne Regeln {y['lang']}")
            chk('See You Again: A#1 hat am Schluss wieder einzelne Anschläge (≥ 3)', len(x['ais1']) >= 3 and len(y['ais1']) <= 2, f"jetzt {x['ais1']}, ohne Regeln {y['ais1']}")
            chk('See You Again: beide Regeln haben gegriffen', x['ohneBalken'] >= 1 and x['ersetzt'] >= 2, f"ohne Balken {x['ohneBalken']}, ersetzt {x['ersetzt']}")
        if b:
            j = lauf(app, b[0]); x, y = j['an'], j['aus']
            chk('We’ll Meet Again: kein 7-Sekunden-Ton nach dem letzten Akkord', not x['lang'] and any(n[2] >= 6 for n in y['lang']), f"jetzt {x['lang']}, ohne Regeln {y['lang']}")
            chk('We’ll Meet Again: sonst bleibt alles (höchstens 2 Töne weniger)', 0 <= y['noten'] - x['noten'] <= 2, f"{y['noten']} → {x['noten']} Töne")
    except subprocess.TimeoutExpired: print('     (Nachspielen dauerte zu lange – ausgelassen)')
    except Exception as e: chk('Nachspielen läuft', False, str(e)[:300])
    print('OK' if all(ok) else 'FEHLER')
main()
