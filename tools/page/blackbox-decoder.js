// Betaflight blackbox (.BBL / .BFL) decoder, written for this page (no libraries).
// Follows the format of blackbox_decode (betaflight/blackbox-tools): header lines, then I/P/S/G/H/E frames.
const BBL = (() => {
  const MARK = 'H Product:Blackbox flight data recorder by Nicholas Sherlock';
  const EV = {0: 'sync beep', 13: 'inflight adjustment', 14: 'logging resume', 15: 'disarm', 30: 'flight mode', 40: 'IMU failure', 255: 'log end'};
  const DISARM = ['arming disabled', 'failsafe', 'throttle timeout', 'sticks', 'switch', 'crash protection', 'runaway takeoff',
    'GPS rescue', 'serial command'];

  // split a file into logs (byte offsets)
  function split(u8) {
    const m = Array.from(MARK, c => c.charCodeAt(0)), starts = [];
    outer: for (let i = 0; i <= u8.length - m.length; i++) {
      if (u8[i] !== 72) continue;
      for (let j = 1; j < m.length; j++) if (u8[i + j] !== m[j]) continue outer;
      starts.push(i); i += m.length;
    }
    return starts.map((s, k) => [s, k + 1 < starts.length ? starts[k + 1] : u8.length]);
  }

  // header only (fast), for the log list
  function header(u8, start, end) {
    const h = {}, fieldDefs = {};
    let p = start;
    while (p < end && u8[p] === 72 && u8[p + 1] === 32) {               // "H "
      let q = p; while (q < end && u8[q] !== 10) q++;
      const line = String.fromCharCode.apply(null, u8.subarray(p + 2, q));
      const c = line.indexOf(':');
      if (c > 0) {
        const k = line.slice(0, c), v = line.slice(c + 1);
        const f = k.match(/^Field (\w) (\w+)$/);
        if (f) (fieldDefs[f[1]] = fieldDefs[f[1]] || {})[f[2]] = v.split(',');
        else h[k] = v;
      }
      p = q + 1;
    }
    return {h, defs: fieldDefs, dataStart: p};
  }

  function decode(u8, start, end, opts = {}) {
    let {h, defs, dataStart} = header(u8, start, end);
    if (opts.like) {                                          // header damaged: field list of another log of the same file; the data starts behind the last line of text
      ({h, defs} = header(u8, ...opts.like)); h = {...h, 'Log start datetime': ''}; for (let i = start + 80, e = Math.min(end, start + 16000); i < e; i++) if (u8[i - 1] === 10 && u8[i] === 72 && u8[i + 1] === 32) { let q = i; while (q < e && u8[q] >= 32 && u8[q] < 127) q++; if (u8[q] === 10) dataStart = q + 1; } }
    const num = (k, d) => (h[k] !== undefined && h[k] !== '' ? parseInt(h[k]) : d);
    const iInt = num('I interval', 32);
    let pNum = 1, pDen = 1;
    if (h['P interval']) { const m = h['P interval'].match(/(\d+)\/(\d+)/); if (m) { pNum = +m[1]; pDen = +m[2]; } else pDen = parseInt(h['P interval']) || 1; }
    const minthrottle = num('minthrottle', 1070), vbatref = num('vbatref', 4095);
    const motorOutput = (h['motorOutput'] || '').split(',').map(Number);
    const minmotor = isNaN(motorOutput[0]) ? minthrottle : motorOutput[0];
    const dataVersion = num('Data version', 2);

    const mk = t => {
      const d = defs[t]; if (!d || !d.name) return null;
      const n = d.name.length, z = new Array(n).fill(0);
      return {names: d.name, signed: (d.signed || z).map(Number), pred: (d.predictor || z).map(Number), enc: (d.encoding || z).map(Number)};
    };
    const I = mk('I'), S = mk('S'), G = mk('G'), Hh = mk('H');
    if (!I) throw new Error('no field definitions in this log');
    if (I.pred.length !== I.names.length || I.enc.length !== I.names.length) throw new Error('damaged header (field list does not match)');
    const P = {names: I.names, signed: I.signed, pred: (defs.P && defs.P.predictor || I.pred).map(Number), enc: (defs.P && defs.P.encoding || I.enc).map(Number)};
    const nI = I.names.length, idx = {}; I.names.forEach((n, i) => idx[n] = i);
    const sIdx = {}; if (S) S.names.forEach((n, i) => sIdx[n] = i);
    const gIdx = {}; if (G) G.names.forEach((n, i) => gIdx[n] = i);
    const iMotor0 = idx['motor[0]'] ?? -1, iTime = idx['time'] ?? 1, iIter = idx['loopIteration'] ?? 0;

    // ---- byte reading
    let p = dataStart;
    const rb = () => (p < end ? u8[p++] : (p++, -1));
    function ruvb() { let r = 0, s = 0; for (let i = 0; i < 5; i++) { const b = rb(); if (b < 0) return 0; r += (b & 0x7f) * Math.pow(2, s); if (!(b & 0x80)) return r >>> 0; s += 7; } return 0; }
    const rsvb = () => { const u = ruvb(); return (u % 2 ? -((u + 1) / 2) : u / 2) | 0; };
    const sx = (v, bits) => (v & (1 << (bits - 1))) ? v - (1 << bits) : v;
    function tag2_3s32(out) {
      let l = rb();
      switch (l >> 6) {
        case 0: out[0] = sx((l >> 4) & 3, 2); out[1] = sx((l >> 2) & 3, 2); out[2] = sx(l & 3, 2); break;
        case 1: out[0] = sx(l & 15, 4); l = rb(); out[1] = sx(l >> 4, 4); out[2] = sx(l & 15, 4); break;
        case 2: out[0] = sx(l & 63, 6); l = rb(); out[1] = sx(l & 63, 6); l = rb(); out[2] = sx(l & 63, 6); break;
        case 3: for (let i = 0; i < 3; i++) {
          switch (l & 3) {
            case 0: out[i] = sx(rb(), 8); break;
            case 1: { const a = rb(), b = rb(); out[i] = sx(a | (b << 8), 16); break; }
            case 2: { const a = rb(), b = rb(), c = rb(); out[i] = sx(a | (b << 8) | (c << 16), 24); break; }
            case 3: { const a = rb(), b = rb(), c = rb(), d = rb(); out[i] = (a | (b << 8) | (c << 16) | (d << 24)) | 0; break; }
          }
          l >>= 2;
        }
      }
    }
    function tag2_3svar(out) {
      let l = rb();
      switch (l >> 6) {
        case 0: out[0] = sx((l >> 4) & 3, 2); out[1] = sx((l >> 2) & 3, 2); out[2] = sx(l & 3, 2); break;
        case 1: { const b = rb(); out[0] = sx((l & 0x3e) >> 1, 5); out[1] = sx(((l & 1) << 4) | ((b & 0xf0) >> 4), 5); out[2] = sx(b & 15, 4); break; }
        case 2: { const b = rb(), c = rb(); out[0] = sx(((l & 0x3f) << 2) | ((b & 0xc0) >> 6), 8); out[1] = sx(((b & 0x3f) << 1) | ((c & 0x80) >> 7), 7); out[2] = sx(c & 0x7f, 7); break; }
        case 3: for (let i = 0; i < 3; i++) {
          switch (l & 3) {
            case 0: out[i] = sx(rb(), 8); break;
            case 1: { const a = rb(), b = rb(); out[i] = sx(a | (b << 8), 16); break; }
            case 2: { const a = rb(), b = rb(), c = rb(); out[i] = sx(a | (b << 8) | (c << 16), 24); break; }
            case 3: { const a = rb(), b = rb(), c = rb(), d = rb(); out[i] = (a | (b << 8) | (c << 16) | (d << 24)) | 0; break; }
          }
          l >>= 2;
        }
      }
    }
    function tag8_4s16(out) {
      let sel = rb(), nib = 0, buf = 0;
      for (let i = 0; i < 4; i++) {
        switch (sel & 3) {
          case 0: out[i] = 0; break;
          case 1: if (nib === 0) { buf = rb(); out[i] = sx(buf >> 4, 4); nib = 1; } else { out[i] = sx(buf & 15, 4); nib = 0; } break;
          case 2: if (nib === 0) out[i] = sx(rb(), 8); else { let c = (buf & 15) << 4; buf = rb(); c |= buf >> 4; out[i] = sx(c, 8); } break;
          case 3: if (nib === 0) { const a = rb(), b = rb(); out[i] = sx((a << 8) | b, 16); }
            else { const a = rb(), b = rb(); out[i] = sx(((buf & 15) << 12) | (a << 4) | (b >> 4), 16); buf = b; } break;
        }
        sel >>= 2;
      }
    }
    function tag8_8svb(out, n) {
      if (n === 1) { out[0] = rsvb(); return; }
      const hdr = rb();
      for (let i = 0; i < 8; i++) out[i] = (hdr & (1 << i)) ? rsvb() : 0;
    }

    // read raw (unpredicted) values for one frame definition
    const tmp = new Array(8).fill(0);
    function readRaw(def, raw) {
      const n = def.names.length;
      for (let i = 0; i < n;) {
        const e = def.enc[i];
        if (e === 0) { raw[i++] = rsvb(); }
        else if (e === 1) { raw[i++] = ruvb(); }
        else if (e === 3) { raw[i++] = -sx(ruvb() & 0x3fff, 14); }
        else if (e === 9) { raw[i++] = 0; }
        else if (e === 6) { let c = 1; while (i + c < n && c < 8 && def.enc[i + c] === 6) c++; tag8_8svb(tmp, c); for (let k = 0; k < c; k++) raw[i + k] = tmp[k]; i += c; }
        else if (e === 7) { tag2_3s32(tmp); for (let k = 0; k < 3 && i < n; k++) raw[i++] = tmp[k]; }
        else if (e === 10) { tag2_3svar(tmp); for (let k = 0; k < 3 && i < n; k++) raw[i++] = tmp[k]; }
        else if (e === 8) { if (dataVersion < 2) throw new Error('old TAG8_4S16'); tag8_4s16(tmp); for (let k = 0; k < 4 && i < n; k++) raw[i++] = tmp[k]; }
        else throw new Error('unknown encoding ' + e);
      }
    }

    // ---- state
    const shouldHave = f => ((f % iInt) + pNum - 1) % pDen < pNum;
    let prev = null, prev2 = null, lastIter = -1, lastTime = 0, home = [0, 0], slow = S ? new Array(S.names.length).fill(0) : null;
    let gpsPrev = G ? new Array(G.names.length).fill(0) : null;
    const slowRows = [], gps = [], events = [];
    // store only the wanted fields, as columns (keeps a 5-minute log at ~100 MB instead of ~1 GB)
    const want = (opts.cols || I.names).filter(n => n in idx);
    let cap = Math.max(1024, Math.round((end - dataStart) / 30)), n = 0;
    const colIdx = want.map(nm => idx[nm]);
    let cols = want.map(() => new Float32Array(cap));
    let tcol = new Float64Array(cap);
    const push = cur => {
      if (n === cap) {
        cap *= 2;
        cols = cols.map(c => { const x = new Float32Array(cap); x.set(c); return x; });
        const t2 = new Float64Array(cap); t2.set(tcol); tcol = t2;
      }
      for (let k = 0; k < colIdx.length; k++) cols[k][n] = cur[colIdx[k]];
      tcol[n++] = cur[iTime];
    };
    let frameNo = 0, corrupt = 0;
    const raw = new Array(nI).fill(0);

    function applyMain(def, isI, skipped) {
      const cur = new Array(nI);
      for (let i = 0; i < nI; i++) {
        let v = raw[i];
        const pr = def.pred[i];
        if (pr === 6) { cur[i] = prev[i] + skipped + 1; continue; }
        switch (pr) {
          case 0: break;
          case 1: v += prev ? prev[i] : 0; break;
          case 2: v += prev ? 2 * prev[i] - prev2[i] : 0; break;
          case 3: v += prev ? Math.trunc((prev[i] + prev2[i]) / 2) : 0; break;
          case 4: v += minthrottle; break;
          case 5: v += cur[iMotor0]; break;
          case 8: v += 1500; break;
          case 9: v += vbatref; break;
          case 11: v += minmotor; break;
        }
        cur[i] = def.signed[i] ? v | 0 : v >>> 0;
      }
      return cur;
    }

    while (p < end) {
      const t = u8[p];
      const at = p;
      p++;
      try {
        if (t === 73 || t === 80) {                         // I / P
          if (t === 80 && !prev) { corrupt++; continue; }
          readRaw(t === 73 ? I : P, raw);
          let skipped = 0;
          if (t === 80) { for (let f = lastIter + 1; !shouldHave(f) && skipped < 1e5; f++) skipped++; }
          const cur = applyMain(t === 73 ? I : P, t === 73, skipped);
          // sanity: time and iteration must move forward
          if (prev && (cur[iTime] < prev[iTime] || cur[iTime] - prev[iTime] > 1e7 || cur[iIter] < prev[iIter])) {
            prev = prev2 = null; corrupt++; continue;
          }
          if (t === 73) { prev2 = cur; } else { prev2 = prev; }
          prev = cur; lastIter = cur[iIter]; lastTime = cur[iTime];
          frameNo++; push(cur);
        } else if (t === 83 && S) {                         // S
          readRaw(S, slow); slowRows.push([lastTime].concat(slow));
        } else if (t === 72 && Hh) {                        // H (GPS home)
          const r = new Array(Hh.names.length); readRaw(Hh, r); home = [r[0], r[1]];
        } else if (t === 71 && G) {                         // G
          const r = new Array(G.names.length); readRaw(G, r);
          const out = r.map((v, i) => {
            switch (G.pred[i]) {
              case 7: return v + home[G.names[i] === 'GPS_coord[1]' ? 1 : 0];
              case 10: return v + lastTime;
              case 1: return v + gpsPrev[i];
              default: return v;
            }
          });
          gpsPrev = out; gps.push(out);
        } else if (t === 69) {                              // E
          const type = rb(), e = {type, name: EV[type] || 'event ' + type, time: lastTime};
          if (type === 0) e.data = {time: ruvb()};
          else if (type === 13) { const f = rb(); e.data = {func: f & 127, value: (f & 128) ? (rb(), rb(), rb(), rb(), 0) : rsvb()}; }
          else if (type === 14) e.data = {iter: ruvb(), time: ruvb()};
          else if (type === 15) { const r = ruvb(); e.data = {reason: r, text: DISARM[r] || String(r)}; }
          else if (type === 30) e.data = {flags: ruvb(), last: ruvb()};
          else if (type === 40) e.data = {code: ruvb()};
          else if (type === 255) { events.push(e); break; }
          else { corrupt++; p = at + 1; continue; }
          events.push(e);
        } else {
          corrupt++;                                        // resync on the next byte
        }
      } catch (err) { corrupt++; p = at + 1; prev = prev2 = null; }
    }
    const out = {}; want.forEach((nm, k) => out[nm] = cols[k].subarray(0, n));
    return {h, defs, I, S, G, idx, sIdx, gIdx, n, time: tcol.subarray(0, n), col: out, slowRows, gps, events, corrupt, iInt, pNum, pDen};
  }
  const whole = (u8, [a, b]) => { const D = header(u8, a, b).defs, I = D.I, P = D.P; return !!(I && P && I.name && [I.predictor, I.encoding, I.signed, P.predictor, P.encoding].every(x => x && x.length === I.name.length)); };
  // log i of a file; with a damaged header the nearest log whose header is whole lends its field list
  function open(u8, parts, i, opts = {}) {
    if (whole(u8, parts[i])) return decode(u8, ...parts[i], opts);
    const near = parts.map((_, k) => k).filter(k => k !== i && whole(u8, parts[k])).sort((a, b) => Math.abs(a - i) - Math.abs(b - i)).slice(0, 3);
    for (const k of near) { const d = decode(u8, ...parts[i], {...opts, like: parts[k]}); if (d.n > 200 && d.corrupt < d.n / 4) { d.lent = k + 1; return d; } }
    throw new Error('damaged header (field list does not match)'); }
  return {split, header, decode, open, DISARM};
})();
