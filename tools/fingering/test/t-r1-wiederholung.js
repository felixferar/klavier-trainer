// R1 (0.9.0, Felix 28.11.): derselbe Ton zweimal hintereinander (Einzeltöne, eine Hand) = derselbe Finger. Ohne Ausnahme –
// außer schneller als T.REPEAT_MIN (0,07 s), dann ist derselbe Finger körperlich unmöglich.
// Prüft alle Songs des Prüfstands (Handy-Scans, Kanal-MIDIs, Fly Me, Für Elise) und kleine Grundfälle.
'use strict';
const path = require('path'), F = require('../fingering.js'), { loadSongs } = require(path.join(__dirname, '..', '..', 'bench', 'fingerpruef.js'));
let fails = 0; const say = (ok, t) => { console.log((ok ? 'OK   ' : 'FEHL ') + t); if (!ok) fails++; };
const run = (ns, H) => F.computeHand(ns, { hand: H, profile: F.PROFILES.meine, style: 'einfach' });
// Grundfälle
{ const ns = [60, 62, 64, 64, 64, 62, 60, 60, 67, 67].map((m, i) => ({ midi: m, start: i * 0.4, dur: 0.35 })), r = run(ns, 'R');
  say(r.fingers[2] === r.fingers[3] && r.fingers[3] === r.fingers[4] && r.fingers[6] === r.fingers[7] && r.fingers[8] === r.fingers[9], `C D E E E D C C G G rechts: ${r.fingers.join('')}`); }
{ const ns = [48, 48, 55, 55, 52, 52, 48].map((m, i) => ({ midi: m, start: i * 0.5, dur: 0.45 })), r = run(ns, 'L');
  say(r.fingers[0] === r.fingers[1] && r.fingers[2] === r.fingers[3] && r.fingers[4] === r.fingers[5], `links C C G G E E C: ${r.fingers.join('')}`); }
{ const ns = [{ midi: 64, start: 0, dur: 2 }, { midi: 64, start: 3, dur: 1 }, { midi: 65, start: 4, dur: 0.3 }, { midi: 67, start: 4.3, dur: 0.3 }], r = run(ns, 'R');
  say(r.fingers[0] === r.fingers[1], `E (lang) … E nach 1 s Pause: ${r.fingers.join('')}`); }
// alle Songs
const W = 0.05; let n = 0, bad = 0, fast = 0; const ex = [];
for (const s of loadSongs()) for (const H of ['L', 'R']) {
  const ns = s.notes.filter(x => x.hand === H).sort((a, b) => a.start - b.start || a.midi - b.midi); if (ns.length < 2) continue;
  const r = run(ns.map(x => ({ midi: x.midi, start: x.start, dur: x.dur })), H);
  const G = []; for (let i = 0; i < ns.length; i++) { const g = G[G.length - 1]; if (g && ns[i].start - ns[g[0]].start <= W) g.push(i); else G.push([i]); }
  for (let k = 1; k < G.length; k++) { const a = G[k - 1], b = G[k]; if (a.length !== 1 || b.length !== 1 || ns[a[0]].midi !== ns[b[0]].midi) continue;
    const fa = r.fingers[a[0]], fb = r.fingers[b[0]]; if (!fa || !fb) continue;
    if (ns[b[0]].start - ns[a[0]].start < 0.07) { fast++; continue; } n++;
    if (fa !== fb) { bad++; if (ex.length < 5) ex.push(`${s.name} ${H} ${ns[a[0]].start.toFixed(2)} s`); } }
}
say(n > 5000 && bad === 0, `alle Songs: ${n} Tonwiederholungen, mit Fingerwechsel ${bad}${ex.length ? ' – ' + ex.join(', ') : ''} (schneller als 0,07 s, ausgenommen: ${fast})`);
console.log(`${fails ? 'FEHLER' : 'ALLES OK'}`);
process.exit(fails ? 1 : 0);
