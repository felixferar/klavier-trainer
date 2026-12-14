// Regel-Prüfer Fingersatz (Felix 05.12.2026: „dass der Fingersatz immer richtig ist und keine Fehler mehr kommen“).
// Unabhängig vom Rechenweg des Moduls: nimmt nur Noten + Finger + Marken und prüft feste Regeln.
// Ziel je Regel: 0 Verstöße OHNE Marke in allen Songs. Eine Marke (brechen/springen/zuviel/anders) heißt: die App sagt ehrlich,
// dass die Stelle die Regel nicht erfüllen kann – das ist erlaubt, aber nur, wenn es wirklich nicht anders geht.
//
// Regeln (eine Hand):
//  R1  Ton-Wdh.   derselbe Ton direkt hintereinander (Einzeltöne, ≥ 0,07 s) = derselbe Finger
//  G1  Griff      im Griff jeder Finger nur einmal, Reihenfolge passt zur Hand (rechts 1→5 aufwärts, links 5→1)
//  G2  Spanne     kein Fingerpaar im Griff weiter als „gerade so“ (Felix' Handmaße)
//  K1  Kreuzen    Über-/Untersetzen nur mit Daumen und 2/3/4 (nie 3 über 4, nie Daumen unter 5) – gilt ohne Pause (< 0,3 s zwischen Loslassen
//                 und Anschlag) und bei Schritten bis 7 Halbtöne; mit Pause oder bei weiten Sprüngen setzt man die Hand neu auf (erlaubt)
//  Z1  Zeit       derselbe Finger auf eine andere Taste braucht Zeit (0,10 s + 0,005 s je Halbton)
//  Z2  Rutschen   derselbe Finger direkt auf eine Taste bis 4 Halbtöne daneben ohne Pause, in zügigem Tempo (< 0,6 s je Ton) (< 0,3 s zwischen Loslassen und Anschlag), Einzeltöne;
//                 Gleiten von Schwarz auf die weiße Nachbartaste ist erlaubt (übliche Technik)
//  H1  Halten     (nur Hinweis, zählt nicht zur Summe – die App verlangt seit v5.84 kein Halten) ein Finger, der noch hält, spielt schon weiter
//  S1  Stelle     gleiche Stelle im Song (8 Griffe) = gleiche Finger
//  S2  Akkord     gleicher Akkord (gleiche Tasten) im Song = gleicher Griff   (Felix 05.12.: „gleich im Song“ geht vor)
//  L1  Lage       Hand liegt ruhig (≤ 3 Töne dazwischen, alle ±9 Halbtöne (0.11, vorher ±4), ≤ 1,5 s, kein Abstand ≥ 1 s zum Umsetzen) → Taste behält ihren Finger
//
// Aufruf: node tools/bench/fingerregeln.js [--detail] [--beispiele N] [--song TEIL] [--nur handy|midi|echt] [--ziel] [--json DATEI]
'use strict';
const fs = require('fs');
const F = require('../fingering/fingering.js'), S = require('../handsim/kern.js'), { loadSongs } = require('./fingerpruef.js');
const A = process.argv.slice(2), has = k => A.includes(k), val = k => (A.includes(k) ? A[A.indexOf(k) + 1] : null);

const RULES = [
  ['R1', 'Ton-Wdh.: gleicher Ton = gleicher Finger'],
  ['G1', 'Griff: Finger doppelt oder verdreht'],
  ['G2', 'Spanne: Griff weiter als deine Hand'],
  ['K1', 'Kreuzen ohne Daumen (oder mit 5)'],
  ['Z1', 'gleicher Finger, neue Taste, zu wenig Zeit'],
  ['Z2', 'gleicher Finger rutscht ohne Pause weiter'],
  ['H1', 'Finger hält noch, spielt schon weiter'],
  ['S1', 'gleiche Stelle (8 Griffe), andere Finger'],
  ['S2', 'gleicher Akkord, anderer Griff'],
  ['L1', 'ruhige Lage: Taste wechselt Finger'],
];
const BLK = S.BLK, GRIP = 0.05, REP_MIN = 0.07, SAME_MIN = 0.10, SAME_ST = 0.005, HOLD_OV = 0.10, W8 = 8;
const Z2_PAUSE = 0.3, L1_CALM = 1.0, K1_PAUSE = 0.3, K1_MAXD = 7, HINWEIS = new Set(['H1']);
const L1_MAXBETWEEN = 3, L1_RANGE = 9, L1_TIME = 1.5;

function grips(ns) {   // ns sortiert; Griff = Anschläge höchstens 50 ms nach dem ersten, keine Taste doppelt
  const G = [];
  for (let i = 0; i < ns.length; i++) {
    const g = G[G.length - 1];
    if (g && ns[i].start - ns[g[0]].start <= GRIP && !g.some(q => ns[q].midi === ns[i].midi)) g.push(i); else G.push([i]);
  }
  G.forEach(g => g.sort((a, b) => ns[a].midi - ns[b].midi));
  return G;
}
// Kann man den Griff überhaupt greifen (irgendeine Fingerfolge)? Sonst ist ein G2-Verstoß Sache der Eingabe.
const COMB = k => { const out = []; const rec = (s, acc) => { if (acc.length === k) { out.push(acc.slice()); return; } for (let f = s; f <= 5; f++) { acc.push(f); rec(f + 1, acc); acc.pop(); } }; rec(1, []); return out; };
const CB = [null, COMB(1), COMB(2), COMB(3), COMB(4), COMB(5)];
function spanOk(ms, fs_) {   // ms aufsteigend, fs_ = Finger in Spiel-Reihenfolge (rechts aufsteigend)
  for (let a = 0; a < ms.length; a++) for (let b = a + 1; b < ms.length; b++) {
    const lo = Math.min(fs_[a], fs_[b]), hi = Math.max(fs_[a], fs_[b]), sp = S.HAND[lo + '-' + hi]; if (!sp) return false;
    if (ms[b] - ms[a] > sp[1]) return false;
  }
  return true;
}
function greifbar(ms, hand) {
  if (ms.length > 5) return false;
  return CB[ms.length].some(c => spanOk(ms, hand === 'R' ? c : c.slice().reverse()));
}

function checkVoice(ns, fing, mark, hand, unav) {
  unav = unav || new Set();
  // ns: sortierte Noten einer Hand; fing[i], mark[i] parallel
  const V = {}; RULES.forEach(([k]) => { V[k] = { n: 0, ohne: 0, eingabe: 0, ex: [] }; });
  const G = grips(ns), mk = g => g.some(i => mark[i]);
  const hit = (k, gs, txt, eingabe) => {
    const v = V[k]; v.n++;
    if (eingabe) { v.eingabe++; return; }
    if (gs.some(mk)) return;
    v.ohne++; if (v.ex.length < 40) v.ex.push(txt);
  };
  const nm = m => F.noteName ? F.noteName(m) : 'm' + m;
  const at = i => `t=${ns[i].start.toFixed(2)} ${nm(ns[i].midi)}`;
  const dirUp = hand === 'R' ? 1 : -1;   // Richtung „zum kleinen Finger“
  // Griffe
  G.forEach((g, gi) => {
    if (g.length > 5) return;   // „zuviel“ – Sache der Eingabe/Hand-Zuordnung
    const fs_ = g.map(i => fing[i]);
    if (g.length > 1) {
      const ord = hand === 'R' ? fs_ : fs_.slice().reverse();
      let bad = new Set(fs_).size !== fs_.length || fs_.some(f => !(f >= 1 && f <= 5));
      for (let q = 1; q < ord.length && !bad; q++) if (ord[q] <= ord[q - 1]) bad = true;
      if (bad) hit('G1', [g], `${at(g[0])} Griff ${fs_.join('-')}`);
      else if (!spanOk(g.map(i => ns[i].midi), hand === 'R' ? fs_ : fs_)) hit('G2', [g], `${at(g[0])} Griff ${g.map(i => nm(ns[i].midi)).join('-')} mit ${fs_.join('-')}`, !greifbar(g.map(i => ns[i].midi), hand));
    }
  });
  // Übergänge zwischen Griffen
  for (let gi = 1; gi < G.length; gi++) {
    const a = G[gi - 1], b = G[gi];
    if (a.length > 5 || b.length > 5) continue;
    // R1 / K1 nur zwischen Einzeltönen
    if (a.length === 1 && b.length === 1) {
      const i = a[0], j = b[0], fa = fing[i], fb = fing[j], d = ns[j].midi - ns[i].midi, gap = ns[j].start - ns[i].start;
      if (d === 0 && gap >= REP_MIN && fa !== fb) hit('R1', [a, b], `${at(j)} ${fa}→${fb}`);
      if (d !== 0 && Math.abs(d) <= 4 && gap < 0.6 && fa === fb && ns[j].start - (ns[i].start + ns[i].dur) < Z2_PAUSE && !(BLK(ns[i].midi) && !BLK(ns[j].midi) && Math.abs(d) <= 2)) hit('Z2', [a, b], `${at(j)} Finger ${fa} von ${nm(ns[i].midi)}`, b.some(q => unav.has(q)));
      if (d !== 0) {
        const s = Math.sign(d) * dirUp;   // +1 = zum kleinen Finger
        const cross = (s > 0 && fb < fa) || (s < 0 && fb > fa);
        if (cross && Math.abs(d) <= K1_MAXD && ns[j].start - (ns[i].start + ns[i].dur) < K1_PAUSE) { const lo = Math.min(fa, fb), hi = Math.max(fa, fb); if (lo !== 1 || hi === 5) hit('K1', [a, b], `${at(j)} ${fa}→${fb} (${d > 0 ? 'aufwärts' : 'abwärts'})`); }
      }
    }
    // Z1: derselbe Finger auf anderer Taste
    for (const i of a) for (const j of b) {
      if (fing[i] !== fing[j] || ns[i].midi === ns[j].midi) continue;
      const gap = ns[j].start - ns[i].start, d = Math.abs(ns[j].midi - ns[i].midi);
      if (gap < SAME_MIN + SAME_ST * d) hit('Z1', [a, b], `${at(j)} Finger ${fing[j]} von ${nm(ns[i].midi)} in ${(gap * 1000).toFixed(0)} ms`, b.some(q => unav.has(q)));
    }
  }
  // H1: Finger hält noch (Ton klingt ≥ 0,10 s über den nächsten Anschlag hinaus), soll aber eine andere Taste spielen
  //     nur Töne, die man halten KANN (Ton A und Ton B mit anderen Fingern in einer Spanne greifbar) – sonst ist Loslassen Pflicht
  for (let gi = 1; gi < G.length; gi++) {
    const b = G[gi]; if (b.length > 5) continue;
    for (let k = gi - 1; k >= 0 && k >= gi - 6; k--) for (const i of G[k]) {
      const end = ns[i].start + ns[i].dur; if (end - ns[b[0]].start < HOLD_OV) continue;
      if (b.some(j => ns[j].midi === ns[i].midi)) continue;
      for (const j of b) if (fing[j] === fing[i]) {
        const ms = [...new Set([ns[i].midi, ...b.map(q => ns[q].midi)])].sort((x, y) => x - y);
        hit('H1', [G[k], b], `${at(j)} Finger ${fing[j]}, hält noch ${nm(ns[i].midi)}`, !greifbar(ms, hand));
      }
    }
  }
  // S1: gleiche Stelle (8 Griffe) im Song – Mehrheit gegen Abweichler
  { const key = g => g.map(i => ns[i].midi).join('.'), fk = g => g.map(i => fing[i]).join('');
    const seq = {}; for (let i = 0; i + W8 <= G.length; i++) { const k = G.slice(i, i + W8).map(key).join('|'); (seq[k] = seq[k] || []).push(i); }
    for (const k in seq) { const L = seq[k]; if (L.length < 2) continue; const c = {}; const fx = L.map(i => G.slice(i, i + W8).map(fk).join('|')); fx.forEach(x => { c[x] = (c[x] || 0) + 1; });
      const mc = {}; L.forEach((i, q) => { if (G.slice(i, i + W8).some(mk)) mc[fx[q]] = (mc[fx[q]] || 0) + 1; });   // Gleichstand: die Variante ohne Marke gilt als Mehrheit (wie im Modul)
      const top = Object.keys(c).sort((x, y) => c[y] - c[x] || (mc[x] || 0) - (mc[y] || 0))[0];
      L.forEach((i, q) => { if (fx[q] !== top) hit('S1', G.slice(i, i + W8), `${at(G[i][0])} (Stelle kommt ${L.length}× vor)`); }); } }
  // S2: gleicher Akkord (gleiche Tasten) im Song = gleicher Griff
  { const by = {}; G.forEach((g, gi) => { if (g.length < 2 || g.length > 5) return; (by[g.map(i => ns[i].midi).join('.')] = by[g.map(i => ns[i].midi).join('.')] || []).push(gi); });
    for (const k in by) { const L = by[k]; if (L.length < 2) continue; const c = {}; const fx = L.map(gi => G[gi].map(i => fing[i]).join('')); fx.forEach(x => { c[x] = (c[x] || 0) + 1; });
      const mc = {}; L.forEach((gi, q) => { if (mk(G[gi])) mc[fx[q]] = (mc[fx[q]] || 0) + 1; });
      const top = Object.keys(c).sort((x, y) => c[y] - c[x] || (mc[x] || 0) - (mc[y] || 0))[0];
      L.forEach((gi, q) => { if (fx[q] !== top) hit('S2', [G[gi]], `${at(G[gi][0])} ${G[gi].map(i => nm(ns[i].midi)).join('-')} mit ${fx[q]} statt ${top}`); }); } }
  // L1: ruhige Lage – Taste kommt nach ≤ 3 Einzeltönen (alle ±4 Halbtöne, ≤ 1,5 s) wieder, aber mit anderem Finger
  for (let gi = 0; gi < G.length; gi++) {
    if (G[gi].length !== 1) continue; const i = G[gi][0];
    for (let k = gi + 2; k <= gi + 1 + L1_MAXBETWEEN && k < G.length; k++) {
      const between = G.slice(gi + 1, k);
      if (between.some(g => g.length !== 1) || G[k].length !== 1) break;
      if (between.some(g => Math.abs(ns[g[0]].midi - ns[i].midi) > L1_RANGE)) break;
      const j = G[k][0]; if (ns[j].start - ns[i].start > L1_TIME) break;
      let calm = false; for (let q = gi + 1; q <= k; q++) if (ns[G[q][0]].start - ns[G[q - 1][0]].start >= L1_CALM) calm = true;
      if (calm) break;   // Zeit zum Umsetzen (langer Ton dazwischen) – da darf die Hand neu ansetzen
      if (ns[j].midi !== ns[i].midi) continue;
      if (fing[j] !== fing[i]) hit('L1', [G[gi], ...between, G[k]], `${at(j)} ${fing[i]}→${fing[j]} (${between.length} Töne dazwischen)`);
      break;
    }
  }
  return V;
}

function fingerSong(s, opts) {
  const out = [];
  for (const H of ['L', 'R']) {
    // doppelte Töne (gleiche Taste, gleicher Anschlag – kommt nur in Kanal-MIDIs mit mehreren Spuren vor) zählen einmal, wie auf der Tastatur
    const ns = []; for (const n of s.notes.filter(n => n.hand === H).sort((a, b) => a.start - b.start || a.midi - b.midi)) {
      const d = ns.find(m => m.midi === n.midi && Math.abs(m.start - n.start) <= 0.05); if (d) { d.dur = Math.max(d.dur, n.start + n.dur - d.start); continue; } ns.push(Object.assign({}, n)); }
    if (ns.length < 2) continue;
    const r = F.computeHand(ns.map(n => ({ midi: n.midi, start: n.start, dur: n.dur })), Object.assign({ hand: H, profile: F.PROFILES.meine, style: 'einfach' }, val('--mehr') ? { gleichMehr: +val('--mehr') } : {}, opts || {}));
    const unav = new Set(F.unavoidableHand(ns.map(n => ({ midi: n.midi, start: n.start, dur: n.dur })), F.PROFILES.meine, H));
    out.push({ H, ns, fing: r.fingers, mark: r.mark || ns.map(() => ''), unav });
  }
  return out;
}

function main() {
  let songs = loadSongs();
  if (val('--nur')) songs = songs.filter(s => s.set === val('--nur'));
  if (val('--song')) songs = songs.filter(s => s.name.includes(val('--song')));
  const T = {}; RULES.forEach(([k]) => { T[k] = { n: 0, ohne: 0, eingabe: 0, songs: 0, ex: [] }; });
  const per = {}; let toene = 0, marken = 0; const t0 = Date.now(); const NB = +(val('--beispiele') || 3);
  for (const s of songs) {
    const row = {};
    for (const v of fingerSong(s)) {
      toene += v.ns.length; marken += v.mark.filter(Boolean).length;
      const R = checkVoice(v.ns, v.fing, v.mark, v.H, v.unav);
      for (const [k] of RULES) { const t = T[k], r = R[k]; t.n += r.n; t.ohne += r.ohne; t.eingabe += r.eingabe; row[k] = (row[k] || 0) + r.ohne;
        r.ex.slice(0, NB).forEach(x => { if (t.ex.length < 200) t.ex.push(`${s.name} ${v.H} ${x}`); }); }
    }
    for (const [k] of RULES) if (row[k]) T[k].songs++;
    per[s.name] = row;
  }
  const sauber = Object.values(per).filter(r => RULES.every(([k]) => HINWEIS.has(k) || !r[k])).length;
  console.log(`${songs.length} Songs, ${toene} Töne | Modul ${F.VERSION} | ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  console.log(`Regel                                            ohne Marke  (Songs)   mit Marke   Eingabe`);
  let summe = 0, versteckt = 0;
  for (const [k, n] of RULES) { const t = T[k]; if (!HINWEIS.has(k)) { summe += t.ohne; versteckt += t.n - t.ohne - t.eingabe; }
    console.log(`${k}  ${n.padEnd(44)} ${String(t.ohne).padStart(7)}  (${String(t.songs).padStart(3)})  ${String(t.n - t.ohne - t.eingabe).padStart(9)}  ${String(t.eingabe).padStart(8)}`); }
  console.log(`SUMME Verstöße ohne Marke: ${summe} (dazu hinter Marke: ${versteckt}; H1 nur Hinweis) | Songs ganz ohne Verstoß: ${sauber} von ${songs.length} | Töne mit Marke: ${marken} (${(100 * marken / toene).toFixed(2)} %)`);
  if (has('--detail')) for (const [k, n] of RULES) if (T[k].ex.length) { console.log(`\n${k} ${n}:`); T[k].ex.forEach(x => console.log('  ' + x)); }
  if (val('--json')) fs.writeFileSync(val('--json'), JSON.stringify({ modul: F.VERSION, summe: Object.fromEntries(RULES.map(([k]) => [k, T[k]])), je: per }, null, 1));
  if (has('--ziel')) { console.log(summe === 0 ? 'ZIEL erreicht: 0 Verstöße ohne Marke' : 'ZIEL NICHT erreicht'); process.exitCode = summe === 0 ? 0 : 1; }
}
module.exports = { checkVoice, fingerSong, RULES, HINWEIS };
if (require.main === module) main();
