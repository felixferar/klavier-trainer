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
const live = {ytp, rates: recB.meta.rates && recB.meta.rates.length ? recB.meta.rates : R.inferRates(recB.frames), setRate: r => { globalThis.ytRate = r; }, preview: 90};
const notesB = R.replay(apiB, recB, {live});
const out = {frames: recA.frames.length, rates, notesA: notesA.length, notesB: notesB.length, sameNotes: JSON.stringify(notesA) === JSON.stringify(notesB), seen: seen.length};
// jedes Bild genau einmal, in der Reihenfolge der Aufnahme, mit derselben Zeit wie beim Nachspielen (Stillstand = NaN)
let order = seen.length === recA.frames.length, maxd = 0, nan = 0;
for (let i = 0; i < seen.length && order; i++) { if (seen[i][0] !== recA.frames[i].t) order = false; const a = fA[i], b = seen[i][1]; if (Number.isNaN(a) || Number.isNaN(b)) { if (!(Number.isNaN(a) && Number.isNaN(b))) order = false; else nan++; } else maxd = Math.max(maxd, Math.abs(a - b)); }
out.order = order; out.maxd = maxd; out.nan = nan; out.logB = apiB.tb.TB.log; out.previews = Math.floor(live.n / 90); out.previewErr = live.err || null;
if (!out.sameNotes) { const A = new Set(notesA.map(n => n.slice(0, 3).map(x => +(+x).toFixed(3)).join('/'))), B = new Set(notesB.map(n => n.slice(0, 3).map(x => +(+x).toFixed(3)).join('/'))); out.nurNachspielen = [...A].filter(x => !B.has(x)).slice(0, 6); out.nurHandy = [...B].filter(x => !A.has(x)).slice(0, 6); }
console.log(JSON.stringify(out));
