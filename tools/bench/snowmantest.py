"""„Snowman – Sia“ (Friendly Piano, z-GmJDw8jms), Handy-Scan 28.11. 13:59 (v5.81) nachspielen.
Felix 28.11.: „Direkt die erste Note – statt einer langen werden zwei kürzere erkannt.“ Ursache: der Notenname „A“ im Balken (weiß, dunkler Rand) lag über allen
drei Messpunkten der Naht-Suche. Seit v5.82 zwei weitere Punkte (SEAM_WIDE). Prüft: erster Ton A3 ist EIN Ton von ~0,73 s.
usage: python3 tools/bench/snowmantest.py web/index.html [DIAG.ktd.gz]"""
import sys, os, json, subprocess, tempfile, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
app = os.path.abspath(sys.argv[1])
root = os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose')
src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, 'diag', '2026-11-28T13-59-50_z-GmJDw8jms_done.ktd.gz')
if not os.path.exists(src):
    print('SKIP – Diagnose nicht gefunden'); sys.exit(0)
sys.path.insert(0, HERE); os.environ['DIAG_APP'] = 'file://' + app
import diag
out = tempfile.mkdtemp()
subprocess.run([sys.executable, os.path.join(HERE, 'diag.py'), src, '--out', out], check=True, stdout=subprocess.DEVNULL)
with contextlib.redirect_stdout(io.StringIO()): diag.replay(out)
n = sorted(json.load(open(os.path.join(out, 'replay-notes.json'))), key=lambda x: x[1])
a = [x for x in n if x[0] == 57 and x[1] < 2]
c = {'erster Ton A3 ist ein Ton (nicht zwei)': len(a) == 1,
     'und ~0,73 s lang': len(a) == 1 and 0.65 <= a[0][2] <= 0.8,
     'zweiter Ton D4 bleibt (1,87 s)': any(x[0] == 62 and abs(x[1] - 1.865) < 0.05 for x in n)}
for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
sys.exit(0 if all(c.values()) else 1)
