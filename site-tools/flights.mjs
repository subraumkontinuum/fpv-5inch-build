// Flights for the Blackbox tab: turns raw .BBL logs into data/flights/<id>.json and an index. The raw logs stay on the PC (size, and GPS positions).
// It runs the page's own code (decoder, analysis, report), so the list shows exactly what the page would show for the log itself.
//   node site-tools/flights.mjs LOG.BBL [LOG2.BBL ...]        adds them; notes and quads come from data/flights/names.json
//   node site-tools/flights.mjs --check                        index and files fit together, and no position is in them
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), DIR = path.join(ROOT, 'data/flights'), page = fs.readFileSync(path.join(ROOT, 'tools/live_telemetry.html'), 'utf8');
const script = id => page.match(new RegExp(`<script id="${id}">([\\s\\S]*?)</script>`))[1], from = page.indexOf('function bblFrames(d) {'), to = page.indexOf('\n}\n', from) + 3;
const names = JSON.parse(fs.readFileSync(path.join(DIR, 'names.json'), 'utf8')), args = process.argv.slice(2);
const summary = R => ({id: R.id, date: R.date, quad: R.quad, what: R.what, flyTime: R.flyTime, hoverThr: R.hoverThr, vStart: R.vStart, vMin: R.vMin, aFly: R.aFly, front: R.cg ? R.cg.fb : null, warn: R.warn.filter(w => w[0] !== 'ok').length});
const read = () => fs.readdirSync(DIR).filter(f => /\.json$/.test(f) && !/^(index|names)\.json$/.test(f)).map(f => JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8')));
const index = () => ({schema: 1, flights: read().map(summary).sort((a, b) => b.date.localeCompare(a.date) || b.what.localeCompare(a.what, undefined, {numeric: true}))}), text = o => JSON.stringify(o, null, 1) + '\n';
if (args[0] === '--check') {
  const bad = [], F = read(); if (fs.readFileSync(path.join(DIR, 'index.json'), 'utf8') !== text(index())) bad.push('index.json is old: run it again');
  for (const f of fs.readdirSync(DIR)) { const t = fs.readFileSync(path.join(DIR, f), 'utf8'); if (/"(lat|lon|GPS_coord|home|sats)"|GPS_coord/.test(t)) bad.push(f + ' holds a position'); }
  for (const R of F) { if (!R.curves || R.curves.x.length !== R.curves.volt.length || R.curves.mot.length !== 4) bad.push(R.id + ': curves'); if (!R.replay || R.replay.t.length < 10) bad.push(R.id + ': no replay'); if (!R.quad || !R.what) bad.push(R.id + ': no name'); }
  console.log(bad.length ? bad.join('\n') : `flights ok: ${F.length}, ${(F.reduce((a, f) => a + f.flyTime, 0) / 60).toFixed(1)} minutes in the air`); process.exit(bad.length ? 1 : 0); }
const {BBL, BBA, BBR} = new Function('window', `const D2R = Math.PI / 180, PRED = {k: 0.35}; ${script('bbl-decoder')}; ${script('bbl-analysis')}; ${page.slice(from, to)}; ${script('bbl-report')}; return {BBL, BBA, BBR};`)({});
for (const file of args) {
  const u8 = new Uint8Array(fs.readFileSync(file)), name = path.basename(file).replace(/^[0-9a-f]{8}-/, '').replace(/^_NEW_/, ''), key = Object.keys(names).find(k => name.includes(k)); if (!key) { console.log(`${name}: add it to names.json first`); continue; }
  const N = names[key]; const parts = BBL.split(u8); parts.forEach(([a, b], i) => {
    if (b - a < 100e3 || (N.skip || []).includes(i + 1)) return; let R; try { const d = BBL.open(u8, parts, i, {cols: BBA.COLS.concat('baroAlt')}); R = BBR.make(d, BBA.analyse(d), {file: name, log: i + 1, more: {quad: N.quad, what: (N.logs || {})[i + 1] || N.what.replace('#', i + 1)}}); } catch (e) { console.log(`log ${i + 1}: ${e.message}`); return; }
    if (R.empty || R.flyTime < 5) return; if (N.date && R.date.length < 11) R.date = N.date; delete R.file; fs.writeFileSync(path.join(DIR, R.id + '.json'), JSON.stringify(R) + '\n'); console.log(`${R.date}  ${R.quad}  ${R.what}  ${R.flyTime.toFixed(0)} s  ${(fs.statSync(path.join(DIR, R.id + '.json')).size / 1024).toFixed(0)} KB`); }); }
fs.writeFileSync(path.join(DIR, 'index.json'), text(index()));
