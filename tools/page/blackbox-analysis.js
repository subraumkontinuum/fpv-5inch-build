// Blackbox analysis: the numbers that docs/32-velox-flight-log-2026-12-27.md was written from, done in the browser.
const BBA = (() => {
  const COLS = ['rcCommand[0]', 'rcCommand[1]', 'rcCommand[2]', 'rcCommand[3]', 'setpoint[0]', 'setpoint[1]', 'setpoint[2]',
    'gyroADC[0]', 'gyroADC[1]', 'gyroADC[2]', 'gyroUnfilt[0]', 'gyroUnfilt[1]', 'gyroUnfilt[2]',
    'axisI[0]', 'axisI[1]', 'axisI[2]', 'vbatLatest', 'amperageLatest',
    'motor[0]', 'motor[1]', 'motor[2]', 'motor[3]', 'eRPM[0]', 'eRPM[1]', 'eRPM[2]', 'eRPM[3]'];
  const MOTOR = ['rear right', 'front right', 'rear left', 'front left'];   // Betaflight quad X numbering

  const median = a => { if (!a.length) return NaN; const s = Float64Array.from(a).sort(); return s[s.length >> 1]; };
  const pct = (a, q) => { if (!a.length) return NaN; const s = Float64Array.from(a).sort(); return s[Math.min(s.length - 1, Math.floor(q * s.length))]; };
  const mean = a => { let s = 0; for (const v of a) s += v; return a.length ? s / a.length : NaN; };
  const pick = (col, mask) => { const o = []; for (let i = 0; i < col.length; i++) if (mask[i]) o.push(col[i]); return o; };

  // in-place radix-2 FFT, returns power spectrum
  function fftPower(re) {
    const n = re.length, im = new Float64Array(n);
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit;
      if (i < j) { const t = re[i]; re[i] = re[j]; re[j] = t; }
    }
    for (let len = 2; len <= n; len <<= 1) {
      const ang = -2 * Math.PI / len, wr = Math.cos(ang), wi = Math.sin(ang);
      for (let i = 0; i < n; i += len) {
        let cr = 1, ci = 0;
        for (let k = 0; k < len / 2; k++) {
          const a = i + k, b = a + len / 2, tr = re[b] * cr - im[b] * ci, ti = re[b] * ci + im[b] * cr;
          re[b] = re[a] - tr; im[b] = im[a] - ti; re[a] += tr; im[a] += ti;
          const ncr = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = ncr;
        }
      }
    }
    const p = new Float64Array(n / 2);
    for (let i = 0; i < n / 2; i++) p[i] = re[i] * re[i] + im[i] * im[i];
    return p;
  }
  // Welch spectrum over the flying part, at most `maxSeg` windows
  function welch(col, mask, fs, N = 2048, maxSeg = 120) {
    const starts = [];
    for (let i = 0; i + N < col.length; i += N / 2) {
      let ok = true; for (let k = 0; k < N; k += 64) if (!mask[i + k]) { ok = false; break; }
      if (ok && mask[i + N - 1]) starts.push(i);
    }
    const step = Math.max(1, Math.floor(starts.length / maxSeg)), win = new Float64Array(N);
    for (let k = 0; k < N; k++) win[k] = 0.5 - 0.5 * Math.cos(2 * Math.PI * k / (N - 1));
    const acc = new Float64Array(N / 2); let cnt = 0;
    for (let s = 0; s < starts.length; s += step) {
      const i0 = starts[s], buf = new Float64Array(N); let m = 0;
      for (let k = 0; k < N; k++) m += col[i0 + k]; m /= N;
      for (let k = 0; k < N; k++) buf[k] = (col[i0 + k] - m) * win[k];
      const p = fftPower(buf); for (let k = 0; k < N / 2; k++) acc[k] += p[k]; cnt++;
    }
    for (let k = 0; k < N / 2; k++) acc[k] /= Math.max(1, cnt);
    return {f: Array.from({length: N / 2}, (_, k) => k * fs / N), p: acc, segments: cnt};
  }

  function analyse(d, opts = {}) {
    const c = d.col, n = d.n, h = d.h, out = {warn: [], info: []};
    if (n < 50) { out.empty = true; out.duration = n ? (d.time[n - 1] - d.time[0]) / 1e6 : 0; return out; }
    const t = new Float64Array(n); for (let i = 0; i < n; i++) t[i] = (d.time[i] - d.time[0]) / 1e6;
    out.t = t; out.duration = t[n - 1];
    const dts = []; for (let i = 1; i < Math.min(n, 5000); i++) dts.push(d.time[i] - d.time[i - 1]);
    const fs = 1e6 / median(dts); out.fs = fs;
    const mot = [0, 1, 2, 3].map(k => c['motor[' + k + ']']).filter(Boolean);
    const mo = (h.motorOutput || '48,2047').split(',').map(Number);
    const dshot = mo[1] >= 2000, mlo = dshot ? 48 : 1000, mhi = dshot ? 2047 : 2000;
    const mPct = v => (v - mlo) / (mhi - mlo) * 100;
    const thr = c['rcCommand[3]'];
    const fly = new Uint8Array(n); let flyN = 0;
    for (let i = 0; i < n; i++) if (thr[i] > 1100) { fly[i] = 1; flyN++; }
    out.flyTime = flyN / fs; out.fly = fly;

    // throttle and motors
    if (flyN) {
      out.hoverThr = (median(pick(thr, fly)) - 1000) / 10;
      out.motorMed = mot.map(m => mPct(median(pick(m, fly))));
      out.motorMax = mot.map(m => { let x = -Infinity; for (let i = 0; i < n; i++) if (fly[i] && m[i] > x) x = m[i]; return mPct(x); });
      let sat = 0; for (let i = 0; i < n; i++) if (fly[i]) for (const m of mot) if (m[i] >= mhi - 5) { sat++; break; }
      out.saturation = sat / flyN * 100;
      if (out.motorMed.length === 4 && out.flyTime > 5) {
        const [rr, fr, rl, fl] = out.motorMed, front = (fr + fl) / 2, rear = (rr + rl) / 2, right = (rr + fr) / 2, left = (rl + fl) / 2;
        out.cg = {front, rear, left, right, fb: (front - rear) / ((front + rear) / 2) * 100, lr: (right - left) / ((right + left) / 2) * 100,
          yaw: ((rr + fl) - (fr + rl)) / ((rr + fl + fr + rl) / 2) * 100};
        if (Math.abs(out.cg.fb) > 8) out.warn.push(['warn', `${out.cg.fb > 0 ? 'Nose' : 'Tail'}-heavy: the ${out.cg.fb > 0 ? 'front' : 'rear'} motors work ${Math.abs(out.cg.fb).toFixed(0)} % harder. Move the battery a little ${out.cg.fb > 0 ? 'back' : 'forward'} and compare the next log.`]);
        if (Math.abs(out.cg.lr) > 8) out.warn.push(['warn', `${out.cg.lr > 0 ? 'Right' : 'Left'} side works ${Math.abs(out.cg.lr).toFixed(0)} % harder: battery or camera off-centre, or a weak motor/prop on that side.`]);
      }
      if (out.saturation > 1) out.warn.push(['warn', `Motors at full output ${out.saturation.toFixed(1)} % of the flying time (saturation): too aggressive, or a motor/prop problem.`]);
      ['axisI[0]', 'axisI[1]'].forEach((k, a) => { if (c[k]) out['iMed' + a] = median(pick(c[k], fly)); });
    }

    // battery
    if (c.vbatLatest) {
      const V = c.vbatLatest, vmax = pct(Array.from(V.subarray(0, Math.min(n, 2000))), 0.9) / 100;
      const cells = opts.cells || Math.max(1, Math.round(vmax / 4.0 + 0.15));
      out.cells = cells;
      const vf = flyN ? pick(V, fly) : Array.from(V);
      out.vStart = median(Array.from(V.subarray(0, Math.min(n, 2000)))) / 100 / cells;
      out.vEnd = median(vf.slice(-2000)) / 100 / cells;
      out.vMin = pct(vf, 0.005) / 100 / cells;
      out.vHoverStart = flyN ? median(vf.slice(0, 4000)) / 100 / cells : NaN;
      if (out.vMin < 3.3) out.warn.push(['bad', `Pack went down to ${out.vMin.toFixed(2)} V per cell under load: too deep, it ages the pack. Land at 3.5 V.`]);
      else if (out.vMin < 3.5) out.warn.push(['warn', `Pack reached ${out.vMin.toFixed(2)} V per cell under load (land at 3.5 V).`]);
    }
    if (c.amperageLatest) {
      const A = c.amperageLatest; let mah = 0;
      for (let i = 1; i < n; i++) mah += A[i] / 100 * (d.time[i] - d.time[i - 1]) / 3.6e6;
      out.mah = mah;
      out.aFly = flyN ? mean(pick(A, fly)) / 100 : NaN;
      out.aMax = pct(Array.from(A), 0.999) / 100;
      out.scale = (h.currentSensor || '').split(',')[1];
      const cells = out.cells || 6;
      if (flyN && out.aFly < 1.2 * cells * 0.5 && out.hoverThr > 10)
        out.warn.push(['warn', `Hover current only ${out.aFly.toFixed(1)} A: the current sensor probably reads too low (ibata_scale ${out.scale}). Calibrate: new scale = old × logged mAh ÷ charger mAh.`]);
    }

    // motor speed
    const er = [0, 1, 2, 3].map(k => c['eRPM[' + k + ']']).filter(Boolean);
    if (er.length && flyN) {
      const poles = +(h.motor_poles || 14), avg = [];
      for (let i = 0; i < n; i += 4) if (fly[i]) avg.push(er.reduce((s, e) => s + e[i], 0) / er.length);
      out.hoverRpm = median(avg) * 100 / (poles / 2); out.motorHz = out.hoverRpm / 60;
    }

    // take-off check: throttle up, quad still, I-term ramping = props swapped or a slow take-off
    if (c['axisI[0]'] && c['gyroADC[0]']) {
      let run = 0, worst = 0;
      for (let i = 0; i < n; i++) {
        const still = Math.abs(c['gyroADC[0]'][i]) < 40 && Math.abs(c['gyroADC[1]'][i]) < 40;
        const wind = Math.max(Math.abs(c['axisI[0]'][i]), Math.abs(c['axisI[1]'][i]));
        if (thr[i] > 1080 && still && wind > 150) { run++; worst = Math.max(worst, wind); } else run = 0;
        if (run > fs * 0.5) { out.windup = {at: t[i], iterm: worst}; break; }
      }
      if (out.windup) out.warn.push(['bad', `At ${out.windup.at.toFixed(1)} s the quad stayed still with throttle up while the I-term wound up to ${out.windup.iterm.toFixed(0)}: props on the wrong motors, or it sat on the ground at half throttle. Check the props, take off briskly.`]);
    }

    // noise
    out.noise = [];
    if (flyN > fs * 4) {
      for (let a = 0; a < 3; a++) {
        const u = c['gyroUnfilt[' + a + ']'], g = c['gyroADC[' + a + ']'];
        if (!u || !g) continue;
        const su = welch(u, fly, fs), sg = welch(g, fly, fs);
        let pk = 0, pf = 0, eu = 0, eg = 0;
        for (let k = 0; k < su.f.length; k++) {
          if (su.f[k] > 60 && su.p[k] > pk) { pk = su.p[k]; pf = su.f[k]; }
          if (su.f[k] > 60) { eu += su.p[k]; eg += sg.p[k]; }
        }
        out.noise.push({axis: a, f: su.f, pu: su.p, pg: sg.p, peakHz: pf, reductionDb: 10 * Math.log10(eu / Math.max(eg, 1e-12))});
      }
      const red = out.noise.map(x => x.reductionDb);
      if (red.length && Math.min(...red) < 15) out.warn.push(['warn', `Filters take out only ${Math.min(...red).toFixed(0)} dB of the noise above 60 Hz on one axis: check props, motor bearings and frame screws.`]);
      else if (red.length) out.info.push(`Filters remove ${Math.min(...red).toFixed(0)}–${Math.max(...red).toFixed(0)} dB of the noise above 60 Hz${out.motorHz ? `; motors turn at ≈ ${out.motorHz.toFixed(0)} Hz in hover` : ''}.`);
    }

    // tracking: lag between setpoint and gyro (roll, pitch)
    out.track = [];
    for (let a = 0; a < 2 && out.flyTime > 5; a++) {
      const sp = c['setpoint[' + a + ']'], g = c['gyroADC[' + a + ']'];
      if (!sp || !g || !flyN) continue;
      const step = Math.max(1, Math.round(fs / 1000)), maxLag = Math.round(0.08 * fs / step);
      const ss = [], gg = []; for (let i = 0; i < n; i += step) if (fly[i]) { ss.push(sp[i]); gg.push(g[i]); }
      if (ss.length < 2000) continue;
      const ms = mean(ss), mg = mean(gg);
      let best = -1, bestL = 0;
      for (let L = 0; L <= maxLag; L++) { let s = 0; for (let i = 0; i + L < ss.length; i++) s += (ss[i] - ms) * (gg[i + L] - mg); if (s > best) { best = s; bestL = L; } }
      let e = 0, p = 0; for (let i = 0; i + bestL < ss.length; i++) { e += (gg[i + bestL] - ss[i]) ** 2; p += ss[i] ** 2; }
      out.track.push({axis: a, lagMs: bestL * step / fs * 1000, err: Math.sqrt(e / Math.max(p, 1e-9)) * 100});
    }

    // events
    out.disarm = d.events.filter(e => e.type === 15).map(e => e.data.text);
    if (d.lent) out.info.push(`The header of this log is damaged. Its field list came from log ${d.lent} of the same file.`);
    if (d.corrupt > 10) out.info.push(`${d.corrupt} damaged bytes skipped (normal at the end of a full flash).`);
    return out;
  }
  return {COLS, MOTOR, analyse, median, pct, welch};
})();
