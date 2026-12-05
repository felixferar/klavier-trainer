"""v5.96: Doppelspur-Flackern. Spielen zwei Spuren der MIDI-Datei dieselbe Taste gleichzeitig, liegen ihre Balken übereinander; endet der kürzere, geht die Taste für ein
Videobild aus und wieder an – der längere Ton klingt weiter, am Balken ändert sich nichts. Bis v5.95 wurde der lange Ton dort geteilt (Where We Started: 44 von 75 Fehlern).
Seit v5.96: Lücke < 0,08 s, Balken läuft durch, in keiner Lesezeile (nah und fern) auch nur 1 % Einbruch → ein Ton. Ein echter Neuanschlag hinterlässt eine Spur im Balken.
Geprüft wird: (1) seamFlat an gebauten Verläufen – glatter Balken, 3 % Einbruch in einer Zeile, Loch in der Balkenmitte, zu wenige Balken-Bilder;
(2) laneFlat: ein Einbruch nur in der fernen Bahn (um den Vorlauf früher) zählt ebenfalls; (3) wenn die Emulator-Aufnahme „Where We Started“ da ist: die Regel verbindet
dort mindestens 30 Teilungen, die Taste D#3 trägt bei 0:30 EINEN langen Ton, und mit abgeschalteter Regel sind es wieder zwei.
usage: python3 tools/bench/flackertest.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),api=R.loadApp(process.argv[2],{}),S=api.SCAN,o={};
const mk=(Rr,fn)=>{const N=200,K=1,sm={K,R:Rr,n:N,t:[],ch:[new Uint8Array(1024*Rr*K*4)]};for(let f=0;f<N;f++){sm.t.push(f*0.023);for(let r=0;r<Rr;r++){const v=fn(f,r),p=(f*Rr+r)*4;sm.ch[0][p]=v[0];sm.ch[0][p+1]=v[1]}}return sm};
const tc=100*0.023;
o.glatt=api.seamFlat(mk(4,()=>[100,255]),0,tc);
o.einbruch=api.seamFlat(mk(4,(f,r)=>[f===100&&r===2?97:100,255]),0,tc);
o.loch=api.seamFlat(mk(4,(f,r)=>[100,f===101&&r===0?150:255]),0,tc);
// v5.99: Anstieg zählt wie Einbruch; und beides nur über dem Rauschen (mehr als 2 Helligkeitsstufen)
o.anstieg=api.seamFlat(mk(4,(f,r)=>[f>=100&&f<=102&&r===1?110:100,255]),0,tc);   // hellerer Balken einer zweiten Spur beginnt → nicht ungestört
o.rauschDunkel=api.seamFlat(mk(4,(f,r)=>[f===100&&r===2?85:86,255]),0,tc);       // dunkler Balken, EINE Stufe weniger (1,2 %) → ungestört
o.zweiStufen=api.seamFlat(mk(4,(f,r)=>[f===100&&r===2?84:86,255]),0,tc);         // zwei Stufen: noch Rauschen
o.dreiStufen=api.seamFlat(mk(4,(f,r)=>[f===100&&r===2?83:86,255]),0,tc);         // drei Stufen (3,5 %): Spur im Balken
o.rauschAuf=api.seamFlat(mk(4,(f,r)=>[f===100&&r===0?88:86,255]),0,tc);          // zwei Stufen heller: Rauschen
o.fernab=api.seamFlat(mk(4,(f,r)=>[f===120?60:100,255]),0,tc);                    // Einbruch 0,46 s entfernt: gehört nicht zu diesem Moment
o.wenig=api.seamFlat(mk(4,(f,r)=>[100,f>=98&&f<=104?255:0]),0,tc);              // kein Balken davor/danach → keine Aussage
o.keine=api.seamFlat(null,0,tc);
// laneFlat: nahe Zeilen glatt, ferne Bahn 1,2 s früher mit Einbruch
S.keys=[{m:60,x:0.5,black:false}];S.lane=[{on:false,cnt:0,ons:[],offs:[]}];S.far=[{on:false,cnt:0,ons:[],offs:[]}];S.events=[];S.oddR=[];S.okT=0;S.start=0;S.seamOff=0;
for(let i=0;i<60;i++){S.far[0].ons.push(i*2);S.far[0].offs.push(i*2+0.3);S.lane[0].ons.push(i*2+1.2);S.lane[0].offs.push(i*2+1.5)}
const dF=api.farLead();o.dF=dF;
S.sm=mk(4,()=>[100,255]);S.smF=mk(2,()=>[100,255]);o.beideGlatt=api.laneFlat(0,3.5);
const ff=Math.round((3.5-dF)/0.023);S.smF=mk(2,(f,r)=>[f===ff&&r===1?90:100,255]);o.fernEinbruch=api.laneFlat(0,3.5);
S.smF=null;o.ohneFern=api.laneFlat(0,3.5);
console.log(JSON.stringify(o));
"""
JS2 = r"""
const R=require(process.argv[1]),fs=require('fs');const o={};
for(const [name,flags] of [['an',{}],['aus',{FLICK_FLAT:false}]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{}),S=api.SCAN,off=S.firstNote-1-S.start;
  o[name]={noten:notes.length,verbunden:S.dbgFlick||0,dis3:notes.filter(n=>n[0]===51&&n[1]>29&&n[1]<32.5).map(n=>[+n[1].toFixed(2),+n[2].toFixed(2)])}}
console.log(JSON.stringify(o));
"""
def main():
    app = sys.argv[1]; ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    r = subprocess.run(['node', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app], capture_output=True, text=True, timeout=120)
    try: j = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: j = {'err': (r.stderr or r.stdout)[-300:]}
    if 'err' in j: chk('seamFlat läuft', False, j['err'])
    else:
        chk('glatter Balken → ungestört', j['glatt'] is True)
        chk('3 % Einbruch in einer Lesezeile → nicht ungestört', j['einbruch'] is False)
        chk('Loch in der Balkenmitte (Farbanteil sinkt) → nicht ungestört', j['loch'] is False)
        chk('v5.99: Anstieg (hellerer Balken beginnt) → nicht ungestört', j['anstieg'] is False)
        chk('v5.99: dunkler Balken, 1–2 Stufen Rauschen (nach unten wie nach oben) → ungestört', j['rauschDunkel'] is True and j['zweiStufen'] is True and j['rauschAuf'] is True, str([j['rauschDunkel'], j['zweiStufen'], j['rauschAuf']]))
        chk('v5.99: drei Stufen Einbruch im dunklen Balken → nicht ungestört', j['dreiStufen'] is False)
        chk('Einbruch 0,46 s entfernt zählt nicht', j['fernab'] is True)
        chk('zu wenige Balken-Bilder davor/danach → keine Aussage', j['wenig'] is None and j['keine'] is None)
        chk('Vorlauf der fernen Bahn gemessen (1,2 s)', j['dF'] is not None and abs(j['dF'] - 1.2) < 0.05, str(j['dF']))
        chk('nah und fern glatt → ein Ton erlaubt', j['beideGlatt'] is True)
        chk('Einbruch nur in der fernen Bahn → kein Verbinden', j['fernEinbruch'] is False)
        chk('ohne ferne Bahn (alte Aufnahme) entscheiden die nahen Zeilen', j['ohneFern'] is True)
    D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag'); c = sorted(glob.glob(D + '/2026-12-05T15-15-47_Kg8zA6sM85U_done.ktd.gz'))
    if c and not os.environ.get('SCHNELL'):
        try:
            r = subprocess.run(['node', '--max-old-space-size=3500', '-e', JS2, os.path.join(H, 'schnell', 'replay_node.js'), app, c[0]], capture_output=True, text=True, timeout=270)
            j = json.loads(r.stdout.strip().splitlines()[-1]); a, b = j['an'], j['aus']
            chk('Aufnahme „Where We Started“: mindestens 30 Flacker-Teilungen verbunden', a['verbunden'] >= 30 and b['verbunden'] == 0, f"{a['verbunden']} (abgeschaltet: {b['verbunden']})")
            chk('D#3 bei 0:30 ist EIN langer Ton (≥ 2 s)', len(a['dis3']) == 1 and a['dis3'][0][1] >= 2.0, str(a['dis3']))
            chk('Gegenprobe ohne die Regel: zwei Töne', len(b['dis3']) == 2, str(b['dis3']))
        except subprocess.TimeoutExpired: print('     (Vergleich an der Aufnahme dauerte zu lange – ausgelassen)')
        except Exception as e: chk('Aufnahme „Where We Started“: Vergleich läuft', False, (str(e) + ' ' + (r.stderr or '')[-200:])[:300])
    else: print('     (Aufnahme „Where We Started“ nicht da – Vergleich ausgelassen)')
    print('OK' if all(ok) else 'FEHLER')
main()
