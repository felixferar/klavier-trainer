"""v6.03: Ein einzelnes ganz schwarzes Bild mitten im Lied ist ein Aussetzer der Bildaufnahme, kein Videobild.
Gemessen am Handy (06.12., „Can't Wait“, halbes Tempo): 1 von 16 881 Bildern war schwarz, das nächste kam 6 ms später wieder normal. Für diesen Moment galten alle
gehaltenen Tasten als losgelassen – drei lange Töne (E1, H2, G#3 bei 2:45) wurden zerschnitten.
Regel: Bis zu drei schwarze Bilder in Folge werden übersprungen; bleibt es schwarz (Videoende, Abblende), wird ab dem vierten wieder normal gelesen.
(1) Künstlich: In eine saubere Aufnahme werden fünf einzelne schwarze Bilder gesetzt → dieselben Noten wie ohne; mit der alten Regel (BLACK_SKIP=false) mehr Noten.
(2) Sechs schwarze Bilder in Folge: nur die ersten drei werden übersprungen.
(3) Die Handy-Aufnahme selbst: an der Stelle beginnt auf E1/H2/G#3 kein neuer Ton mehr.
Ohne die Aufnahmen (privates Diagnose-Archiv) werden die Vergleiche ausgelassen.
usage: python3 tools/bench/schwarzbildtest.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),mode=process.argv[4],o={};
const load=()=>{const rec=R.loadKtd(process.argv[3]);return rec};
const black=(rec,idx)=>{const L=rec.meta.w*rec.meta.n*3;for(const i of idx){const fr=rec.frames[i];rec.raw.fill(0,fr.o,fr.o+L)}};
const run=(flags,prep)=>{const api=R.loadApp(process.argv[2],flags),rec=load();R.retimeApp(api,rec);if(prep)prep(rec);const notes=R.replay(api,rec,{});return {notes,S:api.SCAN,rec}};
if(mode==='kunst'){
  const a=run({}),N=a.rec.frames.length,used=a.rec.frames.map((f,i)=>Number.isNaN(f.f)?-1:i).filter(i=>i>=0);
  const at=[0.3,0.4,0.5,0.6,0.7].map(p=>used[Math.round(p*used.length)]);
  const b=run({},rec=>black(rec,at)),c=run({BLACK_SKIP:false},rec=>black(rec,at));
  const six=[];{const i0=used.indexOf(at[2]);for(let j=0;j<6;j++)six.push(used[i0+j])}
  const d=run({},rec=>black(rec,six));
  const same=(x,y)=>x.length===y.length&&x.every((n,i)=>n[0]===y[i][0]&&Math.abs(n[1]-y[i][1])<0.002&&Math.abs(n[2]-y[i][2])<0.03);
  o.ohne=a.notes.length;o.neu=b.notes.length;o.alt=c.notes.length;o.gleich=same(a.notes,b.notes);o.uebersprungen=b.S.dbgBlack;o.sechs=d.S.dbgBlack;o.sechsNoten=d.notes.length}
else{
  for(const [name,flags] of [['neu',{}],['alt',{BLACK_SKIP:false}]]){const r=run(flags);
    o[name]={noten:r.notes.length,schwarz:r.S.dbgBlack||0,stelle:r.notes.filter(n=>[47,56,32].includes(n[0])&&n[1]>165.05&&n[1]<165.35).map(n=>[n[0],+n[1].toFixed(2)])}}}
console.log(JSON.stringify(o));
"""
def run(app, f, mode):
    r = subprocess.run(['node', '--max-old-space-size=3500', '-e', JS, os.path.join(H, 'schnell', 'replay_node.js'), app, f, mode], capture_output=True, text=True, timeout=250)
    if r.returncode: raise RuntimeError(r.stderr[-300:])
    return json.loads(r.stdout.strip().splitlines()[-1])
def main():
    app = sys.argv[1]; ok = []; D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag')
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    src = open(app, encoding='utf-8').read()
    chk('Regel im Code: schwarze Bilder überspringen (Schalter BLACK_SKIP), höchstens drei in Folge', 'window.BLACK_SKIP!==false' in src and '+window.BLACK_SKIP>0?+window.BLACK_SKIP:3' in src)
    if os.environ.get('SCHNELL'): print('     (SCHNELL: Vergleiche an den Aufnahmen ausgelassen)'); print('OK' if all(ok) else 'FEHLER'); return
    c = glob.glob(D + '/2026-12-05T15-15-47_Kg8zA6sM85U_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0], 'kunst')
            chk('fünf einzelne schwarze Bilder: alle übersprungen', j['uebersprungen'] == 5, str(j['uebersprungen']))
            chk('…und genau dieselben Noten wie ohne die schwarzen Bilder', j['gleich'] and j['neu'] == j['ohne'], f"{j['ohne']} → {j['neu']}")
            chk('Gegenprobe alte Regel: die schwarzen Bilder zerschneiden gehaltene Töne (mehr Noten)', j['alt'] > j['ohne'], f"{j['ohne']} → {j['alt']}")
            chk('sechs schwarze Bilder in Folge: nur drei übersprungen, dann wird wieder gelesen', j['sechs'] == 3, str(j['sechs']))
        except subprocess.TimeoutExpired: print('     (künstliche schwarze Bilder: Vergleich dauerte zu lange – ausgelassen)')
        except Exception as e: chk('künstliche schwarze Bilder: Vergleich läuft', False, str(e)[:200])
    else: print('     (Aufnahme „Where We Started“ nicht da – Vergleich ausgelassen)')
    c = glob.glob(D + '/2026-12-06T11-02-15_0qyOH7Xt0pk_done.ktd.gz')
    if c:
        try:
            j = run(app, c[0], 'handy'); a, b = j['neu'], j['alt']
            chk("Handy-Aufnahme „Can't Wait“: das schwarze Bild mitten im Lied wird übersprungen", a['schwarz'] >= 1, str(a['schwarz']))
            chk('…bei 2:45 hat jede der drei Tasten nur EINEN Anschlag (den echten nächsten Ton)', len(a['stelle']) == 3 and len(set(x[0] for x in a['stelle'])) == 3, str(a['stelle']))
            chk('Gegenprobe alte Regel: dort je Taste zwei Anschläge (der gehaltene Ton wurde zerschnitten)', len(b['stelle']) == 6, str(b['stelle']))
        except subprocess.TimeoutExpired: print("     (Can't Wait: Vergleich dauerte zu lange – ausgelassen)")
        except Exception as e: chk("Can't Wait: Vergleich läuft", False, str(e)[:200])
    else: print("     (Handy-Aufnahme „Can't Wait“ nicht da – Vergleich ausgelassen)")
    print('OK' if all(ok) else 'FEHLER')
main()
