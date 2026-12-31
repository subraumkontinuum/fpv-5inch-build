"""The gate eye: a small network that finds gate frames in the picture, whatever their colour. Its output replaces the colour marker.

  python gate_eye.py train --name eye1                          learns from drawn pictures only: any colour, shape and background
  python gate_eye.py label ../gate-pictures/20270102-180000     pictures of the game (page: "save pictures for training") get their gates drawn
                                                                in: where they stand is known, camera angle, FOV and picture delay it finds
                                                                out by itself. Look at check.jpg in that folder afterwards
  python gate_eye.py train --name eye2 --pictures ../gate-pictures/*      learns from both; every fifth minute of the game is kept for the test
  python gate_eye.py measure --name eye2 --pictures ../gate-pictures/*    how much of the frames it finds, how much it makes up, look.png

Own track with the game's real gates: build it in Liftoff's editor, then  label FOLDER --track FILE.track --item NAME --opening 2.5 --outside 3
(items FILE.track lists the names). Result: runs/eye/<name>/gate-eye.onnx. Copy it to models/ and the page offers "any colour".
"""
import argparse
import colorsys
import csv
import itertools
import json
import math
import os
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
W, H = 256, 144                                                  # what the network sees
RAD = math.pi / 180


# ---- geometry: the same camera as in the page (script gs-memory) -----------------------------------------------------------
def axes(yaw, pitch, roll, tilt):
    """ahead, right, up of the camera in the world (x east, y up, z north), degrees; works on arrays"""
    y, p, r, t = (np.asarray(v, float) * RAD for v in (yaw, pitch, roll, tilt))
    sy, cy, sp, cp, sr, cr, st, ct = np.sin(y), np.cos(y), np.sin(p), np.cos(p), np.sin(r), np.cos(r), np.sin(t), np.cos(t)
    F0, R0, U0 = np.stack([sy * cp, sp, cy * cp], -1), np.stack([cy, 0 * y, -sy], -1), np.stack([-sy * sp, cp, -cy * sp], -1)
    R, U1 = R0 * cr[..., None] - U0 * sr[..., None], U0 * cr[..., None] + R0 * sr[..., None]
    return F0 * ct[..., None] + U1 * st[..., None], R, U1 * ct[..., None] - F0 * st[..., None]


def clip(poly, near=0.08):
    """camera points (right, up, ahead) in front of the camera only"""
    out = []
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        if a[2] > near:
            out.append(a)
        if (a[2] > near) != (b[2] > near):
            out.append(a + (b - a) * (near - a[2]) / (b[2] - a[2]))
    return out


def screen(poly, k, w, h):
    return [(w / 2 * (1 + p[0] / p[2] / k), h / 2 - w / 2 * p[1] / p[2] / k) for p in clip(poly)]


def ring(inner, outer, depth, n=4, aspect=1.0):
    """faces of a frame around the origin in gate axes (right, up, ahead): [(4 points, which side)], n = 4 square, more = round"""
    if n == 4:
        c = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float)
    else:
        a = np.arange(n) / n * 2 * math.pi + math.pi / n
        c = np.stack([np.cos(a), np.sin(a)], 1) / math.cos(math.pi / n)
    I, O, d = c * inner / 2 * [aspect, 1], c * [(outer - inner) / 2 + inner / 2 * aspect, outer / 2], depth / 2
    at = lambda q, z: np.array([q[0], q[1], z])
    for i in range(n):
        j = (i + 1) % n
        for z in (-d, d):
            yield np.array([at(O[i], z), at(O[j], z), at(I[j], z), at(I[i], z)]), i
        if depth > 0.02:
            yield np.array([at(I[i], -d), at(I[j], -d), at(I[j], d), at(I[i], d)]), i + 0.3
            yield np.array([at(O[i], -d), at(O[j], -d), at(O[j], d), at(O[i], d)]), i + 0.6


# ---- drawn pictures ----------------------------------------------------------------------------------------------------------
def drawn(seed):
    """one invented picture with gates and its answer (0 nothing, 1 frame, 2 too small to ask for)"""
    g = np.random.default_rng(seed); u = g.uniform; S = 2; w, h = W * S, H * S; k = math.tan(u(80, 135) / 2 * RAD)
    tint = lambda v=None: tuple(int(x) for x in np.clip(np.array(colorsys.hsv_to_rgb(u(), u() ** 0.7, u(0.1, 1) if v is None else v)) * 255, 0, 255))
    eyeh = u(0.5, 6); F, R, U = axes(0, u(-30, 25), u(-35, 35) * u() ** 0.5, u(0, 40)); cam = np.stack([R, U, F])
    base = np.array(tint()); im = Image.new('RGB', (w, h), tuple(base)); d = ImageDraw.Draw(im)
    if u() < 0.85:                                               # sky or ceiling, ground or floor
        sky, ground = tint(u(0.4, 1)), tint(u(0.1, 0.8)); d.rectangle([0, 0, w, h], fill=sky); B = 300
        q = screen(np.array([[-B, -eyeh, -B], [B, -eyeh, -B], [B, -eyeh, B], [-B, -eyeh, B]], float) @ cam.T, k, w, h); len(q) > 2 and d.polygon(q, fill=ground)
        if u() < 0.6:                                            # tiles, mowing stripes, markings
            s, c2 = u(0.5, 6), tuple(int(np.clip(v * u(0.6, 1.4), 0, 255)) for v in ground); odd = g.integers(2)
            for i, j in itertools.product(range(-7, 8), range(-2, 14)):
                if (i + j * odd) % 2 == 0:
                    q = screen((np.array([[i, 0, j], [i + 1, 0, j], [i + 1, 0, j + 1], [i, 0, j + 1]], float) * [s, 1, s] - [0, eyeh, 0]) @ cam.T, k, w, h); len(q) > 2 and d.polygon(q, fill=c2)
    ans = Image.new('L', (w, h), 0); da = ImageDraw.Draw(ans); things = []
    for _ in range(g.integers(0, 14)):                           # boxes, walls, poles, trees, boards: anything that is no frame
        a, dist = u(-70, 70) * RAD, u(2, 40); kind = g.integers(5); s = [u(0.05, 0.3), u(1, 8)] if kind == 0 else [u(0.3, 3), u(0.3, 3)] if kind < 3 else [u(3, 15), u(1, 8)]
        things.append((dist, 'box', (dist * math.sin(a), dist * math.cos(a), s, tint(), u(0, 180), kind)))
    many = g.choice([0, 1, 1, 2, 2, 3, 4, 5]); style = dict(n=int(g.choice([4, 4, 4, 4, 8, 16])), inner=u(0.6, 4), wall=u(0.05, 0.22), depth=u(0, 0.25), aspect=u(0.85, 1.25), col=[tint(), tint()], how=g.choice(5, p=[0.45, 0.15, 0.15, 0.1, 0.15]), legs=u() < 0.4)
    for _ in range(many):
        if u() < 0.25:
            style = {**style, 'col': [tint(), tint()], 'how': g.integers(5)}
        dist = style['inner'] * u(0.5, 9) ** 1.05; a = u(-60, 60) * RAD * min(1, dist / 3); things.append((dist, 'gate', (dist * math.sin(a), u(-0.4, 1.6) * style['inner'] * 0.6, dist * math.cos(a), u(-75, 75) * u() ** 0.6 + a / RAD, dict(style))))
    for dist, kind, o in sorted(things, key=lambda t: -t[0]):
        if kind == 'box':
            x, z, s, col, yaw, shape = o; c, n = math.cos(yaw * RAD), math.sin(yaw * RAD); b, t, hw = -eyeh, -eyeh + s[1], s[0] / 2
            for q, f in ((np.array([[-hw, b, -hw], [hw, b, -hw], [hw, t, -hw], [-hw, t, -hw]]), 1), (np.array([[hw, b, -hw], [hw, b, hw], [hw, t, hw], [hw, t, -hw]]), 0.75)):
                if shape == 2 and f == 1:
                    q[2, 0] = q[3, 0] = 0                        # a tree or a tent
                p = screen((np.stack([q[:, 0] * c + q[:, 2] * n + x, q[:, 1], -q[:, 0] * n + q[:, 2] * c + z], 1)) @ cam.T, k, w, h)
                if len(p) > 2:
                    d.polygon(p, fill=tuple(int(v * f) for v in col)); da.polygon(p, fill=0)
                    if shape == 4 and u() < 0.5:                 # writing on a board, windows of a house
                        for _ in range(6):
                            i, j = u(0.1, 0.8, 2); m = (np.array(p[0]) * (1 - i) + np.array(p[1]) * i) * (1 - j) + np.array(p[-1]) * j; e = 60 / dist; d.rectangle([m[0], m[1], m[0] + e, m[1] + e * u(0.5, 1.5)], fill=tint())
            continue
        x, y, z, yaw, s = o; c, n = math.cos(yaw * RAD), math.sin(yaw * RAD); outer = s['inner'] * (1 + 2 * s['wall']); seen = outer / dist / k * W / 2; tone = 2 if seen < 9 else 1
        turn = lambda q: np.stack([q[:, 0] * c + q[:, 2] * n + x, q[:, 1] + y, -q[:, 0] * n + q[:, 2] * c + z], 1)
        if s['legs']:
            for sx in (-1, 1):
                t = s['inner'] * s['wall'] / 2; q = np.array([[sx * s['inner'] * s['aspect'] / 2, -20, 0], [sx * (s['inner'] * s['aspect'] / 2 + t), -20, 0], [sx * (s['inner'] * s['aspect'] / 2 + t), -outer / 2, 0], [sx * s['inner'] * s['aspect'] / 2, -outer / 2, 0]]); p = screen(turn(q) @ cam.T, k, w, h); len(p) > 2 and d.polygon(p, fill=tuple(int(v * 0.8) for v in s['col'][0]))
        for q, i in sorted(ring(s['inner'], outer, s['depth'] * s['inner'], s['n'], s['aspect']), key=lambda f: -np.linalg.norm(turn(f[0]).mean(0))):
            p = screen(turn(q) @ cam.T, k, w, h)
            if len(p) < 3:
                continue
            f = 1 - 0.35 * ((i * 7) % 1) - 0.12 * (int(i) % 3); one, two = s['col']; col = two if s['how'] == 1 and int(i) % 2 else one; d.polygon(p, fill=tuple(int(v * f) for v in col)); da.polygon(p, fill=tone)
            if s['how'] in (2, 3) and len(p) == 4 and i == int(i):       # stripes or marked corners
                P = np.array(p); m = 7 if s['how'] == 2 else 4
                for e in range(0, m, 2 if s['how'] == 2 else 3):
                    t0, t1 = e / m, (e + 1) / m; d.polygon([tuple(P[0] * (1 - t0) + P[1] * t0), tuple(P[0] * (1 - t1) + P[1] * t1), tuple(P[3] * (1 - t1) + P[2] * t1), tuple(P[3] * (1 - t0) + P[2] * t0)], fill=tuple(int(v * f) for v in two))
    if u() < 0.5:                                                # writing in the picture, like an OSD
        for _ in range(g.integers(1, 6)):
            d.text((u(0, w * 0.85), u(0, h * 0.95)), ''.join(g.choice(list('0123456789:.%VAmkhLEVEL'), g.integers(2, 9))), fill=tint(1))
    if u() < 0.35:
        im = im.filter(ImageFilter.GaussianBlur(u(0.3, 3)))
    a = np.asarray(im.resize((W, H), Image.BILINEAR), np.float32)
    if u() < 0.3:                                                # moving while the picture was taken
        m, s = g.integers(2, 6), g.choice([-1, 0, 1], 2); a = sum(np.roll(a, (int(s[0]) * i, int(s[1]) * i), (0, 1)) for i in range(m)) / m
    grain = np.asarray(Image.fromarray(g.integers(0, 255, (g.integers(4, 40), g.integers(6, 70)), dtype=np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 - 0.5
    a = a * (1 + grain[..., None] * 0.8 * u() ** 2) + g.normal(0, u(0, 14), (H, W, 1)) + g.normal(0, u(0, 6), (H, W, 3))
    a = 255 * np.clip(a / 255 * u(0.6, 1.35) + u(-0.12, 0.12), 0, 1) ** u(0.7, 1.4)
    return a.astype(np.uint8), np.asarray(ans.resize((W, H), Image.NEAREST))


# ---- pictures of the game: draw in where the gates are ----------------------------------------------------------------------
def table(f):
    with open(f, newline='') as h:
        return list(csv.DictReader(h))


def read_track(a):
    """[(name, gates [[x, z, yaw, height of the middle]], start [x, z])], opening, outside, depth"""
    if a.track:
        names = {}
        for b in ET.parse(a.track).getroot().iter('TrackBlueprint'):
            p, r = b.find('position'), b.find('rotation'); names.setdefault(b.findtext('itemID'), []).append([float(p.findtext('x')), float(p.findtext('z')), float(r.findtext('y')), float(p.findtext('y')) + a.middle])
        if a.item not in names:
            raise SystemExit(f'--item must be one of: {", ".join(sorted(names))}')
        start = next((v[0][:2] for k, v in names.items() if 'spawn' in k.lower()), [0, 0]); return [(Path(a.track).stem, names[a.item], start)], a.opening, a.outside, a.depth
    d = json.loads((HERE.parent / 'config/liftoff/liftoff_gates.json').read_text()); return [(n, [[*g, d['middle']] for g in t['gates']], t['spawn']) for n, t in d['tracks'].items()], d['opening'], d['outside'], 0.5


class Session:
    def __init__(self, folder):
        self.dir = Path(folder); P = table(self.dir / 'poses.csv'); self.pics = [r for r in table(self.dir / 'pictures.csv') if (self.dir / r['file']).is_file()]
        self.pt = np.array([float(r['t']) for r in P]); self.p = np.array([[float(r[k]) for k in ('x', 'y', 'z', 'yaw', 'pitch', 'roll')] for r in P]); self.ts = np.array([float(r['ts']) for r in P])
        self.p[:, 3] = np.unwrap(self.p[:, 3] * RAD) / RAD; self.t = np.array([float(r['t']) for r in self.pics]); self.home = np.zeros_like(self.p[:, :3])
        new = np.r_[0, 1 + np.flatnonzero((np.diff(self.ts) < -0.5) | (np.linalg.norm(np.diff(self.p[:, :3], axis=0), axis=1) > 5)), len(P)]       # started again
        for a, b in zip(new, new[1:]):
            self.home[a:b] = self.p[a, :3]

    def pose(self, t, frame, start):
        """place and attitude at the times t; frame None: the track's own metres, else height of the start above the ground"""
        p = np.stack([np.interp(t, self.pt, self.p[:, i]) for i in range(6)], 1); i = np.clip(np.searchsorted(self.pt, t), 0, len(self.pt) - 1); gap = np.abs(self.pt[i] - t) > 0.3
        if frame is not None:
            p[:, :3] += np.array([start[0], frame, start[1]]) - self.home[i]
        p[gap] = np.nan; return p


def fit(s, tracks, opening, outside, say=print):
    """camera angle, FOV, picture delay, track and zero point: the ones where the frames in the picture lie on the known gates"""
    pick = np.linspace(0, len(s.pics) - 1, min(len(s.pics), 160)).astype(int); w, h = 192, None; pics = []
    for i in pick:
        im = Image.open(s.dir / s.pics[i]['file']).convert('RGB'); h = h or round(w * im.height / im.width); pics.append(np.asarray(im.resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255)
    pics = np.stack(pics); mid, wall = (opening + outside) / 4, (outside - opening) / 2; e = np.linspace(-0.85, 0.85, 6); side = lambda r: np.concatenate([np.stack(v, 1) for v in ((e * r, 0 * e + r), (e * r, 0 * e - r), (0 * e + r, e * r), (0 * e - r, e * r))])
    pts = np.concatenate([side(mid), side(mid - 1.1 * wall), side(mid + 1.1 * wall)]); n = len(e) * 4

    def score(gates, start, frame, v):
        tilt, fov, late, dx, dy, dz, size = v; p = s.pose(s.t[pick] - late, frame, start); ok = ~np.isnan(p[:, 0]); F, R, U = axes(p[:, 3], p[:, 4], p[:, 5], np.full(len(p), tilt)); G = np.array(gates, float); k = math.tan(fov / 2 * RAD); c, n_ = np.cos(G[:, 2] * RAD), np.sin(G[:, 2] * RAD)
        P = np.stack([G[:, 0, None] + pts[:, 0] * size * c[:, None] + dx, G[:, 3, None] + pts[:, 1] * size + dy, G[:, 1, None] - pts[:, 0] * size * n_[:, None] + dz], -1); q = P[None] - p[:, None, None, :3]; z = np.einsum('ngkc,nc->ngk', q, F)
        with np.errstate(all='ignore'):
            x, y = np.einsum('ngkc,nc->ngk', q, R) / z / k, np.einsum('ngkc,nc->ngk', q, U) / z / k * w / h
            dist = np.linalg.norm(np.stack([G[:, 0], G[:, 3], G[:, 1]], 1)[None] - p[:, None, :3], axis=-1); good = ok[:, None] & (z.min(-1) > 0.5) & ((np.maximum(np.abs(x), np.abs(y)) < 0.98).mean(-1) > 0.97) & (dist > outside) & (dist < 6.5 * outside)
        if good.sum() < 12:
            return -1.0
        i, j = np.nonzero(good); X, Y = np.clip((x[i, j] + 1) / 2 * w, 0, w - 1).astype(int), np.clip((1 - y[i, j]) / 2 * h, 0, h - 1).astype(int); C = pics[i[:, None], Y, X]; on, inn, out = C[:, :n], C[:, n:2 * n], C[:, 2 * n:]; far = lambda a, b: np.linalg.norm(a - b, axis=-1)
        near = np.minimum(far(on, inn), far(on, out)); return float(np.mean(np.minimum(near, 0.35).mean(1) - 0.3 * far(on, np.roll(on, 1, 1)).mean(1)))
    tilt0, fov0 = float(s.pics[0]['tilt']), float(s.pics[0]['fov']); best = (-9,)
    for name, gates, start in tracks:
        for frame in (None, 0.1, 1.616):
            for a, b, late in itertools.product((-12, -8, -4, 0, 4, 8, 12), (-20, -10, 0, 10), (0.0, 0.06, 0.12)):
                v = [tilt0 + a, fov0 + b, late, 0, 0, 0, 1]; c = score(gates, start, frame, v); best = max(best, (c, name, gates, start, frame, v), key=lambda t: t[0])
    c, name, gates, start, frame, v = best
    if c < 0:
        raise SystemExit('No gates of the known tracks in these pictures. Right track? Were the pictures taken on it?')
    step = np.array([3, 5, 0.03, 0.4, 0.3, 0.4, 0.06 if tracks[0][0] not in ('ai-straight', 'ai-slalom', 'ai-oval') else 0])
    while step[0] > 0.1:                                         # walk uphill, smaller steps each time nothing gets better
        better = False
        for i, sign in itertools.product(range(7), (1, -1)):
            if step[i]:
                u = list(v); u[i] += sign * step[i]; q = score(gates, start, frame, u)
                if q > c + 1e-6:
                    c, v, better = q, u, True
        step = step if better else step * 0.6
    g, wide, free = np.random.default_rng(0), np.array([1, 2, 0.01, 0.1, 0.15, 0.1, 0.02 if step[6] else 0]), 1.0
    for _ in range(500):                                         # angle and height hang together: small steps in all of them at once
        u = list(np.array(v) + g.normal(0, 1, 7) * wide * free); q = score(gates, start, frame, u); c, v, free = (q, u, min(2, free * 1.3)) if q > c else (c, v, max(0.05, free * 0.97))
    say(f'{name}: camera {v[0]:.1f}°, FOV {v[1]:.0f}°, picture {v[2] * 1000:.0f} ms late, moved by {v[3]:.2f} {v[4]:.2f} {v[5]:.2f} m, size x {v[6]:.2f}; frames stand out by {c:.3f}'); return {'track': name, 'gates': gates, 'start': start, 'frame': frame, 'v': [float(x) for x in v], 'score': c}


def label(a):
    s = Session(a.folder); tracks, opening, outside, depth = read_track(a); r = fit(s, tracks, opening, outside); tilt, fov, late, dx, dy, dz, size = r['v']; (s.dir / 'camera.json').write_text(json.dumps(r, indent=1)); P = s.pose(s.t - late, r['frame'], r['start']); k = math.tan(fov / 2 * RAD); faces = [q for q, _ in ring(opening * size, outside * size, depth)]; out = []; X = []; M = []
    for i, row in enumerate(s.pics):
        if np.isnan(P[i, 0]):
            continue
        im = Image.open(s.dir / row['file']).convert('RGB'); hh = round(W * im.height / im.width); F, R, U = (v[0] for v in axes(*(P[i:i + 1, j] for j in (3, 4, 5)), np.array([tilt]))); cam = np.stack([R, U, F]); m = Image.new('L', (W * 2, hh * 2), 0); d = ImageDraw.Draw(m); near = 0
        for x, z, yaw, mid in sorted(r['gates'], key=lambda g: -math.hypot(g[0] - P[i, 0], g[1] - P[i, 2])):
            c, n = math.cos(yaw * RAD), math.sin(yaw * RAD); dist = math.hypot(x + dx - P[i, 0], z + dz - P[i, 2]); tone = 2 if outside * size / max(dist, 0.1) / k * W / 2 < 9 else 1
            for q in faces:
                p = screen((np.stack([q[:, 0] * c + q[:, 2] * n + x + dx, q[:, 1] + mid + dy, -q[:, 0] * n + q[:, 2] * c + z + dz], 1) - P[i, :3]) @ cam.T, k, W * 2, hh * 2)
                if len(p) > 2:
                    d.polygon(p, fill=tone); near += tone == 1
        m = np.asarray(m.resize((W, H), Image.NEAREST)); X.append(np.asarray(im.resize((W, H), Image.BILINEAR))); M.append(m); out.append((float(s.t[i]), int((m == 1).sum())))
    X, M = np.stack(X), np.stack(M); np.savez_compressed(s.dir / 'labels.npz', x=X, m=M, t=np.array([t for t, _ in out])); show = [i for i in np.linspace(0, len(X) - 1, 60).astype(int) if (M[i] == 1).sum() > 60][:20] or [0]; sheet = Image.new('RGB', (W * 4, H * math.ceil(len(show) / 4)))
    for n, i in enumerate(show):
        v = X[i].copy(); edge = (M[i] > 0) & ~((np.roll(M[i], 1, 0) > 0) & (np.roll(M[i], -1, 0) > 0) & (np.roll(M[i], 1, 1) > 0) & (np.roll(M[i], -1, 1) > 0)); v[edge] = (255, 0, 255); sheet.paste(Image.fromarray(v), (n % 4 * W, n // 4 * H))
    sheet.save(s.dir / 'check.jpg', quality=90); print(f'{len(X)} pictures, {sum(n > 60 for _, n in out)} of them with a gate -> {s.dir / "labels.npz"}. Look at {s.dir / "check.jpg"}: the magenta lines must lie on the frames'); return r


# ---- network and training -----------------------------------------------------------------------------------------------------
def make_net():
    import torch, torch.nn as nn, torch.nn.functional as F_

    def block(i, o, s=1):
        return nn.Sequential(nn.Conv2d(i, o, 3, s, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU(True), nn.Conv2d(o, o, 3, 1, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU(True))

    class Eye(nn.Module):
        def __init__(self):
            super().__init__(); c = (12, 24, 40, 64, 80); self.a = nn.Sequential(nn.Conv2d(3, c[0], 3, 2, 1, bias=False), nn.BatchNorm2d(c[0]), nn.ReLU(True)); self.down = nn.ModuleList(block(i, o, 2) for i, o in zip(c, c[1:])); self.side = nn.ModuleList(nn.Conv2d(i, o, 1) for i, o in zip(c[:0:-1], c[-2::-1])); self.up = nn.ModuleList(block(o, o) for o in c[-2::-1]); self.end = nn.Conv2d(c[0], 4, 3, 1, 1)

        def forward(self, x):
            x = self.a((x - 128) / 64); keep = [x]
            for d in self.down:
                x = d(x); keep.append(x)
            for s, u, k in zip(self.side, self.up, keep[-2::-1]):
                x = u(F_.interpolate(s(x), scale_factor=2.0, mode='nearest')[..., :k.shape[2], :k.shape[3]] + k)
            return F_.pixel_shuffle(self.end(x), 2)

    class Out(nn.Module):                                        # what the page gets: 0..255
        def __init__(self, net):
            super().__init__(); self.net = net

        def forward(self, x):
            return self.net(x).sigmoid() * 255
    return Eye(), Out


def loss_of(p, m):
    import torch
    y, ask = (m == 1).float(), (m != 2).float(); w = ask * (1 + 3 * y); q = p.sigmoid() * ask; b = (torch.nn.functional.binary_cross_entropy_with_logits(p, y, reduction='none') * w).sum() / w.sum()
    return b + (1 - (2 * (q * y).sum((1, 2)) + 20) / (q.sum((1, 2)) + y.sum((1, 2)) + 20)).mean()


def judge(net, X, M, dev):
    """share of the frames found, share of what it found that is real (both to within a pixel), pictures without a gate in which it sees one"""
    import torch
    P = []
    with torch.no_grad():
        for i in range(0, len(X), 32):
            P.append((net(torch.from_numpy(X[i:i + 32]).to(dev).permute(0, 3, 1, 2).float())[:, 0] > 0).cpu())
    p, m = torch.cat(P), torch.from_numpy(M); y, ask = m == 1, m != 2; wide = lambda b: torch.nn.functional.max_pool2d(b.float()[:, None], 3, 1, 1)[:, 0] > 0
    found, real = (wide(p) & y).sum() / max(1, y.sum()), (p & (wide(y) | ~ask)).sum() / max(1, p.sum()); none = ~wide(m > 0).flatten(1).any(1); return float(found), float(real), float(((p & ask)[none].flatten(1).sum(1) > 40).float().mean()) if none.any() else 0.0


def pictures(folders, test):
    """labelled pictures of the game; every fifth minute is for the test (short flights: the last fifth), the others for training"""
    X, M = [], []
    for f in folders or []:
        z = np.load(Path(f) / 'labels.npz'); minute = (z['t'] - z['t'][0]) // 60; mine = (minute % 5 == 4 if minute.max() > 4 else np.arange(len(minute)) >= 0.8 * len(minute)) == test; X.append(z['x'][mine]); M.append(z['m'][mine])
    X, M = (np.concatenate(v) if v else np.zeros((0, H, W, *e), np.uint8) for v, e in ((X, (3,)), (M, ()))); return X, M


def train(a):
    import multiprocessing as mp
    import torch
    dev = a.device or ('cuda' if torch.cuda.is_available() else 'cpu'); out = HERE / 'runs/eye' / a.name; out.mkdir(parents=True, exist_ok=True); net, Out = make_net(); net = net.to(dev, memory_format=torch.channels_last); steps = a.steps; t0 = time.time()
    if a.start:
        net.load_state_dict(torch.load(a.start, map_location=dev, weights_only=True))
    opt = torch.optim.AdamW(net.parameters(), lr=a.lr, weight_decay=1e-3); plan = torch.optim.lr_scheduler.OneCycleLR(opt, a.lr, steps, pct_start=0.1); rx, rm = pictures(a.pictures, False); tx, tm = pictures(a.pictures, True); share = a.share if len(rx) else 0
    print(f'{sum(p.numel() for p in net.parameters()):,} weights on {dev}; {len(rx)} pictures of the game to learn from, {len(tx)} for the test', flush=True); size, batch, new = a.keep, a.batch, a.new; B = np.zeros((size, H, W, 3), np.uint8); L = np.zeros((size, H, W), np.uint8); seeds = itertools.count(10_000 + a.seed * 10_000_000); g = np.random.default_rng(a.seed)
    with mp.get_context('spawn').Pool(a.workers) as pool:
        more = stream(pool, seeds, a.workers); V = pool.map(drawn, range(600)); vx, vm = np.stack([v[0] for v in V]), np.stack([v[1] for v in V]); n = 0; log = []; best = -1
        for i in range(1, steps + 1):
            for _ in range(max(new, batch * 4 - n)):
                B[n % size], L[n % size] = next(more); n += 1
            own = int(batch * share); ix = g.integers(0, min(n, size), batch - own); x, m = B[ix], L[ix]
            if own:
                j = g.integers(0, len(rx), own); x, m = np.concatenate([x, rx[j]]), np.concatenate([m, rm[j]])
            x, m = torch.from_numpy(x).to(dev).permute(0, 3, 1, 2).float(), torch.from_numpy(m).to(dev)
            if g.random() < 0.5:
                x, m = x.flip(3), m.flip(2)
            x = x[:, torch.from_numpy(g.permutation(3)).to(dev)]; x = (x - 128) * float(g.uniform(0.7, 1.3)) + 128 + float(g.uniform(-25, 25)); x = torch.where(torch.rand(len(x), 1, 1, 1, device=dev) < 0.15, x.mean(1, keepdim=True).expand_as(x), x).clamp(0, 255)
            net.train(); loss = loss_of(net(x.contiguous(memory_format=torch.channels_last))[:, 0], m); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); plan.step(); log.append(float(loss.detach()))
            if i % max(1, steps // a.looks) == 0 or i == steps:
                net.eval(); f, r, fa = judge(net, vx, vm, dev); text = f'{(time.time() - t0) / 60:5.1f} min  step {i:6d}  loss {np.mean(log[-200:]):.3f}  drawn: finds {f:.0%}, real {r:.0%}, sees gates where none are {fa:.0%}'; score = f + r
                if len(tx):
                    q = judge(net, tx, tm, dev); text += f'  game: finds {q[0]:.0%}, real {q[1]:.0%}'; score += 2 * (q[0] + q[1])
                print(text + (' *' if score > best else ''), flush=True)
                if score > best:
                    best = score; torch.save(net.state_dict(), out / 'best.pt'); export(net, Out, out / 'gate-eye.onnx')
        pool.terminate()
    print(f'done: {out / "gate-eye.onnx"}, the best one of the lines above (*)')


def stream(pool, seeds, workers):
    wait = [pool.apply_async(several, ([next(seeds) for _ in range(8)],)) for _ in range(workers * 3)]
    while True:
        r = wait.pop(0).get(); wait.append(pool.apply_async(several, ([next(seeds) for _ in range(8)],))); yield from r


def several(seeds):
    return [drawn(s) for s in seeds]


def export(net, Out, path):
    import onnxruntime as ort
    import torch
    import copy
    n = Out(copy.deepcopy(net)).cpu().eval().to(memory_format=torch.contiguous_format); x = torch.rand(1, 3, H, W) * 255; torch.onnx.export(n, x, str(path), input_names=['picture'], output_names=['gate'], opset_version=17, dynamo=False)
    d = np.abs(ort.InferenceSession(str(path)).run(None, {'picture': x.numpy()})[0] - n(x).detach().numpy()).max(); assert d < 0.1, f'export differs by {d}'


def measure(a):
    import torch
    net, _ = make_net(); net.load_state_dict(torch.load(HERE / 'runs/eye' / a.name / 'best.pt', map_location='cpu', weights_only=True)); net.eval(); V = [drawn(s) for s in range(600, 1000)]; print('drawn: finds {:.0%}, real {:.0%}, sees gates where none are {:.0%}'.format(*judge(net, np.stack([v[0] for v in V]), np.stack([v[1] for v in V]), 'cpu')))
    x, m = pictures(a.pictures, True)
    if len(x):
        print('game:  finds {:.0%}, real {:.0%}, sees gates where none are {:.0%}'.format(*judge(net, x, m, 'cpu')))
    show = [v[0] for v in V if (v[1] == 1).sum() > 400][:8] + ([x[i] for i in np.linspace(0, len(x) - 1, 8).astype(int)] if len(x) else []); g = 4; sheet = Image.new('RGB', (4 * W + 3 * g, len(show) // 4 * (H + g) - g), (20, 23, 28))
    with torch.no_grad():
        see = (net(torch.from_numpy(np.stack(show)).permute(0, 3, 1, 2).float())[:, 0] > 0).numpy()
    for n, (v, q) in enumerate(zip(show, see)):
        v = v.copy(); v[q] = v[q] * 0.25 + np.array([255, 92, 240]) * 0.75; sheet.paste(Image.fromarray(v.astype(np.uint8)), (n % 4 * (W + g), n // 4 * (H + g)))
    f = HERE / 'runs/eye' / a.name / 'look.png'; sheet.save(f); print(f'{f}: what it takes for a gate, magenta')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest='do', required=True)
    p = sub.add_parser('label'); p.add_argument('folder'); p.add_argument('--track'); p.add_argument('--item'); p.add_argument('--opening', type=float, default=2.5); p.add_argument('--outside', type=float, default=3.0); p.add_argument('--middle', type=float, default=1.5, help='height of the middle above the position in the file'); p.add_argument('--depth', type=float, default=0.2)
    p = sub.add_parser('items'); p.add_argument('track')
    for n in ('train', 'measure'):
        p = sub.add_parser(n); p.add_argument('--name', default='eye'); p.add_argument('--pictures', nargs='*')
        if n == 'train':
            p.add_argument('--steps', type=int, default=20000); p.add_argument('--batch', type=int, default=32); p.add_argument('--new', type=int, default=12, help='newly drawn pictures per step'); p.add_argument('--keep', type=int, default=8000); p.add_argument('--share', type=float, default=0.5, help='part of each batch from the game'); p.add_argument('--lr', type=float, default=3e-3); p.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) - 1)); p.add_argument('--looks', type=int, default=20); p.add_argument('--seed', type=int, default=0); p.add_argument('--device'); p.add_argument('--start', help='go on from another best.pt')
    a = ap.parse_args()
    if a.do == 'items':
        import collections
        for k, v in collections.Counter(b.findtext('itemID') for b in ET.parse(a.track).getroot().iter('TrackBlueprint')).most_common():
            print(f'{v:4d} x {k}')
    else:
        {'label': label, 'train': train, 'measure': measure}[a.do](a)
