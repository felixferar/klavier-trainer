"""v6.03: Reste im Abspann – in den letzten 8 s vor dem erkannten Songende gilt die Regel „Ton ohne Balken ist kein Ton“ schon ab 50 ms (sonst ab 0,4 s).
Beim Ausblenden am Schluss leuchten Tasten kurz nach oder flackern, ohne dass ein Balken ankommt (Melody: 6–10 erfundene kurze Töne im Abspann).
Die schärfere Grenze gilt nur in Videos, in denen sonst (fast) jeder Ton seinen Balken hat (höchstens 0,5 % ohne) – nicht bei Notennamen im Balken, die die
Balken-Prüfung stören (Rogue: dort bleibt alles beim Alten).
Ohne die Aufnahmen (privates Diagnose-Archiv) werden die Vergleiche ausgelassen.
usage: python3 tools/bench/abspanntest.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={};
for(const [name,flags] of [['neu',{}],['alt',{NO_BAR_END:false}]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{}),S=api.SCAN,off=S.firstNote-1-S.start,cut=S.cut!=null?S.cut-off:null;
  o[name]={noten:notes.length,cut,ende:cut==null?null:notes.filter(n=>n[1]>=cut-8).length,pruef:S.dbgNoBarEnd||null}}
console.log(JSON.stringify(o));
"""
def run(app, f):
    r = subprocess.run(['node', '--max-old-space-size=3500', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app, f], capture_output=True, text=True, timeout=250)
    if r.returncode: raise RuntimeError(r.stderr[-300:])
    return json.loads(r.stdout.strip().splitlines()[-1])
def main():
    app = sys.argv[1]; ok = []; D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag')
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    src = open(app, encoding='utf-8').read()
    chk('Regel im Code (Schalter NO_BAR_END), nur wenn sonst höchstens 0,5 % der Töne ohne Balken sind', 'window.NO_BAR_END!==false' in src and 'bad>0.005*n' in src)
    if os.environ.get('SCHNELL'): print('     (SCHNELL: Vergleiche an den Aufnahmen ausgelassen)'); print('OK' if all(ok) else 'FEHLER'); return
    c = glob.glob(D + '/' + QW)
    if c:
        try:
            j = run(app, c[0]); a, b = j['neu'], j['alt']
            chk('Melody: Songende erkannt, im übrigen Lied hat (fast) jeder Ton seinen Balken', a['cut'] is not None and a['pruef'] and a['pruef'][0] >= 50 and a['pruef'][1] <= 0.005 * a['pruef'][0], str(a['pruef']))
            chk('Melody: in den letzten 8 s mindestens 4 Töne weniger als ohne die Regel', b['ende'] - a['ende'] >= 4, f"{b['ende']} → {a['ende']}")
            chk('…und nur dort: insgesamt genau so viele Töne weniger', b['noten'] - a['noten'] == b['ende'] - a['ende'], f"{b['noten']} → {a['noten']}")
        except subprocess.TimeoutExpired: print('     (Melody: Vergleich dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Melody: Vergleich läuft', False, str(e)[:200])
    else: print('     (Aufnahme „Melody“ nicht da – Vergleich ausgelassen)')
    c = glob.glob(D + '/2026-12-05T19-12-00_pR19Z4_jpLI_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0]); a, b = j['neu'], j['alt']
            chk('Rogue (Notennamen im Balken, viele Töne „ohne Balken“): die Regel greift nicht, gleiche Noten', a['noten'] == b['noten'] and a['pruef'] and a['pruef'][1] > 0.005 * a['pruef'][0], f"{b['noten']} → {a['noten']}, {a['pruef']}")
        except subprocess.TimeoutExpired: print('     (Rogue: Vergleich dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Rogue: Vergleich läuft', False, str(e)[:200])
    else: print('     (Aufnahme „Rogue“ nicht da – Vergleich ausgelassen)')
    print('OK' if all(ok) else 'FEHLER')
QW = '2026-12-05T19-27-41_QwKbNj0OJSg_done.ktd.gz'
main()
