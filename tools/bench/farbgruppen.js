// v5.85: Hände nach Farbe (handColors). Felix 28.11.: „Sobald zwei Farben sind, sind es unterschiedliche Hände. Eine Hand kann aber pink UND lila haben,
// die andere rot UND dunkelrot.“ Echte Songs mit bekannten Händen bekommen künstliche Farben (wie in Synthesia: helle Farbe auf weißen, dunkle auf schwarzen Tasten),
// dann muss handColors die Hände genau so zurückgeben. usage: python3 tools/bench/farbgruppentest.py web/index.html (oder: node tools/bench/farbgruppen.js web/index.html) web/index.html
const path = require('path');
const {loadApp} = require(path.join(__dirname, 'schnell', 'replay_node.js'));
const api = loadApp(process.argv[2] || path.join(__dirname, '..', '..', 'web', 'index.html'), {});
const D = require(path.join(__dirname, 'fixtures', 'echte_songs.json'));
const W = new Set([0, 2, 4, 5, 7, 9, 11]);
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(2 * Math.PI * rnd());
// Farbe je (Hand, Tastenart): [weiß, schwarz]
const CASES = {
  'Felix: links pink+lila, rechts rot+dunkelrot': {L: [325, 280], R: [3, 352]},
  'vertauscht: links rot+dunkelrot, rechts pink+lila': {L: [3, 352], R: [325, 280]},
  'Synthesia: links hell-/dunkelblau, rechts hell-/dunkelgrün': {L: [205, 222], R: [95, 110]},
  'gleicher Farbton je Hand (hell/dunkel): blau / grün': {L: [212, 212], R: [88, 88]},
  'nahe Farben ohne Variante (0iqb): orange-rot / orange': {L: [14, 15], R: [26, 26]},
  'links lila+pink (dunkel = pink!), rechts türkis+blau': {L: [280, 320], R: [175, 205]},
};
const ONE = {
  'eine Hand, zwei Töne (pink weiß, lila schwarz)': [325, 280],
  'eine Hand, rot + dunkelrot': [3, 352],
  'eine Farbe mit Streuung': [130, 136],
};
let fails = 0; const say = (ok, t) => { console.log((ok ? 'OK   ' : 'FEHL ') + t); if (!ok) fails++; };
const mk = (song, col) => song.map(([m, s, d, h]) => {const c = col(h, !W.has(m % 12)); return {m, start: s, end: s + d, hue: c == null ? null : ((c + gauss() * 1.5) % 360 + 360) % 360, truth: h};});
for (const [name, c] of Object.entries(CASES)) {
  let tot = 0, bad = 0, two = 0, n = 0, worst = '';
  for (const [sid, song] of Object.entries(D)) {
    if (!song.some(x => x[3] === 'L') || !song.some(x => x[3] === 'R')) continue;
    const ev = mk(song, (h, bl) => c[h][bl ? 1 : 0]);
    const r = api.handColors(ev); n++; if (r.two) two++;
    let b = 0; for (const e of ev) { const g = r.of.get(e); if (g == null) continue; tot++; if ((g === 1 ? 'L' : 'R') !== e.truth) b++; }
    bad += b; if (b) worst += ` ${sid}:${b}`;
  }
  say(two === n && bad <= tot * 0.005, `${name}: zwei Hände in ${two}/${n} Songs, falsche Hand ${bad} von ${tot}${worst}`);
}
for (const [name, c] of Object.entries(ONE)) {
  let two = 0, n = 0;
  for (const [sid, song] of Object.entries(D)) { const ev = mk(song, (h, bl) => c[bl ? 1 : 0]); const r = api.handColors(ev); n++; if (r.two) two++; }
  say(two === 0, `${name}: einfarbig in ${n - two}/${n} Songs`);
}
process.exit(fails ? 1 : 0);
