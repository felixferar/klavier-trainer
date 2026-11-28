// Fingersatz als eigener Stil (Felix 28.11.): Wie einheitlich ist der Fingersatz heute – im Song und zwischen den Songs?
// 1. Tonwiederholung: derselbe Ton zweimal hintereinander in einer Hand (einzeln, kein Akkord) → anderer Finger?
// 2. Akkord-Griffe über alle Songs: dieselbe Akkordform (gleiche Abstände, gleiche Tastenarten) → wie oft derselbe Fingersatz?
// 3. Fünftonlage: Melodie-Töne in einer ruhigen Lage → Finger = Abstand zum Lagenton?
// usage: node tools/bench/fingerstil.js [--detail]
'use strict';
const F = require('../fingering/fingering.js'), { loadSongs } = require('./fingerpruef.js');
const A = process.argv.slice(2), W = new Set([0, 2, 4, 5, 7, 9, 11]);
const songs = loadSongs().filter(s => !s.name.startsWith('midi:') || true);
let rep = 0, repBad = 0, tooFast = 0, tooFastCh = 0; const repEx = [], repByGap = {};
const shapes = new Map(), occ = new Map(); const R2 = { akkorde: 0, fix: 0, rest: 0, ende: 0, alle: 0 };
for (const s of songs) {
  for (const H of ['L', 'R']) {
    const ns = s.notes.filter(n => n.hand === H).sort((a, b) => a.start - b.start || a.midi - b.midi); if (ns.length < 2) continue;
    const r = F.computeHand(ns.map(n => ({ midi: n.midi, start: n.start, dur: n.dur })), { hand: H, profile: F.PROFILES.meine, style: 'einfach', r2: process.env.R2 !== '0' });
    if (r.r2) for (const k in R2) R2[k] += r.r2[k] || 0;
    // Griffe (≤ 50 ms)
    const G = []; for (let i = 0; i < ns.length; i++) { const g = G[G.length - 1]; if (g && ns[i].start - ns[g[0]].start <= 0.05) g.push(i); else G.push([i]); }
    for (let k = 0; k + 1 < G.length; k++) {
      const a = G[k], b = G[k + 1];
      if (a.length === 1 && b.length === 1 && ns[a[0]].midi === ns[b[0]].midi) {
        const fa = r.fingers[a[0]], fb = r.fingers[b[0]]; if (!fa || !fb) continue;
        const gap = ns[b[0]].start - ns[a[0]].start; if (gap < 0.07) { tooFast++; if (fa !== fb) tooFastCh++; continue; } rep++;
        const gk = gap < 0.15 ? '<0,15 s' : gap < 0.3 ? '0,15–0,3 s' : '≥0,3 s';
        repByGap[gk] = repByGap[gk] || [0, 0]; repByGap[gk][0]++;
        if (fa !== fb) { repBad++; repByGap[gk][1]++; if (repEx.length < 400) repEx.push(`${s.name} ${H} t=${ns[a[0]].start.toFixed(2)} m${ns[a[0]].midi} ${fa}→${fb} Abstand ${gap.toFixed(2)} s`); }
      }
      if (a.length >= 2 && a.every(i => r.fingers[i])) {
        const ms = a.map(i => ns[i].midi), key = H + ':' + ms.map(m => m - ms[0]).join('-') + ':' + ms.map(m => W.has(m % 12) ? 'w' : 's').join('');
        const fg = a.map(i => r.fingers[i]).join('');
        { if (!occ.has(key)) occ.set(key, new Map()); const o = occ.get(key); o.set(fg, (o.get(fg) || 0) + 1); }
        if (!shapes.has(key)) shapes.set(key, new Map()); const m = shapes.get(key); if (!m.has(fg)) m.set(fg, new Set()); m.get(fg).add(s.name);
      }
    }
  }
}
console.log(`${songs.length} Songs`);
console.log(`\n1. Tonwiederholung (derselbe Ton zweimal hintereinander, eine Hand): ${rep}, davon mit anderem Finger: ${repBad} (${(100 * repBad / Math.max(1, rep)).toFixed(1)} %)`);
console.log(`   schneller als 0,07 s (für einen Finger unmöglich, Ausnahme): ${tooFast}, davon Fingerwechsel ${tooFastCh}`);
for (const [k, v] of Object.entries(repByGap)) console.log(`   Abstand ${k}: ${v[1]} von ${v[0]}`);
// 2: nur Formen, die in ≥ 3 Songs vorkommen; Einheitlich = Anteil der Songs, die den häufigsten Fingersatz nehmen
let nF = 0, nUni = 0, songUses = 0, songUsesMain = 0; const rows = [];
for (const [k, m] of shapes) {
  const allS = new Set(); for (const ss of m.values()) for (const x of ss) allS.add(x); if (allS.size < 3) continue; nF++;
  const best = [...m.entries()].sort((a, b) => b[1].size - a[1].size)[0];
  songUses += [...m.values()].reduce((s, x) => s + x.size, 0); songUsesMain += best[1].size;
  if (m.size === 1) nUni++; rows.push([k, allS.size, m.size, best[0], [...m.entries()].map(([f, x]) => f + '×' + x.size).join(' ')]);
}
console.log(`\n2. Akkordformen in ≥ 3 Songs: ${nF}; überall gleich gegriffen: ${nUni}. (Form×Song mit dem häufigsten Griff: ${songUsesMain} von ${songUses} = ${(100 * songUsesMain / Math.max(1, songUses)).toFixed(1)} %)`);
rows.sort((a, b) => b[1] - a[1]);
{ let all = 0, top = 0; for (const [k, m] of occ) { const v = [...m.values()]; all += v.reduce((a, b) => a + b, 0); top += Math.max(...v); }
  console.log(`   Akkord-Anschläge im häufigsten Griff ihrer Form (alle Songs zusammen): ${top} von ${all} = ${(100 * top / Math.max(1, all)).toFixed(1)} %`);
  if (R2.alle) console.log(`   R2 (Modul): ${R2.akkorde} Akkorde, ${R2.fix} auf den Verzeichnis-Griff gesetzt, ${R2.rest} blieben anders (nicht spielbar oder zu unbequem); am Ende im Verzeichnis-Griff: ${R2.ende} von ${R2.alle} = ${(100 * R2.ende / R2.alle).toFixed(1)} %`); }
for (const r of rows.slice(0, A.includes('--detail') ? 60 : 15)) console.log(`   ${r[0].padEnd(24)} in ${String(r[1]).padStart(3)} Songs, ${r[2]} verschiedene Griffe: ${r[4]}`);
if (A.includes('--detail')) repEx.forEach(x => console.log('   ' + x));
