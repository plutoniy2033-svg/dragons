"""sculpting tools: a body part is a sum of simple solids (ellipsoids, cones, boxes) blended into one skin"""
import numpy as np, math
F32 = np.float32
FLESH, METAL, TOOTH, EYE, CABLE, DARK, LAMP, GUM, BRASS = range(9)
def nrm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def frame(z, up=(0, 1, 0)):
    z = nrm(z); u = np.asarray(up, float); x = np.cross(u, z)
    if np.linalg.norm(x) < 1e-5: x = np.cross((1, 0, .01), z)
    x = nrm(x); return np.stack([x, np.cross(z, x), z], 1)          # columns = local axes
class Part:
    def __init__(s): s.p = []; s.origin = np.zeros(3)
    def add(s, f, lo, hi, m, k=0., sub=False): s.p.append((f, np.asarray(lo, float), np.asarray(hi, float), m, k, sub)); return s
    # ---- primitives
    def ell(s, c, r, m=FLESH, k=.12, R=None, sub=False):
        c, r = np.asarray(c, float), np.asarray(r, float); R = np.eye(3) if R is None else R; e = np.abs(R) @ r
        def f(P): q = (P - c) @ R; a = np.sqrt(((q / r) ** 2).sum(1)); b = np.sqrt(((q / (r * r)) ** 2).sum(1)); return a * (a - 1) / np.maximum(b, 1e-6)
        return s.add(f, c - e, c + e, m, k, sub)
    def cone(s, a, b, ra, rb, m=METAL, k=0., sub=False):
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L2 = d @ d + 1e-12; mr = max(ra, rb)
        def f(P): h = np.clip((P - a) @ d / L2, 0, 1); return np.linalg.norm(P - a - h[:, None] * d, axis=1) - (ra + (rb - ra) * h)
        return s.add(f, np.minimum(a, b) - mr, np.maximum(a, b) + mr, m, k, sub)
    def tube(s, pts, r, m=CABLE, k=.0, n=7, r2=None):
        pts = np.asarray(pts, float)
        if len(pts) > 2:       # smooth line through the points
            Q = []; e = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
            for i in range(len(pts) - 1):
                p0, p1, p2, p3 = e[i:i + 4]
                for t in np.linspace(0, 1, n, endpoint=False): Q.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
            pts = np.vstack([Q, pts[-1]])
        r2 = r if r2 is None else r2; A, B = pts[:-1], pts[1:]; n_ = len(A)
        def f(P):
            o = np.full(len(P), 9.)
            for i in range(n_): d = B[i] - A[i]; h = np.clip((P - A[i]) @ d / (d @ d + 1e-12), 0, 1); o = np.minimum(o, np.linalg.norm(P - A[i] - h[:, None] * d, axis=1) - (r + (r2 - r) * (i + h) / n_))
            return o
        return s.add(f, pts.min(0) - max(r, r2), pts.max(0) + max(r, r2), m, k)
    def box(s, c, h, m=METAL, k=0., R=None, rd=.02, sub=False, taper=0.):
        """taper: narrower towards local +z"""
        c, h = np.asarray(c, float), np.asarray(h, float); R = np.eye(3) if R is None else R; e = np.abs(R) @ h
        def f(P):
            q = (P - c) @ R; g = 1 - taper * np.clip((q[:, 2] / h[2] + 1) / 2, 0, 1) if taper else 1.; q = np.abs(q); hh = np.stack([h[0] * g * np.ones(len(q)), h[1] * g * np.ones(len(q)), h[2] * np.ones(len(q))], 1); w = q - (hh - rd)
            return np.linalg.norm(np.maximum(w, 0), axis=1) + np.minimum(w.max(1), 0) - rd
        return s.add(f, c - e, c + e, m, k, sub)
    def cyl(s, a, b, r, m=METAL, k=0., rd=.012, sub=False):
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d = d / L
        def f(P): q = P - (a + b) / 2; t = q @ d; rr = np.linalg.norm(q - t[:, None] * d, axis=1); w = np.stack([rr - r + rd, np.abs(t) - L / 2 + rd], 1); return np.linalg.norm(np.maximum(w, 0), axis=1) + np.minimum(w.max(1), 0) - rd
        return s.add(f, np.minimum(a, b) - r, np.maximum(a, b) + r, m, k, sub)
    def tor(s, c, ax, R_, r, m=METAL, k=0.):
        c, ax = np.asarray(c, float), nrm(ax)
        def f(P): q = P - c; t = q @ ax; rr = np.linalg.norm(q - t[:, None] * ax, axis=1); return np.hypot(rr - R_, t) - r
        return s.add(f, c - R_ - r, c + R_ + r, m, k)
    def blade(s, pts, w, t, m=METAL, side=(1, 0, 0)):
        """curved tapering blade: pts line, w height at the root, t thickness"""
        pts = np.asarray(pts, float); side = nrm(side); n = len(pts)
        def f(P):
            o = np.full(len(P), 9.)
            for i in range(n - 1):
                a, b = pts[i], pts[i + 1]; d = b - a; h = np.clip((P - a) @ d / (d @ d), 0, 1); g = 1 - (i + h) / (n - 1) * .93; q = P - a - h[:, None] * d; u = q @ side; v = np.linalg.norm(q - u[:, None] * side, axis=1); o = np.minimum(o, np.maximum(v / (w * g + .014) + np.abs(u) / (t * g ** .5 + .016) - 1, -1) * np.minimum(w, t) * g * .8)
            return o
        return s.add(f, pts.min(0) - w, pts.max(0) + w, m, 0.)
    # ---- evaluation: distance and material
    def d(s, P, mat=False, pad=.30):
        P = np.asarray(P); D = np.full(len(P), .6); M = np.zeros(len(P), np.int8)
        for f, lo, hi, m, k, sub in s.p:
            i = np.flatnonzero(np.all((P >= lo - pad) & (P <= hi + pad), axis=1))
            if not len(i): continue
            v = f(P[i]); c = D[i]
            if sub: j = -v > c; D[i] = np.maximum(c, -v); M[i[j]] = m; continue
            if k > 0: h = np.clip(.5 + .5 * (c - v) / k, 0, 1); n = c + (v - c) * h - k * h * (1 - h); 
            else: n = np.minimum(c, v)
            j = v < c; D[i] = n; M[i[j]] = m
        return (D, M) if mat else D
def bolt(s, c, ax, r=.035): c = np.asarray(c, float); ax = nrm(ax); s.cyl(c - ax * .02, c + ax * .03, r, BRASS, rd=.01)
def on(s, p, d, start=2.2):
    """walks from outside along -d until the surface: where to put a bolt or a hose"""
    d = nrm(d); q = np.asarray(p, float) + d * start
    for _ in range(60): v = float(s.d(q[None])[0]); q = q - d * min(v, .2); 
    return q
