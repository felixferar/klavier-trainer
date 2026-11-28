"""„We Wish You a Merry Christmas“ (EXEeA6V6c8A, pink links / türkis rechts), Handy-Scan 28.11. 21:48 (v5.85) nachspielen.
Felix 28.11.: „Die ersten 2 Griffe machen keinen Sinn, die Nummerierung auch nicht.“ Ursache: ein Geist-Ton A4 ganz am Anfang (0,3 s, 2,4 s lang, ohne Balken,
fast schwarz – Farbkraft 0,07 statt ~0,8), der linken Hand zugeteilt → erster Griff A4+G3 mit Daumen auf A4. Seit v5.86 fallen fast schwarze Töne ohne Balken weg.
Prüft: erster Ton G3 links, kein A4 davor, dann C4 links, C4 D4 C4 B3 rechts, A3 links; 126 Töne.
usage: python3 tools/bench/wewishtest.py web/index.html [DIAG.ktd.gz]"""
import sys, os, json, subprocess, tempfile, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
app = os.path.abspath(sys.argv[1])
root = os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose')
src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, 'diag', '2026-11-28T20-48-19_EXEeA6V6c8A_done.ktd.gz')
if not os.path.exists(src):
    print('SKIP – Diagnose nicht gefunden'); sys.exit(0)
sys.path.insert(0, HERE); os.environ['DIAG_APP'] = 'file://' + app
import diag
out = tempfile.mkdtemp()
subprocess.run([sys.executable, os.path.join(HERE, 'diag.py'), src, '--out', out], check=True, stdout=subprocess.DEVNULL)
with contextlib.redirect_stdout(io.StringIO()): diag.replay(out)
n = sorted(json.load(open(os.path.join(out, 'replay-notes.json'))), key=lambda x: (x[1], x[0]))
first = [(x[0], x[3]) for x in n[:8]]
c = {'kein Geist-Ton A4 am Anfang': not any(x[0] == 69 and x[1] < n[0][1] + 3 for x in n),
     'Anfang: G3 C4 links, C4 D4 C4 B3 rechts, A3 links': first == [(55, 'L'), (60, 'L'), (60, 'R'), (62, 'R'), (60, 'R'), (59, 'R'), (57, 'L'), (57, 'L')],
     '126 Töne (vorher 127 mit Geist)': len(n) == 126,
     'Hände nach Farbe: 65 links, 61 rechts': sum(x[3] == 'L' for x in n) == 65 and sum(x[3] == 'R' for x in n) == 61}
for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
sys.exit(0 if all(c.values()) else 1)
