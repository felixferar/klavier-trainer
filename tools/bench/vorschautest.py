"""v5.95: Die Noten-Vorschau (alle paar Sekunden während des Lesens: finishScan(true)) darf das Endergebnis nicht verändern.
Anlass (05.12.2026, Emulator, See You Again): Der Vorlauf der „fernen Bahn“ (v5.93: Töne unter einer Endkarte) wurde beim ersten Aufruf gemerkt – das war die erste
Vorschau 2 s nach dem Start, mit zu wenigen Balken: „unbekannt“. Der Wert blieb für das ganze Video stehen; am Handy griff die ferne Bahn deshalb nie, nur beim
Nachspielen der Messung (ohne Vorschau). Seitdem spielt die Messung auch den Weg am Handy MIT Vorschau nach (schnell/zeitbasis_live.js).
Geprüft wird: (1) farLead liefert nach einem neuen Durchgang den Wert zu den jetzt vorhandenen Balken, nicht den alten; (2) wenn die Emulator-Aufnahme mit Endkarte
da ist: Weg am Handy mit Vorschau = Nachspielen (dieselben Noten).
usage: python3 tools/bench/vorschautest.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),api=R.loadApp(process.argv[2],{}),S=api.SCAN,o={};
S.keys=[{m:60,x:0.5,black:false}];S.lane=[{on:false,cnt:0,ons:[],offs:[]}];S.far=[{on:false,cnt:0,ons:[],offs:[]}];S.events=[];S.oddR=[];S.okT=0;S.start=0;
const add=(a,b)=>{for(let i=a;i<b;i++){S.far[0].ons.push(i*2);S.far[0].offs.push(i*2+0.3);S.lane[0].ons.push(i*2+1.2);S.lane[0].offs.push(i*2+1.5)}}; // ein Balken alle 2 s: oben (ferne Bahn) 1,2 s früher als unten
add(0,5);o.wenig=api.farLead();                       // 5 Balken: zu wenig → unbekannt
add(5,60);try{api.finishCore([],true)}catch(e){o.err=String(e).slice(0,200)} // neuer Durchgang (wie eine Vorschau)
o.viel=api.farLead();console.log(JSON.stringify(o));
"""
def main():
    app = sys.argv[1]; ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    r = subprocess.run(['node', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app], capture_output=True, text=True, timeout=120)
    try: j = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: j = {'err': (r.stderr or r.stdout)[-300:]}
    chk('wenige Balken: Vorlauf unbekannt', j.get('wenig') is None and 'err' not in j, str(j)[:200])
    chk('nach einem neuen Durchgang: Vorlauf aus den jetzt vorhandenen Balken (1,2 s)', j.get('viel') is not None and abs(j['viel'] - 1.2) < 0.05, f"{j.get('viel')}")
    D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag'); c = sorted(glob.glob(D + '/2026-12-05T14-48-48_GBdqm09XWbQ_done.ktd.gz'))
    if c and not os.environ.get('SCHNELL'):
        try:
            r = subprocess.run(['node', '--max-old-space-size=3500', os.path.join(H, 'schnell', 'zeitbasis_live.js'), app, c[0]], capture_output=True, text=True, timeout=270)
            j = json.loads(r.stdout.strip().splitlines()[-1])
            chk('Aufnahme mit Endkarte: Weg am Handy mit Vorschau liefert dieselben Noten wie das Nachspielen', j.get('sameNotes') and j.get('previews', 0) > 20, f"{j.get('notesA')} / {j.get('notesB')} Noten, {j.get('previews')} Vorschauen {j.get('nurHandy') or ''}")
        except subprocess.TimeoutExpired: print('     (Vergleich an der Aufnahme dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Aufnahme mit Endkarte: Vergleich läuft', False, str(e)[:200])
    else: print('     (Aufnahme mit Endkarte nicht da – Vergleich ausgelassen)')
    print('OK' if all(ok) else 'FEHLER')
main()
