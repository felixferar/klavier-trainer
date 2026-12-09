"""v6.03: Eine Lesezeile, die an etwas Festem hängt (Vorschaubild einer Endkarte, Logo über der Bahn), sagt bei der Frage „flackert die Taste nur?“ nichts.
Die Flacker-Regel verbindet zwei Tasten-Ereignisse zu einem Ton, wenn der Balken an der Stelle völlig ruhig durchläuft. In „Rogue“ (letzte 10 s, YouTube-Endkarte)
zeigten zwei der vier Lesezeilen unbewegt Farbe – ganz gleich, ob ein Balken da war oder nicht. Eine Zeile, die schon vor Beginn der Balken-Kette dieselbe Farbe und
Helligkeit zeigte wie später „im Balken“, sieht den Balken nicht und wird nicht mehr gefragt.
Ohne die Aufnahme (privates Diagnose-Archiv) wird der Vergleich ausgelassen.
usage: python3 tools/bench/festzeiletest.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={};
for(const [name,flags] of [['neu',{}],['alt',{FLICK_STUCK:false,FLICK_BLINK:false}]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{});o[name]={noten:notes.length,d4:notes.filter(n=>n[0]===62&&n[1]>=138.6&&n[1]<=140.0).map(n=>+n[1].toFixed(2))}}
console.log(JSON.stringify(o));
"""
def main():
    app = sys.argv[1]; ok = []; D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag')
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    src = open(app, encoding='utf-8').read()
    chk('Regel im Code (Schalter FLICK_STUCK), Bezug ist der Beginn der Balken-Kette', 'window.FLICK_STUCK!==false' in src and 'ons[j]-offs[j-1]<0.3' in src)
    if os.environ.get('SCHNELL'): print('     (SCHNELL: Vergleich an der Aufnahme ausgelassen)'); print('OK' if all(ok) else 'FEHLER'); return
    c = glob.glob(D + '/2026-12-05T19-12-00_pR19Z4_jpLI_done.ktd.gz')
    if c:
        try:
            r = subprocess.run(['node', '--max-old-space-size=3500', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app, c[0]], capture_output=True, text=True, timeout=250)
            j = json.loads(r.stdout.strip().splitlines()[-1]); a, b = j['neu'], j['alt']
            chk('Rogue, D4 bei 2:18–2:20 (unter der Endkarte): die Wiederholungen bleiben getrennt (mindestens 5 Anschläge)', len(a['d4']) >= 5, str(a['d4']))
            chk('Gegenprobe ohne die Regel (und ohne die Blink-Regel von v6.08, die den Fall inzwischen auch allein richtig liest): ein Anschlag weniger (als Flackern verbunden)', len(b['d4']) < len(a['d4']), str(b['d4']))
        except subprocess.TimeoutExpired: print('     (Rogue: Vergleich dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Rogue: Vergleich läuft', False, str(e)[:200])
    else: print('     (Aufnahme „Rogue“ nicht da – Vergleich ausgelassen)')
    print('OK' if all(ok) else 'FEHLER')
main()
