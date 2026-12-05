"""v5.94: Diagnose-Aufnahmen speichern jedes Bild als Differenz zum vorigen (meta.delta=1) – mit 9 Lesezeilen passte ein Bild nicht mehr ins 32-KB-Fenster von gzip,
die Dateien wuchsen auf 40–66 MB und GitHub lehnte sie ab (Fehler 422). Geprüft wird: was die App schreibt, lesen diag.py und schnell/replay_node.js wieder
genau so zurück (Zeitstempel und jedes Pixel), große Aufnahmen gehen in Teilen hoch, und die Differenz-Aufnahme ist deutlich kleiner als die rohe.
usage: python3 tools/bench/deltatest.py $PWD/web/index.html"""
import sys, asyncio, json, os, base64, gzip, random, subprocess, tempfile
from playwright.async_api import async_playwright
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import diag
W, N, F = 1280, 9, 40  # ein Bild = 34 560 Bytes > 32-KB-Fenster von gzip, wie am Handy
JS = r"""async (frames)=>{window.toast=()=>{};save('kt_ghtok','x');NAT.ok=true;const o={};
 diagStart({w:%d,n:%d,rowsSent:[0,0,0,0,0,0,0,0,0]});o.on=DIAG.on;o.delta=DIAG.meta&&DIAG.meta.delta;
 for(const f of frames)diagFrame(atob(f.px),f.t,f.vt,f.st,f.f);
 const {buf,meta}=await diagBuild({reason:'test',notes:[]});o.len=buf.byteLength;o.b64=b64FromBuf(buf);o.n=meta.frameCount;
 /* Teil-Upload: 40 MB → 3 Teile, 5 MB → eine Datei */
 const calls=[];window.ghUpload=async(path,b,msg)=>{calls.push(path.replace(/^diag\/[^_]+_/,''));return {ok:true}};DIAG.meta={videoId:'abc'};
 window.diagBuild=async()=>({buf:new Uint8Array(40e6).buffer,meta:{videoId:'abc',reason:'done',notes:[1]}});await diagSave({});o.big=calls.splice(0);
 window.diagBuild=async()=>({buf:new Uint8Array(5e6).buffer,meta:{videoId:'abc',reason:'done',notes:[1]}});await diagSave({});o.small=calls.splice(0);
 return o}""" % (W, N)
def mk():
    rnd = random.Random(7); L = W * N * 3; cur = bytearray(rnd.randrange(256) for _ in range(L)); out = []
    for i in range(F):
        if i % 5 != 4:  # jedes fünfte Bild bleibt gleich; sonst ändern sich ~3 % der Bytes (auch mit Überlauf 250 → 3)
            for _ in range(L // 30): j = rnd.randrange(L); cur[j] = (cur[j] + rnd.randrange(1, 256)) % 256
        out.append({'t': i * 0.0277, 'vt': i * 0.025 + 1.5, 'f': float('nan') if i == 3 else i * 0.025, 'st': 1.0, 'px': bytes(cur)})
    return out
async def main():
    fr = mk()
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + sys.argv[1]); await pg.wait_for_timeout(2500); await pg.evaluate("localStorage.clear()")
        try: r = await pg.evaluate(JS, [{'t': f['t'], 'vt': f['vt'], 'f': None if f['f'] != f['f'] else f['f'], 'st': f['st'], 'px': base64.b64encode(f['px']).decode()} for f in fr])
        except Exception as e: r = {'crash': str(e)[:300]}
        await br.close()
    ok = []
    def chk(name, cond, info=''): ok.append(bool(cond)); print(('OK   ' if cond else 'FEHL ') + name, info)
    if 'crash' in r or errs: print('FEHL  Absturz', r.get('crash'), errs[:2]); return print('FEHLER')
    chk('Aufnahme läuft als Differenz', r['on'] and r['delta'] == 1 and r['n'] == F, f"delta={r.get('delta')} Bilder={r.get('n')}")
    raw = base64.b64decode(r['b64']); d = tempfile.mkdtemp(); path = os.path.join(d, 't.ktd.gz'); open(path, 'wb').write(raw)
    meta, got = diag.load(path)
    same = len(got) == F and all(g[4] == f['px'] for g, f in zip(got, fr)); ts = all(abs(g[0] - f['t']) < 1e-9 and abs(g[1] - f['vt']) < 1e-9 for g, f in zip(got, fr))
    chk('diag.py liest jedes Pixel genau zurück', same and ts and meta.get('delta') == 1, f'{len(got)} Bilder')
    js = "const {loadKtd}=require(%s);const k=loadKtd(%s);const L=k.meta.w*k.meta.n*3;process.stdout.write(JSON.stringify(k.frames.map(f=>[f.t,f.vt,require('crypto').createHash('md5').update(k.raw.slice(f.o,f.o+L)).digest('hex')])))" % (json.dumps(os.path.join(H, 'schnell', 'replay_node.js')), json.dumps(path))
    nd = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=120).stdout or '[]')
    import hashlib
    chk('replay_node.js liest jedes Pixel genau zurück', len(nd) == F and all(n[2] == hashlib.md5(f['px']).hexdigest() and abs(n[0] - f['t']) < 1e-9 for n, f in zip(nd, fr)), f'{len(nd)} Bilder')
    rawsize = len(gzip.compress(b''.join(f['px'] for f in fr), 6))
    chk('Differenz-Aufnahme ist kleiner als die rohe', len(raw) < 0.6 * rawsize, f'{len(raw)} statt {rawsize} Bytes')
    chk('große Aufnahme (40 MB) geht in 3 Teilen hoch', r['big'] == ['abc_done.ktd.gz.part1of3', 'abc_done.ktd.gz.part2of3', 'abc_done.ktd.gz.part3of3'], str(r['big']))
    chk('kleine Aufnahme (5 MB) bleibt eine Datei', r['small'] == ['abc_done.ktd.gz'], str(r['small']))
    print('OK' if all(ok) else 'FEHLER')
asyncio.run(main())
