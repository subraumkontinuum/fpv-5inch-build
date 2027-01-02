// ---- the camera of a DJI drone: DJI Fly sends RTMP to live_telemetry.py, that hands the pictures on as they are (H.264), and they are decoded here, on the graphics card.
// Nothing is stored in between: a picture is shown as soon as it is there. The newest one counts, there is no buffer to run full.
const DJI = window.DJI = (() => {
const X = {on: false, live: false, info: null, shown: 0}, cv = document.createElement('canvas'), g = cv.getContext('2d', {desynchronized: true}); let stop = null, dec = null, timer = null, out = null, from = 0;
const say = (t, err) => { $('djimsg').textContent = t; $('djimsg').classList.toggle('bad', !!err); };
X.start = async () => {
  stopVideo(); X.on = true; SRC.kind = 'dji'; showVideo(true); $('djiwait').hidden = false; $('vbtn').textContent = 'Stop picture'; $('djiurl').replaceChildren(); store('video', 'off');
  if (!('VideoDecoder' in window)) { say('This browser cannot decode the stream. Use Chrome or Edge.', true); return; }
  if (!SERVED) { say('This needs the program on your PC: a web page alone cannot receive a drone stream. Unzip the package, double-click "Ground station.bat", and press DJI in the page that opens.', true); return; }
  let i; try { i = await (await fetch('/dji', {method: 'POST', body: '{"on":true}'})).json(); } catch (e) { say('The Python tool does not answer. Is its window still open?', true); return; } if (!X.on) return;
  if (!i.on) { say(i.error || 'The RTMP server did not start.', true); return; }
  $('djiurl').replaceChildren(...i.addresses.map(a => { const b = document.createElement('button'); b.textContent = a; b.title = 'Copy'; b.onclick = () => navigator.clipboard.writeText(a).then(() => { b.classList.add('ok'); setTimeout(() => b.classList.remove('ok'), 1200); }).catch(() => {}); return b; }));
  say('Waiting for the drone …'); if (window.slog) slog('DJI stream: waiting at ' + i.addresses.join(' or '), 'ok'); stopDemo('DJI stream'); clearInterval(timer); timer = setInterval(watch, 1000); watch(); };
async function watch() {                                         // once a second: is somebody sending, and does a picture arrive?
  let i; try { i = await (await fetch('/dji/state')).json(); } catch (e) { say('The Python tool does not answer. Is its window still open?', true); return; } if (!X.on) return; X.info = i;
  if (!i.live) { say(i.error ? 'Refused: ' + i.error : 'Waiting for the drone …', !!i.error); if (X.live) { X.live = false; $('djiwait').hidden = false; $('vinfo').textContent = 'stream ended'; if (window.slog) slog('DJI stream ended', 'warn'); } return; }
  if (i.codec && i.codec !== 'h264') { say(`The stream is ${i.codec.toUpperCase()}, this page needs H.264.`, true); return; }
  if (!stop) play(); $('vinfo').textContent = `DJI ${cv.width} × ${cv.height}, ${i.fps.toFixed(0)} pictures/s, ${(i.kbps / 1000).toFixed(1)} Mbit/s`; }
async function play() {
  const ctl = stop = new AbortController(); let head = null, wantKey = true;
  const paint = f => { if (cv.width !== f.displayWidth || cv.height !== f.displayHeight) { cv.width = f.displayWidth; cv.height = f.displayHeight; } g.drawImage(f, 0, 0); f.close(); X.shown++; X.at = performance.now(); if (!X.live) first(); };
  const make = () => { if (dec && dec.state !== 'closed') dec.close(); dec = new VideoDecoder({output: f => { if (stop === ctl) paint(f); else f.close(); }, error: e => { X.err = e.message; wantKey = true; dec = null; }}); dec.configure({codec: 'avc1.' + [1, 2, 3].map(i => head[i].toString(16).padStart(2, '0')).join(''), description: head, optimizeForLatency: true}); wantKey = true; };
  try {
    const r = await fetch('/dji/video', {signal: ctl.signal}), rd = r.body.getReader(); let buf = new Uint8Array(0);
    for (;;) {
      const {done, value} = await rd.read(); if (done) break; if (buf.length) { const b = new Uint8Array(buf.length + value.length); b.set(buf); b.set(value, buf.length); buf = b; } else buf = value; let i = 0; const D = new DataView(buf.buffer, buf.byteOffset, buf.length);
      while (buf.length - i >= 9) { const n = D.getUint32(i), kind = D.getUint8(i + 4), ts = D.getUint32(i + 5); if (buf.length - i < 9 + n) break; const d = buf.slice(i + 9, i + 9 + n); i += 9 + n;
        if (kind === 3) continue; if (kind === 0) { if (!head || head.length !== d.length || head.some((v, k) => v !== d[k])) { head = d; make(); } continue; }
        if (!head) continue; if (!dec || dec.state !== 'configured') { if (kind !== 1) continue; make(); } if (wantKey && kind !== 1) continue; wantKey = false; dec.decode(new EncodedVideoChunk({type: kind === 1 ? 'key' : 'delta', timestamp: ts * 1000, data: d})); }
      buf = i ? buf.slice(i) : buf; }
  } catch (e) { if (e.name !== 'AbortError') X.err = e.message; } finally { if (stop === ctl) { stop = null; if (dec && dec.state !== 'closed') dec.close(); dec = null; } } }
function first() {                                               // the canvas becomes the picture of the front window like any camera
  X.live = true; $('djiwait').hidden = true; if (!out) out = cv.captureStream(); if (stream !== out) { stream = out; $('vid').srcObject = out; } $('vid').play().catch(() => {}); if (window.DECK) DECK.fit(); if (window.slog) slog(`DJI stream from ${X.info && X.info.from}: ${cv.width} × ${cv.height}`, 'ok'); }
X.stop = () => { X.on = X.live = false; clearInterval(timer); $('djiwait').hidden = true; if (stop) stop.abort(); stop = null; if (dec && dec.state !== 'closed') dec.close(); dec = null; out = null; };
$('vdji').onclick = () => { if (X.on) { stopVideo(); showVideo(false); $('vbtn').textContent = 'Camera'; } else X.start(); };
return X; })();
// ---- a video file as the picture: the example flight, or one of your own from the video tab. It runs in a loop, everything on the page treats it like a camera
const FILM = window.FILM = {el: null, async play(url, name) {
  stopVideo(); const v = FILM.el = document.createElement('video'); Object.assign(v, {muted: true, loop: true, playsInline: true, src: url}); SRC.kind = 'file'; showVideo(true); $('vbtn').textContent = 'Stop picture';
  try { await v.play(); if (FILM.el !== v) return; stream = v.captureStream(); $('vid').srcObject = stream; $('vid').play().catch(() => {}); $('vinfo').textContent = `${name}, ${v.videoWidth} × ${v.videoHeight}`; stopDemo('video file'); } catch (e) { if (FILM.el === v) showVideo(true, 'Cannot play this video: ' + e.message); } },
  stop() { if (FILM.el) { FILM.el.pause(); FILM.el.removeAttribute('src'); FILM.el = FILM.R = null; } }, async traffic() {                                              // fetched once and kept: only then the player can jump to any moment
    if (!FILM.kept) { const r = await ownFile('example-traffic.mp4'); if (!r) throw new Error('The example video is not next to this page, and there is no internet.'); FILM.kept = URL.createObjectURL(new Blob([await r.arrayBuffer()], {type: 'video/mp4'})); } return FILM.kept; },
  async example() { try { const u = await FILM.traffic(), r = await ownFile('example-traffic.json'); await FILM.play(u, 'City traffic'); FILM.R = r && await r.json(); } catch (e) { showVideo(true, e.message); } }};
