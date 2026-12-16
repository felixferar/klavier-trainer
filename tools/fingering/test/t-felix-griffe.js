// Felix' eigene Griffe (Sprachgespräch 16.12.2026): so fühlt es sich für ihn richtig an.
// Jeder Fall ist eine kurze Stelle im App-Stil (computeHand, Profil „meine“, Stil „einfach“).
// Aufruf: node test/t-felix-griffe.js [--detail]
'use strict';
const F = require('../fingering.js');
const DETAIL = process.argv.includes('--detail');
let ok = 0, bad = 0;
// Noten: C4 = 60. Griffe: [[midis], dauer in s]
function seq(items) {
  let t = 0; const notes = [];
  for (const [ms, d] of items) { for (const m of [].concat(ms)) notes.push({ midi: m, start: t, dur: d * 0.95 }); t += d; }
  return notes;
}
function grips(notes, r) {
  const by = new Map();
  notes.forEach((n, i) => { const k = n.start.toFixed(3); if (!by.has(k)) by.set(k, []); by.get(k).push([n.midi, r.fingers[i]]); });
  return [...by.values()].map(g => g.sort((a, b) => a[0] - b[0]).map(x => x[1]).join(''));
}
function fall(name, hand, items, want) {
  const notes = seq(items);
  const r = F.computeHand(notes, { hand, profile: F.PROFILES.meine, style: 'einfach' });
  const g = grips(notes, r).join(' ');
  const good = want.split('|').includes(g);
  if (good) ok++; else bad++;
  console.log(`${good ? 'OK  ' : 'FEHL'} ${hand} ${name}: ${g}${good ? '' : '  (Felix: ' + want + ')'}`);
  if (DETAIL && !good) notes.forEach((n, i) => console.log('      ', n.midi, r.fingers[i], r.explain ? r.explain(i) : ''));
}
const C4 = 60, D4 = 62, E4 = 64, F4 = 65, G4 = 67, A4 = 69, H4 = 71, C5 = 72, D5 = 74, E5 = 76;
const Fis4 = 66, Cis5 = 73;
const C3 = 48, D3 = 50, E3 = 52, G3 = 55, A3 = 57, H2 = 47, C2 = 36, G2 = 43, E2 = 40, A2 = 45, C3b = 48;
const q = 0.4; // ruhiges Tempo, wie beim Lernen

// ---- rechte Hand ----
// Dreiklang eng mit inneren Fingern, nächster Ton = nächster freier Finger
fall('Akkord C-E-G, dann A', 'R', [[[C4, E4, G4], 0.8], [A4, q]], '123 4');
// Akkordwechsel C-E-G → C-F-A bleibt bei 1-2-3
fall('Akkord C-E-G → C-F-A', 'R', [[[C4, E4, G4], 0.8], [[C4, F4, A4], 0.8]], '123 123');
// G – E(oben) – C: lieber spreizen mit inneren Fingern als kleiner Finger
fall('G, E oben, C', 'R', [[G4, q], [E5, q], [C5, q]], '1 3 2');
// fünf Töne hoch = fünf Finger
fall('E F G A H', 'R', [[E4, q], [F4, q], [G4, q], [A4, q], [H4, q]], '1 2 3 4 5');
// Lauf über 5 Töne hinaus: Daumenuntersatz nach dem Mittelfinger
fall('Lauf E bis D hoch', 'R', [[E4, 0.25], [F4, 0.25], [G4, 0.25], [A4, 0.25], [H4, 0.25], [C5, 0.25], [D5, 0.25]], '1 2 3 1 2 3 4');
// Lauf runter: 4-3-2-1, dann Mittelfinger über den Daumen
fall('Lauf D bis E runter', 'R', [[D5, 0.25], [C5, 0.25], [H4, 0.25], [A4, 0.25], [G4, 0.25], [F4, 0.25], [E4, 0.25]], '4 3 2 1 3 2 1');
// Oktavsprung: Daumen + kleiner Finger, zurück mit dem nächsten Finger
fall('C, C oben, E', 'R', [[C4, q], [C5, q], [E4, q]], '1 5 2|1 5 3');
// Terzen hoch ohne kleinen Finger: 1-3, 2-4, Hand rutscht, 1-3
fall('Terzen C-E, D-F, E-G', 'R', [[[C4, E4], 0.6], [[D4, F4], 0.6], [[E4, G4], 0.6]], '13 24 13|12 13 24');   // beides ohne kleinen Finger mit Fingerwechsel 1-3 ↔ 2-4
// schwarz-weiß-schwarz: Daumen weg von Schwarz
fall('Akkord Fis-A-Cis', 'R', [[[Fis4, A4, Cis5], 0.8]], '234');

// ---- linke Hand (tief → hoch geschrieben) ----
// Bass-Muster C – G – C: Hand bleibt liegen, kleiner Finger ganz unten
fall('C, G, C oben', 'L', [[C3, q], [G3, q], [C3 + 12, q]], '5 2 1');
// Grundton – Quinte – Oktave von F
fall('F, C, F oben', 'L', [[C3 - 7, q], [C3, q], [C3 + 5, q]], '5 2 1');
// a-Moll eng mit inneren Fingern
fall('Akkord A-C-E', 'L', [[[A2, C3, E3], 0.8]], '321');
// C-E-G → H-D-G: G bleibt auf dem Daumen, die anderen rutschen
fall('Akkord C-E-G → H-D-G', 'L', [[[C3, E3, G3], 0.8], [[H2, D3, G3], 0.8]], '321 321');
// weites Begleitmuster C – G – E(oben): 5 – 4 – 1
fall('C, G, E oben', 'L', [[C2, q], [G2, q], [E2 + 12, q]], '5 4 1|5 2 1');   // er: 5-4-1 „passt fast“; 5-2-1 ist dieselbe Idee mit weniger Spreizung

console.log(`\n${ok} OK, ${bad} FEHL`);
process.exitCode = bad ? 1 : 0;
