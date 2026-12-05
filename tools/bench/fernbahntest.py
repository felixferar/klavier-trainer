"""v5.96: ferne Bahn (zwei Lesezeilen weit oben – dort werden Balken zu Tönen, wenn eine Endkarte Tasten und normale Lesezeilen verdeckt).
Anlass (05.12.2026, Emulator, See You Again, nur aus der fernen Bahn gelesen): Der Balken der schwarzen Taste A# sitzt nach rechts versetzt und reicht genau bis zur
Mitte des H daneben – das H bekam jeden A#-Balken mit (274 falsche Balken). Seit v5.96 muss in der fernen Bahn die Balkenfarbe auf BEIDEN Seiten der Tastenmitte liegen,
und beide fernen Zeilen müssen den Balken zeigen. In den normalen Lesezeilen bleibt die gemessene Regel (dort entscheidet die Taste).
Geprüft wird an gemalten Zeilen: (1) Balken der schwarzen Nachbartaste bis zur Mitte der weißen: ferne Zeile → weiße Taste frei, nahe Zeile → wie bisher belegt;
(2) eigener Balken der weißen Taste: in beiden belegt; (3) Gegenprobe mit abgeschalteter Regel (WHITE_BOTH=false).
usage: python3 tools/bench/fernbahntest.py $PWD/web/index.html"""
import sys, os, json, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={};
const run=(flags,li,a,b)=>{const api=R.loadApp(process.argv[2],flags),S=api.SCAN,w=400;S.kw=0.1;S.keys=[{m:57,x:0.4,black:false},{m:58,x:0.4625,black:true},{m:59,x:0.5,black:false},{m:60,x:0.6,black:false}];S.keyPx=null;S.laneBg=null;S.laneBgN=null;S.paleF=0;
  const bg=[18,18,20],bar=[60,200,90];let cur=null;const px=(row,x)=>cur&&x>=cur[0]&&x<=cur[1]?bar:bg;
  api.laneBars(px,w,0,li);cur=[a,b];const occ=api.laneBars(px,w,0,li);return {a:!!occ[0],ais:!!occ[1],h:!!occ[2],c:!!occ[3]}};
o.fernNachbar=run({},10,176,200);o.nahNachbar=run({},3,176,200);          // A#-Balken bis genau zur Mitte des H (x = 200)
o.fernEigen=run({},10,182,218);o.nahEigen=run({},3,182,218);              // eigener Balken des H
o.fernAlt=run({WHITE_BOTH:false},10,176,200);
console.log(JSON.stringify(o));
"""
def main():
    app = sys.argv[1]; ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    r = subprocess.run(['node', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app], capture_output=True, text=True, timeout=120)
    try: j = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: j = None
    if not j: chk('laneBars läuft', False, (r.stderr or r.stdout)[-300:]); print('FEHLER'); return
    chk('ferne Zeile: A#-Balken bis zur Mitte des H → H bleibt frei', j['fernNachbar']['h'] is False, str(j['fernNachbar']))
    chk('nahe Zeile: dieselbe Stelle zählt wie bisher', j['nahNachbar']['h'] is True, str(j['nahNachbar']))
    chk('eigener Balken des H: fern belegt', j['fernEigen']['h'] is True, str(j['fernEigen']))
    chk('eigener Balken des H: nah belegt', j['nahEigen']['h'] is True, str(j['nahEigen']))
    chk('Gegenprobe ohne die Regel: H bekäme den A#-Balken', j['fernAlt']['h'] is True, str(j['fernAlt']))
    print('OK' if all(ok) else 'FEHLER')
main()
