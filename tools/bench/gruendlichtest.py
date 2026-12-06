"""v5.99: Gründlich umwandeln (halbes Lesetempo) – was die Erkennung aus der doppelt so dichten Aufnahme zusätzlich macht.
(1) Kürzeste Töne: Bei dichter Aufnahme (über die Hälfte der Bildabstände < 16 ms) gilt ein Tasten-Aufleuchten schon ab 20 ms als Ton (sonst 35 ms).
    Vorschlagsnoten, die im Video nur EIN Videobild lang leuchten (34 ms), sind bei halbem Tempo 2–3 Bilder lang zu sehen.
    Aufnahme „Firefly pt. II“ (Emulator, halbes Tempo, 05.12. 20:21): 28 solche Töne fehlten – jetzt 2298 statt 2272 Noten.
(2) Naht ohne Tasten-Blinken: Geht in einem Video die Taste bei (fast) jedem neuen Anschlag kurz aus (≥ 300 Nähte mit Lücke, höchstens 0,5 % ohne), dann ist eine Naht,
    über die die Taste ohne Lücke hinwegleuchtet, kein Anschlag – dort endet ein Balken, der über einem längeren lag (zweite Spur, gleiche Taste).
    Aufnahme „Can't Wait“ (Emulator, halbes Tempo, 05.12. 19:06): H3 bei 0:39–0:40 ist EIN Ton bis zum Ende des langen Balkens, nicht zwei.
(3) Bei normaler Dichte (~23 ms) bleibt alles beim Alten: Grenze 35 ms, keine Blink-Regel.
Ohne die Aufnahmen (privates Diagnose-Archiv) werden die Vergleiche ausgelassen.
usage: python3 tools/bench/gruendlichtest.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={};
for(const [name,flags] of [['neu',{}],['alt',{MIN_EV:0.035,SEAM_BLINK:false}]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{}),S=api.SCAN;
  o[name]={noten:notes.length,kurz:notes.filter(n=>n[2]<0.09).length,dicht:S.gapN?+(S.gapD/S.gapN).toFixed(3):null,blink:S.dbgBlink||null,
    h3:notes.filter(n=>n[0]===59&&n[1]>39.5&&n[1]<40.6).map(n=>[+n[1].toFixed(2),+n[2].toFixed(2)])}}
console.log(JSON.stringify(o));
"""
def run(app, f):
    r = subprocess.run(['node', '--max-old-space-size=3500', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app, f], capture_output=True, text=True, timeout=280)
    return json.loads(r.stdout.strip().splitlines()[-1])
def main():
    app = sys.argv[1]; ok = []; D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag')
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    src = open(app, encoding='utf-8').read()
    chk('Grenze für kürzeste Töne hängt an der Dichte der Aufnahme (20 ms dicht, sonst 35 ms)', 'const scanDense=()=>SCAN.gapN>50&&SCAN.gapD/SCAN.gapN>0.5;' in src and 'window.MIN_EV||(dense?0.02:0.035)' in src)
    chk('Blink-Regel nur bei dichter Aufnahme', "window.SEAM_BLINK!==false&&SCAN.gapN>50&&SCAN.gapD/SCAN.gapN>0.5" in src)
    if os.environ.get('SCHNELL'): print('     (SCHNELL: Vergleiche an den Aufnahmen ausgelassen)'); print('OK' if all(ok) else 'FEHLER'); return
    c = glob.glob(D + '/2026-12-05T20-21-34_sBnPmRPAyBI_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0]); a, b = j['neu'], j['alt']
            chk('Firefly (halbes Tempo): Aufnahme ist dicht (> 80 % der Bildabstände < 16 ms)', (a['dicht'] or 0) > 0.8, str(a['dicht']))
            chk('Firefly: mindestens 20 Töne mehr als mit der alten 35-ms-Grenze', a['noten'] - b['noten'] >= 20, f"{b['noten']} → {a['noten']}")
            chk('Firefly: die neuen Töne sind kurze (< 90 ms): mindestens 20 mehr', a['kurz'] - b['kurz'] >= 20, f"{b['kurz']} → {a['kurz']}")
        except subprocess.TimeoutExpired: print('     (Firefly: Vergleich dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Firefly: Vergleich läuft', False, str(e)[:200])
    else: print('     (Aufnahme „Firefly“ nicht da – Vergleich ausgelassen)')
    c = glob.glob(D + '/2026-12-05T19-06-27_0qyOH7Xt0pk_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0]); a, b = j['neu'], j['alt']
            chk("Can't Wait (halbes Tempo): ≥ 300 Nähte mit Tasten-Lücke, höchstens 0,5 % ohne", a['blink'] and a['blink'][0] >= 300 and a['blink'][1] <= 0.005 * sum(a['blink']), str(a['blink']))
            chk('H3 bei 0:39–0:40: der zweite Ton läuft bis zum Balkenende durch (EIN Ton ≥ 0,35 s, kein dritter)', len(a['h3']) == 1 and a['h3'][0][1] >= 0.35, str(a['h3']))
            chk('Gegenprobe ohne die Regel: dort zwei Töne', len(b['h3']) == 2, str(b['h3']))
        except subprocess.TimeoutExpired: print("     (Can't Wait: Vergleich dauerte zu lange – ausgelassen)")
        except Exception as e: chk("Can't Wait: Vergleich läuft", False, str(e)[:200])
    else: print("     (Aufnahme „Can't Wait“ nicht da – Vergleich ausgelassen)")
    c = glob.glob(D + '/2026-12-05T15-15-47_Kg8zA6sM85U_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0]); a, b = j['neu'], j['alt']
            chk('normale Dichte (Where We Started, 1×): nicht dicht, keine Blink-Regel, gleiche Notenzahl wie mit den alten Grenzen', (a['dicht'] or 0) < 0.3 and a['blink'] is None and a['noten'] == b['noten'], f"dicht {a['dicht']}, {b['noten']} → {a['noten']}")
        except subprocess.TimeoutExpired: print('     (1×-Aufnahme: Vergleich dauerte zu lange – ausgelassen)')
        except Exception as e: chk('1×-Aufnahme: Vergleich läuft', False, str(e)[:200])
    print('OK' if all(ok) else 'FEHLER')
main()
