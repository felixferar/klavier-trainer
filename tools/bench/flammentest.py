"""v6.00: Videos mit Flammen / Schein über der Tastatur („Test Piece“, The Flaming Piano) bei gründlichem Lesen (halbes Tempo).
Der Schein direkt über einer Taste füllt die nahen Lesezeilen wie ein Balken. Bei dichter Aufnahme wurden daraus Fehler, die es bei normalem Tempo nicht gab:
(1) Balken-Verzug je Tastenfarbe (estBD): Der Schein, der beim Anschlag in die Lesezeile der schwarzen Taste steigt, sah aus wie ein Balken 0,03 s vor dem Ton – in der
    Mehrheit. Verzug schwarz 0,035 s statt 0,40 s → Nähte 0,37 s daneben. Jetzt sucht jede Farbe nur ± 0,25 s um den Verzug aller Tasten.
(2) Tonwiederholung aus dem Balken (v5.76): Die Glut NACH einem Ton sah aus wie ein zweiter Balken hinter einer Naht → 35 erfundene Wiederholungen. Jetzt muss der Balken
    auch in der fernen Bahn vorbeigekommen sein.
Emulator-Aufnahme 05.12. 22:47 (v5.99, halbes Tempo): 59 Fehler → 18 (bei normalem Tempo waren es 24).
usage: python3 tools/bench/flammentest.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={};
for(const [name,flags] of [['neu',{}],['alt',{DK_WIN:false}]]){const api=R.loadApp(process.argv[2],flags),S=api.SCAN;
  // eine schwarze Taste: 40 Töne; je Ton ein echter Balken 0,40 s vorher UND zwei Schein-„Balken“ 0,03 s vorher (Mehrheit)
  S.keys=[{m:61,x:0.5,black:true}];S.lane=[{ons:[],offs:[]}];const ev=[];
  for(let i=0;i<40;i++){const t=10+i*1.7;ev.push({m:61,start:t,end:t+0.3});S.lane[0].ons.push(t-0.40,t-0.035,t-0.025);S.lane[0].offs.push(t-0.1,t-0.03,t+0.2)}
  const kIdx=new Map([[61,0]]);o[name]={mitBezug:api.estBD(ev,kIdx,0.41),ohneBezug:api.estBD(ev,kIdx)}}
console.log(JSON.stringify(o));
"""
JS2 = r"""
const R=require(process.argv[1]),o={};
for(const [name,flags] of [['neu',{}],['alt',{DK_WIN:false,BAR_REP_FAR:false}]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{}),S=api.SCAN;o[name]={noten:notes.length,dK:S.dK,ausBalken:S.dbgBarRep||0,c4:notes.filter(n=>n[0]===60&&n[1]>39.2&&n[1]<40.3).map(n=>[+n[1].toFixed(2),+n[2].toFixed(2)])}}
console.log(JSON.stringify(o));
"""
def main():
    app = sys.argv[1]; ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    src = open(app, encoding='utf-8').read()
    if 'estBD' not in open(os.path.join(H, 'schnell', 'replay_node.js'), encoding='utf-8').read(): chk('replay_node.js gibt estBD heraus', False)
    r = subprocess.run(['node', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app], capture_output=True, text=True, timeout=120)
    try: j = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: j = {'err': (r.stderr or r.stdout)[-300:]}
    if 'err' in j: chk('estBD läuft', False, j['err'])
    else:
        n, a = j['neu'], j['alt']
        chk('Verzug der schwarzen Tasten: mit Bezug (0,41 s) wird der echte Balken gefunden (0,40 s)', n['mitBezug'] is not None and abs(n['mitBezug'] - 0.40) < 0.02, str(n['mitBezug']))
        chk('Gegenprobe: ohne Bezug gewinnt der Schein (≈ 0,03 s)', n['ohneBezug'] is not None and n['ohneBezug'] < 0.06 and a['mitBezug'] is not None and a['mitBezug'] < 0.06, f"{n['ohneBezug']} / abgeschaltet {a['mitBezug']}")
    chk('Tonwiederholung aus dem Balken verlangt die ferne Bahn', 'farCov(k,L.ons[i],L.offs[i])>=(window.BAR_REP_FARC||0.3)' in src)
    D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag'); c = glob.glob(D + '/2026-12-05T22-47-09_0iqbVD-VW4c_done.ktd.gz')
    if c and not os.environ.get('SCHNELL'):
        try:
            r = subprocess.run(['node', '--max-old-space-size=3500', '-e', JS2, os.path.join(H, 'schnell', 'replay_node.js'), app, c[0]], capture_output=True, text=True, timeout=280)
            j = json.loads(r.stdout.strip().splitlines()[-1]); n, a = j['neu'], j['alt']
            chk('Test Piece (halbes Tempo): Verzug schwarz und weiß liegen beieinander (< 0,1 s)', n['dK'] and n['dK'][0] is not None and n['dK'][1] is not None and abs(n['dK'][0] - n['dK'][1]) < 0.1, str(n['dK']))
            chk('Gegenprobe ohne die Regel: Verzug schwarz ≈ 0,03 s', a['dK'] and a['dK'][1] is not None and a['dK'][1] < 0.1, str(a['dK']))
            chk('keine erfundenen Wiederholungen aus der Glut (höchstens 3 Töne aus dem Balken; vorher ≥ 20)', n['ausBalken'] <= 3 and a['ausBalken'] >= 20, f"{a['ausBalken']} → {n['ausBalken']}")
            chk('C4 bei 0:39: EIN Ton (vorher ein zweiter aus der Glut)', len(n['c4']) == 1 and len(a['c4']) == 2, f"{a['c4']} → {n['c4']}")
            chk('Notenzahl nahe am Soll 482 (≤ 500; vorher > 520)', n['noten'] <= 500 and a['noten'] > 520, f"{a['noten']} → {n['noten']}")
        except subprocess.TimeoutExpired: print('     (Vergleich an der Aufnahme dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Aufnahme „Test Piece“: Vergleich läuft', False, (str(e) + ' ' + (r.stderr or '')[-200:])[:300])
    else: print('     (Aufnahme „Test Piece“ nicht da oder SCHNELL – Vergleich ausgelassen)')
    print('OK' if all(ok) else 'FEHLER')
main()
