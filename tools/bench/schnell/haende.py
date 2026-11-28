"""Hände-Trefferquote je Video: erkannte Hand (Farbe im Video) gegen die Spur in der Kanal-MIDI.
usage: python3 tools/bench/schnell/haende.py TAG [ID...]   (nach bench.py ... TAG, mit --dbg "{dbg:SCAN.dbg,...}" für die Farbgruppen)
Soll-Hand: von den Spuren, die das Video zeigt (truth2.info), ist die mit dem tieferen Mittel „L“. Videos mit nur einer Spur zählen nicht."""
import sys, os, json, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); BENCH = os.path.dirname(HERE); sys.path.insert(0, BENCH)
import midiref as R, score as S
ROOT = os.environ.get('KLAVIER_ECHT', '/home/claude/work/echt')
ref = {}
for line in open(os.path.join(BENCH, 'refs/echt/README.md')):
    m = re.match(r'\|\s*([\w.]+\.mid)\s*\|[^|]*\|\s*([\w-]{11})\s*\|', line)
    if m: ref[m.group(2)] = m.group(1)
WHITE = {0, 2, 4, 5, 7, 9, 11}

def hand_truth(vid):
    info = json.load(open(f'{ROOT}/{vid}/truth2.info.json'))
    trs = R.midi_tracks(os.path.join(BENCH, 'refs/echt', ref[vid]))
    sel = [t for t in trs if (t['name'] or str(t['track'])) in info['tracks']]
    if len(sel) < 2: return None
    a, b, o = info['tempo'], info['versatz'], info['okt'] * 12
    avg = [sum(x[0] for x in t['notes']) / len(t['notes']) for t in sel]
    order = sorted(range(len(sel)), key=lambda i: avg[i])
    out = []
    for k, i in enumerate(order):
        h = 'L' if (len(sel) == 2 and k == 0) or (len(sel) > 2 and avg[i] < sum(avg) / len(avg)) else 'R'
        out += [(m + o, a * s + b, a * d, h) for m, s, d in sel[i]['notes']]
    return sorted(out, key=lambda x: x[1])

def main():
    tag = sys.argv[1]; ids = sys.argv[2:] or [v for v in ref if os.path.exists(f'{ROOT}/{v}/{tag}.full.json')]
    tot = collections.Counter(); rows = []
    for v in ids:
        p = f'{ROOT}/{v}/{tag}.full.json'
        if not os.path.exists(p) or not os.path.exists(f'{ROOT}/{v}/truth2.info.json'): continue
        d = json.load(open(p)); got = [tuple(n) for n in d['notes']]
        exp = hand_truth(v)
        if not exp: rows.append((v, None)); continue
        sh = S._best_shift([(m, s, du, 'R') for m, s, du, h in exp], [(m, s, du, 'R') for m, s, du, h in got], 0)
        used = set(); ok = bad = 0; byk = collections.Counter()
        ex = collections.defaultdict(list)
        for j, e in enumerate(exp): ex[e[0]].append(j)
        for g in got:
            best = None; bd = 0.1
            for j in ex.get(g[0], []):
                if j in used: continue
                dd = abs(exp[j][1] - (g[1] - sh))
                if dd <= bd: bd = dd; best = j
            if best is None: continue
            used.add(best)
            if exp[best][3] == g[3]: ok += 1
            else: bad += 1; byk['w' if g[0] % 12 in WHITE else 'b'] += 1
        flip = bad > ok  # Farbe genau verkehrt herum → zählt als Fehler aller Töne
        rows.append((v, (ok, bad, dict(byk), d.get('dbg', {}).get('fix') if isinstance(d.get('dbg'), dict) else None)))
        tot['ok'] += ok; tot['bad'] += bad
    for v, r in rows:
        if r is None: print(f'{v:12} (eine Spur – zählt nicht)'); continue
        ok, bad, byk, fix = r; print(f'{v:12} richtig {ok:5d} falsch {bad:5d}  {100*ok/max(1,ok+bad):6.2f} %  falsch auf {byk}')
    print(f"GESAMT richtig {tot['ok']} falsch {tot['bad']} → {100*tot['ok']/max(1,tot['ok']+tot['bad']):.2f} %")
    json.dump({v: r for v, r in rows}, open(f'/home/claude/work/runs/{tag}.haende.json', 'w'))

if __name__ == '__main__': main()
