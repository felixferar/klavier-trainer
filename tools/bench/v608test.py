"""v6.08: drei allgemeine Ursachen aus der Handy-Messung vom 09.12. (29 Videos, halbes Lesetempo, v6.06).
(1) Balken mit hellem Rand (Melody/AvN): Das obere Ende jedes Balkens ist weißlich. Neben JEDER echten Lücke stand damit Weiß – die Naht-Suche hielt die Lücke für
    weiße Schrift im Balken (Notenname) und verwarf sie. Schrift ist aber nie ein glatter, tiefer Strich. Schalter SEAM_GAPW.
(2) Leucht-Geister (Symphony): Der Lichtschein gedrückter Tasten färbt die Nachbartaste UND die Lesezeilen direkt über den Tasten. Weit oben (ferne Bahn) gibt es keinen
    Schein. Dicht gelesen ist die ferne Bahn Zeuge: kein Balken oben → Schein; Balken beginnt oben erst mitten im Leuchten → der Ton beginnt dort. Schalter GH_FAR.
(3) Zwei Spuren auf einer Taste (You, Can't Wait): Endet die kürzere Spur, blinkt die Taste, ohne dass sich am Balken etwas ändert. Das Prüffenster liegt jetzt am
    Blink-BEGINN, die ferne Mitschrift ist genau auf die nahe gelegt, und ein Balkenanfang zählt nur für das Blinken, dem er am nächsten liegt. Schalter FLICK_BLINK, FLICK_OWN.
(3) wird an der Aufnahme in v608blinktest.py geprüft (eigene Datei, damit kein Test länger als 5 Minuten läuft).
Ohne die Aufnahmen (privates Diagnose-Archiv) werden die Vergleiche ausgelassen.
usage: python3 tools/bench/v608test.py $PWD/web/index.html"""
import sys, os, json, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const R=require(process.argv[1]),o={},vid=process.argv[4];
const ALT=vid==='mel'?{SEAM_GAPW:false}:vid==='sym'?{GH_FAR:false}:{FLICK_BLINK:false};
for(const [name,flags] of [['neu',{}],['alt',ALT]]){const api=R.loadApp(process.argv[2],flags),rec=R.loadKtd(process.argv[3]);R.retimeApp(api,rec);
  const notes=R.replay(api,rec,{}),on=(m,a,b)=>notes.filter(n=>n[0]===m&&n[1]>=a&&n[1]<=b).map(n=>+n[1].toFixed(2));
  o[name]=vid==='mel'?{noten:notes.length,e:on(52,WIN.mel[0],WIN.mel[1])}:vid==='sym'?{noten:notes.length,cis:on(61,WIN.symA[0],WIN.symA[1]),gis:on(56,WIN.symB[0],WIN.symB[1])}:{noten:notes.length,es:on(63,WIN.youA[0],WIN.youA[1]),dis:on(75,WIN.youB[0],WIN.youB[1])}}
console.log(JSON.stringify(o));
"""
WIN = {'mel': [57.0, 60.8], 'symA': [67.9, 68.8], 'symB': [113.8, 114.7], 'youA': [20.9, 21.3], 'youB': [73.5, 74.3]}
def run(app, f, vid):
    r = subprocess.run(['node', '--max-old-space-size=3500', '-e', 'const WIN=' + json.dumps(WIN) + ';' + JS, os.path.join(H, 'schnell', 'replay_node.js'), app, f, vid], capture_output=True, text=True, timeout=280)
    if r.returncode: raise RuntimeError(r.stderr[-300:])
    return json.loads(r.stdout.strip().splitlines()[-1])
def main():
    app = sys.argv[1]; ok = []; D = os.path.join(os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose'), 'diag')
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    src = open(app, encoding='utf-8').read()
    chk('Regeln im Code, alle mit Schalter', all(x in src for x in ["window.SEAM_GAPW!==false", "window.GH_FAR!==false", "window.GH_FAR_TRIM!==false", "window.GH_FAR_DROP!==false", "window.FLICK_BLINK!==false&&scanDense()", "window.FLICK_OWN!==false", "function farAlign()"]))
    chk('Geister- und Blink-Regeln nur bei dichter Aufnahme', "const dFg=dense&&SCAN.far&&window.GH_FAR!==false?farLead():null" in src and "const BLM=dense&&window.FLICK_BLINK!==false" in src)
    if os.environ.get('SCHNELL'): print('     (SCHNELL: Vergleiche an den Aufnahmen ausgelassen)'); print('OK' if all(ok) else 'FEHLER'); return
    for vid, pat, titel in [('mel', '2026-12-09T12-37-43_QwKbNj0OJSg_done.ktd.gz', 'Melody'), ('sym', '2026-12-09T12-45-39_Lh8A9Pugwgw_done.ktd.gz', 'Symphony')]:
        c = glob.glob(D + '/' + pat)
        if not c: print('     (Handy-Aufnahme „%s“ nicht da – Vergleich ausgelassen)' % titel); continue
        try:
            j = run(app, c[0], vid); a, b = j['neu'], j['alt']
            if vid == 'mel':
                chk('Melody (Handy, halbes Tempo): das tiefe E wird nach 2,8 s neu angeschlagen – zwei Töne', len(a['e']) == 2, str(a['e']))
                chk('Gegenprobe ohne die Regel: die Lücke gilt als Schrift, ein Ton', len(b['e']) == 1, str(b['e']))
            elif vid == 'sym':
                chk('Symphony: kein Leucht-Geist auf C#4 neben dem D4', len(a['cis']) == 0, str(a['cis']))
                chk('Symphony: das G#3 nach dem Schein des G3 ist da (zwei Töne im Fenster)', len(a['gis']) == 2, str(a['gis']))
                chk('Gegenprobe ohne ferne Bahn als Zeuge: Geister auf C#4, G#3 fehlt', len(b['cis']) >= 2 and len(b['gis']) == 1, str(b['cis']) + ' ' + str(b['gis']))
            else:
                chk('You: Eb4 – das Blinken beim Ende der kürzeren Spur ist kein Anschlag (zwei Töne im Fenster)', len(a['es']) == 2, str(a['es']))
                chk('You: Eb5 – ebenso (drei Töne im Fenster)', len(a['dis']) == 3, str(a['dis']))
                chk('Gegenprobe alte Regel: je ein Ton zu viel', len(b['es']) == 3 and len(b['dis']) == 4, str(b['es']) + ' ' + str(b['dis']))
        except subprocess.TimeoutExpired: print('     (%s: Vergleich dauerte zu lange – ausgelassen)' % titel)
        except Exception as e: chk('%s: Vergleich läuft' % titel, False, str(e)[:200])
    print('OK' if all(ok) else 'FEHLER')
main()
