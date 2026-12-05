// Spielt eine Diagnose-Aufnahme (.ktd.gz) durch scanCore/finishScan aus einer App-Datei (index.html) – ohne Browser.
// usage: node replay_node.js APP.html AUFNAHME.ktd.gz OUT.json [--dbg EXPR] [--set NAME=VALUE ...]
const fs = require('fs'), zlib = require('zlib');
function loadApp(appPath, flags, env) {
  const html = fs.readFileSync(appPath, 'utf8');
  const a = html.indexOf('/* ================= Video → Noten (Synthesia-Videos)');
  const b = html.indexOf('// --- MIDI writer');
  if (a < 0 || b < 0) throw new Error('Marken nicht gefunden');
  let code = html.slice(a, b);
  // zweites Stück: Tastatursuche wie am Handy (tryKeyboard, restColors, cropBars) – für das Nachspielen mit der AKTUELLEN Tastaturerkennung
  const c = html.indexOf('// a row well above the keyboard where only the falling bars are'), d = html.indexOf('// "blocked" = practically no bright pixel');
  const has2 = c > 0 && d > c; if (has2) code += '\n' + html.slice(c, d);
  const win = Object.assign({}, flags || {});
  if (typeof globalThis.ImageData === 'undefined') globalThis.ImageData = class { constructor(w, h) { this.width = w; this.height = h; this.data = new Uint8ClampedArray(w * h * 4); } };
  const fn = new Function('window', 'scanRows', 'scanDet', 'scanFrames', 'ytp', 'toast', 'performance',
    code + '\n;return {SCAN,scanCore,finishScan,finishCore,rgb2hsv,lum,laneBars,detectKeys,findKeyboardRows,keyLayout,hueDist,estBD:(typeof estBD==="function"?estBD:null)' + (has2 ? ',tryKeyboard,restColors,cropBars,KB_RES_MAX' : '') + ',handColors:(typeof handColors==="function"?handColors:null),tb:(typeof tbPush==="function"?{tbInit,tbPush,tbReset,TB,scanFrame,scanFlush}:null),farLead:(typeof farLead==="function"?farLead:null),seamFind:(typeof seamFind==="function"?seamFind:null),seamFindFar:(typeof seamFindFar==="function"?seamFindFar:null),seamFlat:(typeof seamFlat==="function"?seamFlat:null),laneFlat:(typeof laneFlat==="function"?laneFlat:null)};');
  const api = fn(win, {yA: 0.8, yB: 0.92}, null, null, (env && env.ytp) || null, () => {}, (env && env.performance) || {now: () => Date.now()});
  api.window = win; return api;
}
function loadKtd(path) {
  let raw = fs.readFileSync(path);
  if (raw.slice(0, 7).toString() === 'KTDIAG1') raw = Buffer.from(raw.slice(raw.indexOf(10) + 1).toString().trim(), 'base64');
  if (raw[0] === 0x1f && raw[1] === 0x8b) raw = zlib.gunzipSync(raw, {maxOutputLength: 2 ** 31 - 1});
  if (raw.slice(0, 4).toString() !== 'KTD1') throw new Error('keine Diagnose-Datei');
  const hl = raw.readUInt32LE(4), meta = JSON.parse(raw.slice(8, 8 + hl).toString('utf8'));
  const fsz = 32 + meta.w * meta.n * 3, frames = [];
  for (let p = 8 + hl; p + fsz <= raw.length; p += fsz) {
    const f = raw.readDoubleLE(p + 16);
    frames.push({t: raw.readDoubleLE(p), vt: raw.readDoubleLE(p + 8), f, st: raw.readDoubleLE(p + 24), o: p + 32});
  }
  if (meta.delta) { // seit v5.94: jedes Bild als Differenz zum vorigen gespeichert (das erste roh) → an Ort und Stelle zurückrechnen
    const L = fsz - 32;
    for (let i = 1; i < frames.length; i++) { const a = frames[i].o, b = frames[i - 1].o; for (let j = 0; j < L; j++) raw[a + j] = (raw[a + j] + raw[b + j]) & 255; }
  }
  return {meta, frames, raw};
}
// Seit v5.94 bestimmt die App die Videozeit jedes Bildes neu (Zeitbasis tbPush: Aufnahmezeit + robuster Versatz). Hier wird dieselbe Rechnung der App-Datei auf die
// aufgenommenen Paare (Aufnahmezeit t, YouTube-Zeit vt, Zustand st) angewendet – so zeigt die Messung, was diese App-Fassung aus derselben Aufnahme gemacht hätte.
// Abspieltempo: neue Aufnahmen bringen es mit (meta.rates); bei alten wird es aus der gespeicherten Zeit f erschlossen (Tastatur-Prüfung am Anfang läuft mit 0,25×;
// nach jedem Neubeginn der alten Zeitkarte ist f = vt, daran sind die Abschnitte zu erkennen).
function inferRates(frames) {
  const segs = []; let cur = null;
  for (let i = 0; i < frames.length; i++) { const fr = frames[i]; if (Number.isNaN(fr.f)) { cur = null; continue; }
    if (!cur || (fr.f === fr.vt && !(i > 0 && frames[i - 1].f === frames[i - 1].vt))) { cur = []; segs.push(cur); } cur.push(i); }
  const out = []; let last = 1;
  for (const s of segs) { let r = last;
    if (s.length >= 8) { const v = [], g = Math.max(4, Math.min(20, s.length >> 1)); /* Steigung der YouTube-Zeit gegen die Aufnahmezeit (Paare im Abstand g Bilder, Median) */
      for (let j = 0; j + g < s.length; j += Math.max(1, g >> 2)) { const a = frames[s[j]], b = frames[s[j + g]], dt = (b.t - a.t) / 1000; if (dt > 0.05) v.push((b.vt - a.vt) / dt); }
      if (v.length) { v.sort((x, y) => x - y); const m = v[v.length >> 1]; r = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2].reduce((p, c) => Math.abs(c - m) < Math.abs(p - m) ? c : p, 1); } }
    if (!out.length || out[out.length - 1][1] !== r) out.push([frames[s[0]].t, r]); last = r; }
  return out.length ? out : [[frames.length ? frames[0].t : 0, 1]];
}
function retimeApp(api, rec) {
  if (!api.tb || api.window.TB_OLD === true) return null;
  const {tbInit, tbPush, tbReset} = api.tb, fr = rec.frames, rates = (rec.meta.rates && rec.meta.rates.length) ? rec.meta.rates : inferRates(fr);
  let ri = 0; tbInit(rates[0][1]);
  for (const f of fr) {
    if (Number.isNaN(f.f) || (f.st !== 1 && f.st !== -2)) { tbReset(); f.f = NaN; continue; }
    while (ri + 1 < rates.length && f.t >= rates[ri + 1][0]) ri++;
    tbPush(f, rates[ri][1]); // setzt f.f, sobald das Bild aus der Schlange kommt (dasselbe Objekt)
  }
  tbReset();
  return rates;
}
// Tastatur mit der Erkennung der App-Datei neu aus dem Fundbild bestimmen (wie am Handy: tryKeyboard → keyLayout → restColors mit Fundbild + letzten 5 Suchbildern).
// Die Ruhefarben werden an den AUFGENOMMENEN Zeilen gelesen (die Pixelzeilen der Aufnahme liegen dort).
function relayout(api, rec, dir) {
  if (!api.tryKeyboard || !fs.existsSync(dir + '/raw/index.json')) return null;
  const idx = JSON.parse(fs.readFileSync(dir + '/raw/index.json', 'utf8')), imgs = {};
  for (const it of idx) { const im = new ImageData(it.w, it.h); im.data.set(fs.readFileSync(`${dir}/raw/${it.name}.rgba`)); im.t = it.t; imgs[it.name] = im; }
  if (!imgs.still) return null;
  const t = api.tryKeyboard(imgs.still); if (!t || !t.det || t.n > 87 || t.det.res > api.KB_RES_MAX) return null;
  const keys = api.keyLayout(t.det, 0); if (!keys.length) return null;
  const rows = rec.meta.scanRows || t.rows, fr = idx.filter(i => i.name !== 'still').map(i => imgs[i.name]);
  api.restColors(keys, [imgs.still, ...fr.slice(-5)], rows);
  return {keys, kw: t.det.w / t.det.W, rowsNew: t.rows, n: keys.length, res: t.det.res};
}
function replay(api, rec, opt) {
  opt = opt || {};
  const {SCAN, scanCore, finishScan} = api, M = rec.meta, w = M.w, raw = rec.raw;
  if (opt.layout) { M.keys = opt.layout.keys; M.kw = opt.layout.kw; }
  const keys = M.keys.map(k => ({...k}));
  Object.assign(SCAN, {oddR: [], normF: 0, gapMin: null, lrow: null, fi: 0, laneGap: null, laneBg: null, laneBgN: null, wov: null, keyPx: null, barDelay: null, kw: M.kw, fromFile: true, hole: false, lastF: null, on: true, keys, rest: null, state: null, lane: null, events: [], frames: 0, vtMap: [], lastVt: 0, scene: 0, cut: null, okF: 0, okT: null, oneColor: false, start: M.start || 0,
    stab: null, recal: 0, recalK: null, octV: null, dbg: null, laneBgc: null, sceneT: null, okS: null, adopted: null, preGhost: null, dbgZones: null, dbgChordAdd: null, dbgChordFix: null, dbgPreAdd: null, dK: null, handFix: null, firstNote: null, _zbg: null});
  if (opt.reset) opt.reset(SCAN);
  if (opt.live) { // wie am Handy: jedes Bild geht als base64 durch scanFrame (Schlange der Zeitbasis, Abspieltempo, Stillstand), am Ende scanFlush – opt.live = {ytp, rates, setRate}
    const L = w * M.n * 3, lv = opt.live; let ri = 0; lv.n = 0; api.tb.tbInit(lv.rates[0][1]); lv.setRate(lv.rates[0][1]);
    for (const fr of rec.frames) { if (!SCAN.on) break;
      while (ri + 1 < lv.rates.length && fr.t >= lv.rates[ri + 1][0]) { ri++; lv.setRate(lv.rates[ri][1]); }
      lv.ytp.st = fr.st; lv.ytp.vt = fr.vt;
      api.tb.scanFrame({t: fr.t, d: raw.slice(fr.o, fr.o + L).toString('base64'), w, n: M.n});
      // wie die App alle ~2 s: Noten-Vorschau (finishScan(true)) mitten im Lesen – sie darf am Endergebnis nichts ändern
      if (lv.preview && ++lv.n % lv.preview === 0 && SCAN.okT != null) { const sv = {bd: SCAN.barDelay, oc: SCAN.oneColor, fn: SCAN.firstNote, dbg: SCAN.dbg}; try { finishScan(true); } catch (e) { lv.err = String(e); } SCAN.barDelay = sv.bd; SCAN.oneColor = sv.oc; SCAN.firstNote = sv.fn; SCAN.dbg = sv.dbg; } }
    api.tb.scanFlush();
  } else for (const fr of rec.frames) {
    if (Number.isNaN(fr.f)) continue; if (!SCAN.on) break;
    const o = fr.o;
    scanCore((r, x) => { const i = o + (r * w + x) * 3; return [raw[i], raw[i + 1], raw[i + 2]]; }, w, M.n, fr.f);
  }
  SCAN.on = false;
  const notes = finishScan();
  return notes.map(n => [n.m, n.start, n.dur, n.hand]);
}
module.exports = {loadApp, loadKtd, replay, relayout, retimeApp, inferRates};
if (require.main === module) {
  const a = process.argv.slice(2), flags = {}; let dbg = null, lay = null;
  for (let i = a.length - 1; i >= 0; i--) { if (a[i] === '--set') { const [k, v] = a[i + 1].split('='); flags[k] = JSON.parse(v); a.splice(i, 2); } else if (a[i] === '--dbg') { dbg = a[i + 1]; a.splice(i, 2); } else if (a[i] === '--relayout') { lay = a[i + 1]; a.splice(i, 2); } }
  const api = loadApp(a[0], flags), rec = loadKtd(a[1]);
  const rates = retimeApp(api, rec);
  const oldN = rec.meta.keys.length, L = lay ? relayout(api, rec, lay) : null;
  const t0 = Date.now(), notes = replay(api, rec, {layout: L});
  const out = {notes, barDelay: api.SCAN.barDelay, okT: api.SCAN.okT, start: api.SCAN.start, firstNote: api.SCAN.firstNote, frames: rec.frames.length, ms: Date.now() - t0, keysOld: oldN, keysNew: L ? L.n : null, kbRes: L ? L.res : null, keyLo: api.SCAN.keys[0].m, rates};
  if (dbg) out.dbg = (new Function('SCAN', 'api', 'return (' + dbg + ')'))(api.SCAN, api);
  fs.writeFileSync(a[2], JSON.stringify(out));
}
