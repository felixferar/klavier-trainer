// v5.94: Der Weg am Handy (scanFrame → Schlange der Zeitbasis → scanOne → scanCore, am Ende scanFlush) muss dieselben Bildzeiten und dieselben Noten liefern
// wie das Nachspielen (retimeApp + scanCore). usage: node zeitbasis_live.js APP.html AUFNAHME.ktd.gz
const R = require('./replay_node.js');
const [app, diag] = process.argv.slice(2);
// 1) Nachspielen
const apiA = R.loadApp(app, {}), recA = R.loadKtd(diag), rates = R.retimeApp(apiA, recA), notesA = R.replay(apiA, recA, {});
const fA = recA.frames.map(f => f.f);
// 2) wie am Handy
const ytp = {st: 1, vt: 0, getPlayerState() { return this.st; }, getCurrentTime() { return this.vt; }};
const seen = []; globalThis.diagFrame = (raw, t, vt, st, f) => { seen.push([t, f]); }; globalThis.ytRate = 1; globalThis.nat = () => Promise.resolve({ok: true});
const apiB = R.loadApp(app, {}, {ytp}), recB = R.loadKtd(diag);
const notesB = R.replay(apiB, recB, {live: {ytp, rates: R.inferRates(recB.frames).length && !recB.meta.rates ? R.inferRates(recB.frames) : recB.meta.rates, setRate: r => { globalThis.ytRate = r; }}});
const out = {frames: recA.frames.length, rates, notesA: notesA.length, notesB: notesB.length, sameNotes: JSON.stringify(notesA) === JSON.stringify(notesB), seen: seen.length};
// jedes Bild genau einmal, in der Reihenfolge der Aufnahme, mit derselben Zeit wie beim Nachspielen (Stillstand = NaN)
let order = seen.length === recA.frames.length, maxd = 0, nan = 0;
for (let i = 0; i < seen.length && order; i++) { if (seen[i][0] !== recA.frames[i].t) order = false; const a = fA[i], b = seen[i][1]; if (Number.isNaN(a) || Number.isNaN(b)) { if (!(Number.isNaN(a) && Number.isNaN(b))) order = false; else nan++; } else maxd = Math.max(maxd, Math.abs(a - b)); }
out.order = order; out.maxd = maxd; out.nan = nan; out.logB = apiB.tb.TB.log;
console.log(JSON.stringify(out));
