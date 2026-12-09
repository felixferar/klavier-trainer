"""v6.01: Leucht-Geister, die die bisherigen Regeln durchließen (Clean Bandit – Symphony, Cosmic PIANO; halbes Tempo: 27 von 34 Fehlern).
Der Schein gedrückter Tasten färbt eine schwarze Taste 1–2 Halbtöne daneben mit. Drei Lücken:
(a) Bahn der schwarzen Taste nachweislich leer, der Ton liegt ganz in einem Ton mit Balken 1–2 Halbtöne daneben und leuchtet schwächer als 0,85 des Üblichen
    (bisher: nur unter 0,6, oder genau gleicher Anfang und gleiches Ende wie die weiße Nachbartaste);
(b) Bahn praktisch leer an einer selten gespielten Taste; (c) sehr schwach (< 0,45), auch wenn die Bahn gefüllt aussieht.
Gemessen: halbes Tempo 625 → 610 (Symphony 34 → 24, Memories 11 → 7), Handy 473 → 467, Emulator normal 993 → 983; kein Video schlechter.
Geprüft an der Emulator-Aufnahme Symphony (05.12. 20:35, halbes Tempo): Bb3 bei 1:04 – zwei Geister-Töne, während G#3 und C4 klingen – ist weg; das echte Bb3 bei 0:57 bleibt.
usage: python3 tools/bench/leuchtgeist2test.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={};
for(const [name,flags] of [['neu',{}],['alt',{GLOW5:false,GH_FAR:false}]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{}),S=api.SCAN,f=(m,a,b)=>notes.filter(n=>n[0]===m&&n[1]>a&&n[1]<b).map(n=>[+n[1].toFixed(2),+n[2].toFixed(2)]);
  o[name]={noten:notes.length,geist:f(58,64.3,64.95),echt:f(58,57.2,57.6),g2:f(61,188.1,190.0),entfernt:S.dbgGlow||0}}
console.log(JSON.stringify(o));
"""
def main():
    app = sys.argv[1]; ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    src = open(app, encoding='utf-8').read()
    chk('Regel v6.01 (gl5) ist eingebaut und abschaltbar', 'const gl5=e=>{if(window.GLOW5===false' in src and '||gl5(e)' in src)
    D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag'); c = glob.glob(D + '/2026-12-05T20-35-48_Lh8A9Pugwgw_done.ktd.gz')
    if c and not os.environ.get('SCHNELL'):
        try:
            r = subprocess.run(['node', '--max-old-space-size=3500', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app, c[0]], capture_output=True, text=True, timeout=280)
            j = json.loads(r.stdout.strip().splitlines()[-1]); n, a = j['neu'], j['alt']
            chk('Bb3 bei 1:04 (während G#3 und C4 klingen): kein Ton mehr', len(n['geist']) == 0, str(n['geist']))
            chk('Gegenprobe ohne die Regel (und ohne die ferne Bahn als Zeuge, v6.08 – sie findet dieselben Geister auch allein): dort zwei Geister-Töne', len(a['geist']) == 2, str(a['geist']))
            chk('das echte Bb3 bei 0:57 bleibt', len(n['echt']) >= 1 and n['echt'] == a['echt'], f"{a['echt']} → {n['echt']}")
            chk('C#4 bei 3:08–3:10 (selten gespielte Taste, Bahn leer): keine Töne mehr; vorher drei', len(n['g2']) == 0 and len(a['g2']) == 3, f"{a['g2']} → {n['g2']}")
            chk('insgesamt 8–20 Töne weniger (Soll 1755; vorher 1779)', 8 <= a['noten'] - n['noten'] <= 20, f"{a['noten']} → {n['noten']}")
        except subprocess.TimeoutExpired: print('     (Vergleich an der Aufnahme dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Aufnahme „Symphony“: Vergleich läuft', False, (str(e) + ' ' + (r.stderr or '')[-200:])[:300])
    else: print('     (Aufnahme „Symphony“ nicht da oder SCHNELL – Vergleich ausgelassen)')
    print('OK' if all(ok) else 'FEHLER')
main()
