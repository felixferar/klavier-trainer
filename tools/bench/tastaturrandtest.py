"""v5.95 Tastatur-Suche bei Videos mit schwarzen Rändern links und rechts (Tastatur = 72 % der Bildbreite) – Anlass: Tropic Love am Emulator, 05.12.2026:
die saubere Tastatur wurde 5 s lang nicht gefunden, dann ein Bild mit gedrückten Tasten genommen, das Raster lag am Rand 0,3 Tasten daneben, das A0 fiel heraus und
ALLE Töne wurden einen Halbton zu tief benannt (87 Tasten, tiefste „21“ war eine schwarze Taste).
Geprüft wird an gezeichneten Bildern (88 Tasten, Ränder wie im Video): (1) saubere Tastatur wird gefunden; (2) auch mit gedrückten (blauen/grünen) Tasten stimmt das
Raster; (3) jede Taste hat die Tonhöhe, die zu ihrer Farbe passt (verschoben wird nur um ganze Oktaven); (4) die Tastenmitten liegen auf < 0,15 Tastenbreiten genau.
Gegenprobe: mit den alten Regeln (Schalter aus) wird die saubere Tastatur nicht gefunden.
usage: python3 tools/bench/tastaturrandtest.py $PWD/web/index.html"""
import sys, os, json, subprocess, tempfile
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__))
W, HH = 1280, 520; X0, X1, YT, YB, YK = 178, 1102, 366, 480, 441   # Tastatur links/rechts, oben/unten, Unterkante der schwarzen Tasten
WHITE = [0, 2, 4, 5, 7, 9, 11]
def layout():
    ww = (X1 - X0) / 52.0; keys = []; wi = 0
    for m in range(21, 109):
        if m % 12 in WHITE: keys.append((m, X0 + (wi + 0.5) * ww, False)); wi += 1
        else:
            off = {1: -0.08, 3: 0.08, 6: -0.1, 8: 0.0, 10: 0.1}[m % 12]          # schwarze Tasten sitzen nicht mittig auf der Fuge
            keys.append((m, X0 + (wi + off) * ww, True))
    return ww, keys
def draw(pressed):
    ww, keys = layout(); im = Image.new('RGB', (W, HH), (0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([X0, 22, X1, YT - 3], fill=(18, 18, 22)); d.rectangle([X0, YT - 2, X1, YT], fill=(170, 30, 30))    # Balkenfeld, rote Linie
    for m, x, bl in keys:
        if not bl:
            c = pressed.get(m, (238, 230, 212)); d.rectangle([x - ww / 2 + 1, YT + 1, x + ww / 2 - 1, YB], fill=c)
    for m, x, bl in keys:
        if bl:
            c = pressed.get(m, (8, 8, 8)); d.rectangle([x - ww * 0.29, YT + 1, x + ww * 0.29, YK], fill=c)
    return im, ww, keys
NODE = r"""
const fs=require('fs'),R=require(process.argv[2]),api=R.loadApp(process.argv[3],JSON.parse(process.argv[6]||'{}'));
const im=new ImageData(+process.argv[5].split('x')[0],+process.argv[5].split('x')[1]);im.data.set(fs.readFileSync(process.argv[4]));
const t=api.tryKeyboard(im);if(!t||!t.det||t.n>87||t.det.res>api.KB_RES_MAX){console.log(JSON.stringify({found:false,n:t&&t.n,res:t&&t.det&&t.det.res}));process.exit(0)}
const k=api.keyLayout(t.det,0);console.log(JSON.stringify({found:true,keys:k.map(x=>[x.m,x.x,!!x.black]),res:t.det.res,nb:t.det.nb,shift:t.det.shift}));
"""
def run(app, im, flags=None):
    d = tempfile.mkdtemp(); p = os.path.join(d, 'a.rgba'); open(p, 'wb').write(im.convert('RGBA').tobytes()); js = os.path.join(d, 't.js'); open(js, 'w').write(NODE)
    r = subprocess.run(['node', js, os.path.join(H, 'schnell', 'replay_node.js'), app, p, f'{im.width}x{im.height}', json.dumps(flags or {})], capture_output=True, text=True, timeout=120)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: return {'found': False, 'err': (r.stderr or r.stdout)[-300:]}
def main():
    app = sys.argv[1]; ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    blue, green = (13, 160, 204), (60, 215, 40)
    pr = {37: blue, 49: blue, 44: (1, 104, 149), 56: green, 61: green, 63: (30, 150, 20), 68: green, 73: green}
    for name, pressed in (('saubere Tastatur', {}), ('mit gedrückten Tasten', pr)):
        im, ww, keys = draw(pressed); r = run(app, im)
        if not r.get('found'): chk(f'{name}: gefunden', False, str(r)[:200]); continue
        got = {m: (x * (W - 1), bl) for m, x, bl in r['keys']}
        chk(f'{name}: gefunden, 88 Tasten von A0 bis C8', len(got) == 88 and min(got) == 21 and max(got) == 108, f"{len(got)} Tasten {min(got)}–{max(got)}, {r['nb']} schwarze im Raster, Passung {r['res']:.3f}")
        chk(f'{name}: Tonhöhe passt zur Tastenfarbe (nur ganze Oktaven verschoben)', all((m % 12 in WHITE) != bl for m, (x, bl) in got.items()) and r['shift'] % 12 == 0, f"shift {r['shift']}")
        dev = max(abs(got[m][0] - x) / ww for m, x, bl in keys if m in got)
        chk(f'{name}: Tastenmitten genau', dev < 0.15, f'größte Abweichung {dev:.3f} Tastenbreiten')
    # (5) am linken Rand ist das A0 halb verdeckt: die tiefste sichtbare Taste ist das A#0 – die Töne dürfen trotzdem nicht um einen Halbton rutschen
    im, ww, keys = draw({}); ImageDraw.Draw(im).rectangle([0, 0, X0 + 0.45 * ww, HH], fill=(0, 0, 0)); r = run(app, im)
    if not r.get('found'): chk('angeschnittenes A0: gefunden', False, str(r)[:200])
    else:
        truth = {m: (x, bl) for m, x, bl in keys}; devs = [abs(x * (W - 1) - truth[m][0]) / ww for m, x, bl in r['keys'] if m in truth]
        chk('angeschnittenes A0: Tonhöhe passt zur Tastenfarbe und zur richtigen Taste', all((m % 12 in WHITE) != bl for m, x, bl in r['keys']) and len(devs) >= 86 and max(devs) < 0.15, f"{len(r['keys'])} Tasten ab {r['keys'][0][0]}, shift {r['shift']}, größte Abweichung {max(devs):.3f}")
    r0 = run(app, im, {'KB_SHIFT12': False})
    chk('Gegenprobe: alte Regel (tiefste sichtbare Taste = A0) benennt dort alle Töne einen Halbton zu tief', r0.get('found') and any((m % 12 in WHITE) == bl for m, x, bl in r0['keys']), f"shift {r0.get('shift')}")
    im, ww, keys = draw({}); r = run(app, im, {'KB_BRIGHT_SPAN': False})
    chk('Gegenprobe: alte Regel (heller Anteil an der ganzen Bildbreite) findet die saubere Tastatur nicht', not r.get('found'), str({k: r[k] for k in r if k != 'keys'})[:120])
    im, ww, keys = draw(pr); r = run(app, im, {'KB_COLOR': False, 'KB_SHIFT12': False, 'KB_CONS_NB': False})
    bad = r.get('found') and (len(r['keys']) != 88 or any((m % 12 in WHITE) == bl for m, x, bl in r['keys']))
    print('     (alte Regeln auf dem Bild mit gedrückten Tasten:', 'falsche Zuordnung' if bad else ('nicht gefunden' if not r.get('found') else 'zufällig richtig'), ')')
    print('OK' if all(ok) else 'FEHLER')
main()
