"""VELTRON body surface, hand-defined after kuzov_ref/*.png. Implicit surface -> smooth mesh + signed-distance paint masks (npz).
Axes X forward, Y left, Z up, metres, wheelbase 2.90 (same as ev004 platform)."""
import numpy as np, sys
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
from skimage.measure import marching_cubes
def curve(pts, s=.05):
    p = np.array(sorted(pts), float); X = np.arange(-2.7, 2.7, .01)
    Y = np.interp(X, p[:, 0], p[:, 1]) if len(p) < 3 else PchipInterpolator(p[:, 0], p[:, 1], extrapolate=False)(np.clip(X, p[0, 0], p[-1, 0]))
    Y = gaussian_filter1d(Y, s / .01, mode="nearest"); c = CubicSpline(X, Y)
    return lambda x: c(np.clip(x, -2.69, 2.68))
def smax(a, b, k): return np.logaddexp(a / k, b / k) * k
def smin(a, b, k): return -smax(-a, -b, k)
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
WB = 1.45
hood = curve([(-2.5, 1.135), (-2.2, 1.155), (-2.0, 1.165), (-1.6, 1.150), (-1, 1.115), (0, 1.085), (.9, 1.095), (1.15, 1.115), (1.46, 1.095), (1.7, 1.05), (1.94, .985), (2.18, .90), (2.35, .82), (2.6, .70)], .06)
roof = curve([(-2.6, .86), (-2.21, 1.13), (-2.03, 1.225), (-1.67, 1.395), (-1.185, 1.575), (-.70, 1.642), (-.37, 1.654), (.017, 1.637), (.353, 1.563), (.738, 1.375), (1.075, 1.165), (1.4, .955), (2.5, .2)], .07)
plan = curve([(-2.5, .90), (-2.0, .932), (-1.45, .955), (-.7, .935), (0, .928), (.7, .932), (1.45, .952), (1.9, .93), (2.5, .87)], .15)
vsec = curve([(.10, -.085), (.20, -.045), (.30, -.018), (.42, -.034), (.58, -.036), (.75, -.014), (.90, -.001), (1.0, -.006), (1.10, -.040), (1.2, -.09), (1.6, -.3)], .035)
nose = curve([(.05, 2.02), (.20, 2.16), (.30, 2.262), (.42, 2.262), (.55, 2.285), (.70, 2.315), (.82, 2.300), (.90, 2.27), (1.0, 2.20), (1.2, 2.0)], .03)
tail = curve([(.05, -1.90), (.25, -2.10), (.34, -2.20), (.46, -2.262), (.60, -2.262), (.70, -2.225), (.80, -2.185), (.92, -2.180), (1.0, -2.215), (1.08, -2.250), (1.15, -2.262), (1.25, -2.2)], .020)
wup = curve([(1.0, .872), (1.12, .815), (1.25, .752), (1.40, .678), (1.55, .592), (1.7, .50)], .04)
tap = curve([(-2.4, .23), (-2.0, .14), (-1.5, .065), (-.9, .02), (-.2, 0), (.6, 0), (1.1, .0), (2, .02)], .15)
zbar = lambda y: .835 + .085 * (y / .85) ** 3
def F(x, y, z, carve=True):
    y = np.abs(y); ys = np.sqrt(y * y + 1e-4)
    # lower body
    r = np.minimum(np.hypot(x - WB, z - .345), np.hypot(x + WB, z - .345))
    flare = .030 * np.exp(-((r - .43) / .10) ** 2) * sst(.95, .75, z)
    door = .016 * np.exp(-((z - .50) / .07) ** 2) * sst(1.0, .5, np.abs(x + .05))
    side = (y - (plan(x) + vsec(z) + flare - door)) * .98
    crest = .038 * np.exp(-((y - .66) / .15) ** 2) * sst(.95, 1.35, x) * sst(2.25, 1.8, x)
    vee = -.012 * np.exp(-((y - .40) / .10) ** 2) * sst(1.1, 1.5, x) * sst(2.2, 1.8, x)
    top = (z - (hood(x) - .045 * y * y + crest + vee)) * .97
    fr = (x - (nose(z) - .30 * y ** 2 - .48 * y ** 4)) * sst(-.2, .5, 1 - y * .5) ** .3
    re = -(x - (tail(z) + .22 * y ** 2 + .30 * y ** 4))
    low = smax(smax(side, top, .030), smax(fr, re, .02), .032)
    low = smax(low, .19 - z, .012)
    # greenhouse
    xs = x + .30 * y * y * sst(-.2, .6, x) - .10 * y * y * sst(-.6, -1.4, x)
    up = smax((z - (roof(xs) - .050 * y * y - .06 * y ** 4)) * .86, (y - (wup(z) - tap(x))) * .88, .022)
    up = smax(up, 1.0 - z, .03)
    f = smin(low, up, .016)
    if carve:
        f = f + .050 * sst(.008, -.022, grille(x, y, z)) + .026 * sst(.006, -.022, vent(x, y, z)) + .045 * sst(.008, -.022, rgr(x, y, z))
        f = f + .004 * sst(.006, -.008, np.where(y > .4, polyd(DLO, x, z), 1)) if x.ndim == 1 else f
    return f
def boxd(u, v, cu, cv, a, b, r):
    p, q = np.abs(u - cu) - a + r, np.abs(v - cv) - b + r
    return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r
def grille(x, y, z): return np.where(x > 1.6, boxd(y / 1, z + .06 * (y / .7) ** 2 * 0, 0, .335, .62 - 1.1 * (z - .335), .052, .03), 1)
def vent(x, y, z): return np.where(x > 1.6, boxd(y + .35 * (z - .55), z, .80, .55, .022, .125, .02), np.where(x < -1.6, boxd(y + .25 * (z - .60), z, .845, .60, .016, .10, .015), 1))
def rgr(x, y, z): return np.where(x < -1.6, boxd(y, z, 0, .36, .66 - .9 * np.abs(z - .36), .045, .03), 1)
def lamp(x, y, z):
    zt = zbar(y) + .014; h = .028 + .085 * sst(.44, .66, y) * sst(1.70, 1.98, x)
    return np.where(x > 1.4, np.maximum(np.maximum(z - zt, zt - h - z), 1.74 - x), 1)
def tlamp(x, y, z):
    zc = 1.045 - .02 * (y / .9) ** 2; h = .034
    return np.where(x < -1.4, np.maximum(np.abs(z - zc) - h * sst(-1.86, -2.05, x) - .002, x + 1.88), 1)
def smooth_closed(P, n=90):
    from scipy.interpolate import splprep, splev
    t, _ = splprep(np.vstack([P, P[:1]]).T, s=0, per=True); return np.array(splev(np.linspace(0, 1, n, endpoint=False), t)).T
def px(*p): return np.array([((a - 496.5) / 208, (455 - b) / 208) for a, b in p])
def tp(*p): return np.array([((a - 1498) / 194.5, (279 - b) / 194.5) for a, b in p])
def round_poly(P, it=3, rad=.05):
    R = []; n = len(P)
    for i in range(n):                                    # fixed-radius corner, quadratic blend
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        p, q = b + (a - b) * min(rad, .48 * la) / la, b + (c - b) * min(rad, .48 * lc) / lc
        for t in np.linspace(0, 1, 7): R.append((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q)
    return np.array(R)
def polyd(P, u, v):
    d = np.full(u.shape, 9.); ins = np.zeros(u.shape, bool); Q = np.roll(P, -1, 0)
    for (ax, ay), (bx, by) in zip(P, Q):
        ex, ey = bx - ax, by - ay; wx, wy = u - ax, v - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); d = np.minimum(d, np.hypot(wx - t * ex, wy - t * ey))
        c = (ay > v) != (by > v)
        with np.errstate(divide="ignore", invalid="ignore"): ins ^= c & (u < ex * (v - ay) / (ey if ey else 1e-12) + ax)
    return np.where(ins, -d, d)
DLO = round_poly(px((146, 196), (175, 171), (225, 150), (290, 138), (350, 134), (440, 134), (500, 141), (560, 160), (610, 187), (655, 217), (650, 222), (560, 220), (450, 217), (330, 213), (220, 207)), 3)
PIL_C = px((232, 215), (252, 215), (282, 125), (262, 125)); PIL_B = px((424, 225), (447, 225), (441, 120), (416, 120))
DOOR_F = round_poly(px((453, 180), (560, 190), (640, 222), (672, 240), (688, 268), (691, 310), (688, 384), (455, 389)), 2)
DOOR_R = round_poly(px((449, 180), (451, 389), (292, 387), (286, 335), (262, 292), (236, 262), (229, 225), (240, 190)), 2)
RG = np.array([(1.12, 0), (1.105, .20), (1.05, .42), (.95, .60), (.83, .715), (.72, .715), (.45, .655), (.10, .590), (-.40, .555), (-1.0, .528), (-1.5, .492), (-1.74, .455), (-1.86, .36), (-1.92, .18), (-1.935, 0)])
RG = np.vstack([RG, RG[-2:0:-1] * [1, -1]]); RG = smooth_closed(RG, 160)
HOOD = np.array([(1.10, 0), (1.09, .25), (1.02, .50), (.90, .735), (1.0, .80), (1.45, .795), (1.80, .755), (1.98, .60), (2.09, .40), (2.135, .2), (2.145, 0)]); HOOD = np.vstack([HOOD, HOOD[-2:0:-1] * [1, -1]])
GATE = round_poly(np.array([(-.70, 1.3), (.70, 1.3), (.70, 1.0), (.655, .70), (.60, .615), (-.60, .615), (-.655, .70), (-.70, 1.0)]), 2)
FLX, FLZ = -1.762, .930
def solve_dir(p, d, t0=0., t1=1.6, n=40, carve=False):
    """First surface hit from outside point p going along d (arrays Nx3)."""
    a = np.full(len(p), t0); b = np.full(len(p), t1)
    ts = np.linspace(t0, t1, 200); hit = np.zeros(len(p), bool); lo = a.copy(); hi = b.copy()
    prev = F(*(p + d * t0).T, carve=carve)
    for k in range(1, 200):
        cur = F(*(p + d * ts[k]).T, carve=carve); m = (~hit) & (prev > 0) & (cur <= 0); lo[m], hi[m] = ts[k - 1], ts[k]; hit |= m; prev = cur
    for _ in range(n):
        mid = (lo + hi) / 2; s = F(*(p + d * mid[:, None]).T, carve=carve) > 0; lo = np.where(s, mid, lo); hi = np.where(s, hi, mid)
    return p + d * ((lo + hi) / 2)[:, None], hit
def grad(P, e=.0015, carve=True):
    g = np.zeros_like(P)
    for i in range(3):
        d = np.zeros(3); d[i] = e; g[:, i] = (F(*(P + d).T, carve=carve) - F(*(P - d).T, carve=carve)) / (2 * e)
    return g
def side_pt(x, z, off=0., carve=False):
    p = np.stack([x, np.full_like(x, 1.3), z], 1); q, h = solve_dir(p, np.tile([0, -1., 0], (len(p), 1)), 0, 1.3, carve=carve)
    g = grad(q, carve=carve); g /= np.linalg.norm(g, axis=1)[:, None]; return q + g * off, g
def build(h=.009):
    x = np.arange(-2.40, 2.45, h); y = np.arange(-3 * h, 1.05, h); z = np.arange(.12, 1.75, h)
    V = np.empty((len(x), len(y), len(z)), np.float32)
    Y, Z = np.meshgrid(y, z, indexing="ij")
    for i, a in enumerate(x): V[i] = F(np.full(Y.size, a), Y.ravel(), Z.ravel(), carve=True).reshape(Y.shape)
    v, f, _, _ = marching_cubes(V, 0.); v = v * h + [x[0], y[0], z[0]]
    for _ in range(4):
        g = grad(v); g2 = (g * g).sum(1); st = F(*v.T) / np.maximum(g2, .2); v -= g * np.clip(st, -.006, .006)[:, None]
    v[np.abs(v[:, 1]) < 1e-3, 1] = 0
    f = f[(v[f][:, :, 1] > -1e-4).all(1) | (v[f][:, :, 1].mean(1) > 0)]
    v[:, 1] = np.maximum(v[:, 1], 0)
    g = grad(v); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9
    fc = v[f].mean(1); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fl = (n * g[f].mean(1)).sum(1) < 0; f[fl] = f[fl][:, ::-1]
    nz = g[f].mean(1)[:, 2]
    r = np.minimum(np.hypot(fc[:, 0] - WB, fc[:, 2] - .345), np.hypot(fc[:, 0] + WB, fc[:, 2] - .345))
    keep = ~((nz < -.75) & (fc[:, 2] < .23)) & (r > .375) & ~((r < .5) & (fc[:, 2] < .16)); f = f[keep]
    f = f[~((np.linalg.norm(v[f[:, 1]] - v[f[:, 0]], axis=1) == 0))]
    u, inv = np.unique(f, return_inverse=True); v, g, f = v[u], g[u], inv.reshape(-1, 3)
    X, Yy, Z = v.T; big = np.full(len(v), 1.); sd = (np.abs(g[:, 1]) > .3) & (Yy > .3)
    A = {}
    A["arch"] = np.minimum(np.hypot(X - WB, Z - .345), np.hypot(X + WB, Z - .345))
    A["dlo"] = np.where(sd & (Z > 1.0), polyd(DLO, X, Z), big)
    A["pil"] = np.where(sd, np.minimum(polyd(PIL_B, X, Z), polyd(PIL_C, X, Z)), big)
    A["df"] = np.where(sd, polyd(DOOR_F, X, Z), big); A["dr"] = np.where(sd, polyd(DOOR_R, X, Z), big)
    A["flap"] = np.where(sd, boxd(X, Z, FLX, FLZ, .090, .110, .032), big)
    A["hand"] = np.where(sd, np.minimum(boxd(X, Z, (275 - 496.5) / 208, (455 - 247) / 208, .112, .021, .02), boxd(X, Z, (491 - 496.5) / 208, (455 - 254) / 208, .112, .021, .02)), big)
    A["rg"] = np.where((g[:, 2] > .2) & (Z > 1.0), polyd(RG, X, Yy), big)
    q = polyd(HOOD, X, Yy); A["hoodl"] = np.where((g[:, 2] > .2) & (X > .7), q, q + np.sign(q) * .5)
    q = polyd(GATE, Yy, Z); A["gate"] = np.where((X < -1.75) & (Z < 1.12), q, q + np.sign(q) * .5)
    A["lamp"] = lamp(X, Yy, Z); A["tl"] = tlamp(X, Yy, Z); A["gr"] = np.minimum(grille(X, Yy, Z), rgr(X, Yy, Z)); A["vent"] = vent(X, Yy, Z)
    sill = np.interp(X, [-2.4, -2.1, -1.95, -1.85, 1.9, 2.0, 2.4], [.475, .475, .44, .325, .325, .30, .285])
    A["sill"] = Z - sill
    return v, f, g, A
if __name__ == "__main__":
    v, f, g, A = build(float(sys.argv[2]) if len(sys.argv) > 2 else .009)
    arch = {}
    for s, cx in (("r", -WB), ("f", WB)):
        a = np.linspace(np.radians(-28), np.radians(208), 90)
        for rr in (.392, .455): arch[f"arch_{s}_{int(rr * 1000)}"] = side_pt(cx + rr * np.cos(a), .345 + rr * np.sin(a))[0]
    dl, dn = side_pt(DLO[:, 0], DLO[:, 1], .0025)
    yy = np.linspace(-.93, .93, 181)
    def frontbar(yy, zf, xs, off):   # march inward toward the axis
        ang = np.clip(yy / .93, -1, 1) * 1.15; o = np.stack([np.full_like(yy, .9 * np.sign(xs)), yy * 0, zf(np.abs(yy))], 1)
        d = np.stack([np.cos(ang) * np.sign(xs), np.sin(ang), ang * 0], 1); p = o + d * 2.2
        zz = zf(np.abs(p[:, 1] * 0 + yy)); p[:, 2] = zz; q, h = solve_dir(p, -d, 0, 2.1); q[:, 2] = zz; gg = grad(q, carve=False); return q + gg / np.linalg.norm(gg, axis=1)[:, None] * off
    fb = frontbar(yy, lambda y: zbar(y), 1, .001); tb = frontbar(yy, lambda y: 1.045 - .02 * (y / .9) ** 2, -1, .001)
    ya = np.linspace(.3, .93, 160); pa = frontbar(ya, lambda y: zbar(y) - .040, 1, 0.); pr = np.array([pa[np.argmin(np.abs(pa[:, 1] - q))] for q in (.60, .67, .74, .805)])
    pn = grad(pr, carve=False); pn /= np.linalg.norm(pn, axis=1)[:, None]
    fb = fb[fb[:, 0] > 1.765]; tb = tb[tb[:, 0] < -1.90]
    cx = np.linspace(2.27, -2.2, 260); cp = np.stack([cx, cx * 0, cx * 0 + 2.], 1); q, _h = solve_dir(cp, np.tile([0, 0, -1.], (260, 1)), 0, 1.9); gg = grad(q, carve=False); top = q + gg / np.linalg.norm(gg, axis=1)[:, None] * .004
    fp, fn_ = side_pt(np.array([FLX]), np.array([FLZ]))
    np.savez_compressed(sys.argv[1], v=v.astype(np.float32), f=f.astype(np.int32), n=g.astype(np.float32), dlo=dl, fb=fb, tb=tb, pr=pr, pn=pn, top=top, fp=fp, fn=fn_, **{"a_" + k: A[k].astype(np.float32) for k in A}, **arch)
    print(len(v), len(f), v.min(0), v.max(0))
