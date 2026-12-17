"""„Golden Brown“ (Key by Key, dJTQyxbS0Rk) nachspielen – Handy-Scan vom 17.12.2026 (v6.22).
Felix: „das F mit Kreuz wird gar nicht erkannt“ (Flaggen 0:02,6, 0:09,1, 1:23,8). Es fehlte das tiefe F#2 der linken Hand, 6×, je ~1,4 s:
blass-dunkles Lila auf einer schmalen schwarzen Taste, unten im Balken weiß „F#“ – die Bahn meldet den Balken erst ~0,25 s nach dem Aufleuchten, der Ton galt als
„ohne Balken“ und fiel als Leucht-Geist weg. v6.23: Balkenende (BAR_END).
usage: python3 tools/bench/goldenbrowntest.py web/index.html [DIAG.ktd.gz]
Die Diagnose liegt in klavier-diagnose/diag/ (Standard: /home/claude/klavier-diagnose, sonst $KLAVIER_DIAG)."""
import sys, os, json, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
app = os.path.abspath(sys.argv[1])
root = os.environ.get('KLAVIER_DIAG', '/home/claude/klavier-diagnose')
src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, 'diag', '2026-12-17T21-16-24_dJTQyxbS0Rk_done.ktd.gz')
if not os.path.exists(src):
    print('SKIP – Diagnose nicht gefunden'); sys.exit(0)
sys.path.insert(0, HERE); os.environ['DIAG_APP'] = 'file://' + app
import diag
out = tempfile.mkdtemp()
subprocess.run([sys.executable, os.path.join(HERE, 'diag.py'), src, '--out', out], check=True, stdout=subprocess.DEVNULL)
diag.replay(out)
n = json.load(open(os.path.join(out, 'replay-notes.json')))
fis = [x for x in n if x[0] == 42]
c = {'F#2 links: alle 6 Anschläge da': len(fis) == 6,
     'F#2 links: je 1,3–1,5 s lang': all(1.3 <= x[2] <= 1.5 for x in fis),
     'F#2 genau dort, wo Felix markiert hat (Songzeit ~8,6 und ~84,3 s)': any(abs(x[1] - 8.6) < 0.15 for x in fis) and any(abs(x[1] - 84.27) < 0.15 for x in fis),
     'sonst nichts dazu: 248 Töne (242 + 6)': len(n) == 248}
for k, v in c.items(): print(('OK   ' if v else 'FEHL ') + k)
sys.exit(0 if all(c.values()) else 1)
