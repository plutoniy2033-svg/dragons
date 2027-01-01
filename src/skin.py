"""meshes -> geometry file of the mod + one painted sheet per dragon.  python skin.py ember|violet   INTERNAL"""
import sys, os, json, math, time, numpy as np
from PIL import Image
import drg; from drg import *; import bake as B; from bake import noise, fbm, sm, mix, grad, lit
S_ = np.diag([-1., 1, 1]); OUT = H + "/_out"
PAL = {"ember": dict(top=(.095, .078, .085), mid=(.165, .125, .125), low=(.270, .150, .115), spot=(.045, .035, .040), belly=(.80, .335, .095), horn=(.300, .215, .145), tip=(.760, .640, .440), claw=(.62, .50, .34), eye=(1., .52, .10), eye2=(.80, .08, .02), soft=(.80, .30, .06), cell=.26, sheen=.20),
       "violet": dict(top=(.235, .120, .400), mid=(.385, .220, .600), low=(.560, .385, .760), spot=(.150, .065, .290), belly=(.500, .335, .710), horn=(.30, .16, .42), tip=(.80, .66, .92), claw=(.800, .690, .840), eye=(1., .66, .20), eye2=(.72, .26, .06), soft=(.330, .175, .530), cell=.17, sheen=.26)}
AX = lambda k: 0 if k.startswith(("wing", "shoulder", "fing")) else 1 if k.startswith(("leg", "arm", "feet", "hand")) else 2
def scales(P, k, cell):
    """overlapping scales round the axis of the limb -> height 0..1"""
    a = AX(k); o = [i for i in range(3) if i != a]; q = P[:, o] - np.median(P[:, o], 0) if a != 2 else P[:, :2] - (0, .22); r = np.maximum(np.hypot(q[:, 0], q[:, 1]), .05); u = np.arctan2(q[:, 0], q[:, 1]) * np.clip(np.round(r / .12) * .12, .12, 3) / cell; v = P[:, a] / cell * (1 if a == 2 else -1); h = np.zeros(len(P)); done = np.zeros(len(P), bool); b = np.floor(v / .5)
    for j in range(3): c = b + 1 - j; uu = u - .5 * (c % 2); d = np.hypot(uu - np.round(uu), (v - c * .5) * .92); i = ~done & (d < .56); h[i] = 1 - (d[i] / .56) ** 2; done |= i
    return h
def paint(s, n, k, P, N):
    C_ = PAL[n]; g = grad(s.d, P, .008); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; d = s.d(P); P = P - g * np.clip(d, -.05, .05)[:, None]; M = s.d(P - g * .004, True)[1]; g = grad(s.d, P, .010); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; bad = (g * N).sum(1) < .15; g[bad] = N[bad]
    ao = sum((e - np.clip(s.d(P + g * e), 0, e)) / e * w_ for e, w_ in ((.03, .25), (.08, .35), (.2, .4))); n0, n1, n2 = fbm(P, 1.6, 3), fbm(P, 5, 9), fbm(P, 17, 13, 3); T = lambda c: np.tile(np.asarray(c, float), (len(P), 1)); cell = C_["cell"] * (.62 if k in ("head", "jaw_low") else .8 if AX(k) != 2 else 1); hs = scales(P, k, cell); hb = lambda Q: scales(Q, k, cell)
    up = g[:, 1] if AX(k) != 0 else g[:, 1] * .55 + .25; c = mix(T(C_["mid"]), C_["top"], sm(.05, .85, up + (n0 - .5) * .9)); c = mix(c, C_["low"], sm(-.15, -.80, up + (n0 - .5) * .5)); band = sm(.58, .70, fbm(P * (.7, .7, 1.5), 1.9, 31)) * sm(-.2, .4, up); c = mix(c, C_["spot"], band * .72); c = mix(c, np.clip(np.asarray(C_["mid"]) * 1.25, 0, 1), sm(.60, .75, n1) * .35)
    c = c * (.74 + .42 * hs)[:, None]; c = mix(c, C_["low"], sm(.80, 1, hs) * sm(.50, .75, n2) * .45); c = mix(c, np.asarray(C_["spot"]) * .6, sm(.12, .0, hs) * .55)
    if n == "ember": st = np.abs(((P[:, 2] * 1.15 + .35 * np.abs(P[:, 0]) + (n0 - .5) * .5) % 1) - .5) * 2; c = mix(c, C_["spot"], sm(.62, .86, st) * sm(-.25, .35, up) * (.62 if AX(k) == 2 and k != "head" else .0)); c = mix(c, C_["low"], sm(.40, .52, st) * sm(.62, .54, st) * sm(-.2, .3, up) * (.40 if AX(k) == 2 and k != "head" else .0))
    if n == "ember":
        z_ = P + .10 * np.stack([noise(P, 4, 201), noise(P, 4, 202), noise(P, 4, 203)], 1); h_ = plates(z_, 2.5, 210); m_ = np.clip(HOT.get(k, .0) * 1.5 * sm(.45, .66, fbm(P, .85, 220)) * sm(.85, .30, up), 0, 1)
        c = mix(c, (.62, .13, .03), sm(.34, .05, h_) * m_ * .75); c = mix(c, (1., .40, .05), sm(.17, .05, h_) * m_); c = mix(c, (1., .80, .26), sm(.075, .0, h_) * m_)
    if n == "violet":          # soft pale clouds with a darker middle line, a few small stars
        cl = fbm(P * (1, 1, .8), .95, 330, 3); c = mix(c, (.735, .585, .880), sm(.515, .600, cl) * sm(.95, .55, up * sm(.0, .30, .30 - np.abs(P[:, 0]))) * .62); c = mix(c, C_["top"], sm(.27, .05, np.abs(P[:, 0])) * sm(.3, .8, up) * (.75 if AX(k) == 2 else 0)); c = mix(c, (.93, .85, 1.), dots(P, 2.0, .06, .16, .30, 77) * sm(.15, .55, up) * .7)
    f = M == SKIN; m = M == BELLY; c2 = mix(T(C_["belly"]), (.42, .12, .05) if n == "ember" else C_["mid"], sm(.45, .8, n1) * .45) * (.84 + .26 * n2)[:, None]; c[m] = c2[m]
    m = M == HORN; ring = .5 + .5 * np.sin((P[:, 2] * 1.0 + P[:, 1] * .8) * 60); t = sm(.075, .02, -s.d(P - g * .11)); c2 = mix(T(C_["horn"]), C_["tip"], np.clip(t * .8 + (n2 - .5) * .3, 0, 1)) * (.88 + .16 * ring)[:, None]; c[m] = c2[m]
    m = M == CLAW; c[m] = (T(C_["claw"]) * (.8 + .7 * n2)[:, None])[m]; m = M == SOFT; c2 = mix(T(C_["soft"]), C_["low"], sm(.35, .7, n1) * .6) * (.84 + .3 * (.5 + .5 * np.sin(P[:, 2] * 34 + P[:, 0] * 9)))[:, None]; c[m] = c2[m]
    m = M == MOUTH; c[m] = (mix(T((.85, .20, .03)), (1., .66, .16), sm(.35, .65, n1)) if n == "ember" else T((.34, .10, .20)))[m]; m = M == TOOTH; c[m] = mix(T((.95, .90, .76)), (.70, .50, .30), sm(.4, .8, n2))[m]; m = M == EYE; rr = noise(P, 40, 5); c2 = mix(T(C_["eye"]), C_["eye2"], sm(.45, -.35, g[:, 1])) * (.85 + .3 * rr)[:, None]; c[m] = c2[m]
    for e, R_, r in getattr(s, "eyes", ()):
        q = (P - e) @ R_; i = m & (np.linalg.norm(P - e, axis=1) < r * 1.6); x, y = q[:, 0] / r, q[:, 1] / r; rr = np.hypot(x, y); an = np.arctan2(y, x); c2 = mix(mix(T(C_["eye"]), C_["eye2"], sm(.30, .75, rr)), (.03, .02, .03), sm(.74, .86, rr)); c2 = c2 * (.82 + .30 * np.abs(np.sin(an * 11 + 2 * np.sin(rr * 9))))[:, None]
        pu = np.hypot(x / (.15 if n == "ember" else .27), y / (.70 if n == "ember" else .66)); c2 = mix(c2, (.01, .01, .015), sm(1.08, .92, pu)); c2 = mix(c2, (1, 1, 1), sm(.17, .11, np.hypot(x + .26, y - .30)) * .95); c[i] = c2[i]
    skin = (f | (M == BELLY) | (M == SOFT)); bw = np.where(f[:, None], grad(lambda Q: hb(Q) * .013, P, .009), np.where(((M == BELLY) | (M == HORN))[:, None], grad(lambda Q: .006 * noise(Q, 22, 8), P, .01), 0)); nd = g - (bw - g * (bw * g).sum(1)[:, None]); nd /= np.linalg.norm(nd, axis=1)[:, None]
    G = np.clip(lit(nd) / lit(N), .55, 1.45) * (1 - .50 * sm(.05, .95, ao)); hl = np.maximum(nd @ nrm((.2, .95, -.25)), 0) ** 16; em = (M == EYE); c = c * np.where(em, 1.0, G)[:, None] + (hl * ~em * np.where(skin, C_["sheen"], .22) * (1 - ao).clip(0, 1))[:, None] * np.asarray((1, .93, .80) if n == "ember" else (.93, .88, 1))
    return np.clip(c, 0, 1)
def dots(P, f, lo, hi, keep, s=0):
    """round freckles of different size -> 0..1"""
    q = P * f + 50; i = np.floor(q).astype(np.int64); o = np.zeros(len(P))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1): j = i + (a, b, c); h_ = [B.hsh(j, s + e) for e in range(5)]; d = np.linalg.norm(q - j - np.stack(h_[:3], 1), axis=1); r = lo + (hi - lo) * h_[3] ** 2; o = np.maximum(o, sm(r, r * .72, d) * (h_[4] < keep))
    return o
def plates(P, f, s=0):
    """cells: distance to the border between the two nearest points, 0 on the border"""
    q = P * f + 50; i = np.floor(q).astype(np.int64); a = np.full(len(P), 9.); b = a.copy()
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1): j = i + (x, y, z); d = np.linalg.norm(q - j - np.stack([B.hsh(j, s + e) for e in range(3)], 1), axis=1); c = d < a; b = np.where(c, a, np.minimum(b, d)); a = np.where(c, d, a)
    return b - a
# lava shows where the hide works hardest: shoulders, thighs, throat, chest
HOT = {"arm_left": 1., "leg_left": 1., "front": .85, "back": .35, "neck1": .8, "neck2": .7, "neck3": .55, "neck4": .4, "neck5": .3, "head": .35, "jaw_low": .5, "arm_low_left": .55, "leg_mid_left": .55, "wing_left": .5, "tail1": .3}
_C = {}
def chunk(a): n, k, P, N = a; _C.setdefault(n, None); _C[n] = _C[n] or drg.parts(n); return paint(_C[n][k][0], n, k, P, N)
def wing_panels(n):
    """(bone, x0, z0, x1, z1, f): f(x, z) -> rgba, everything in model pixels, left side"""
    K = SK[n]; P = K["P"]; xd, zd = P["fingers_left"][0], -5.6; xe = P["shoulder_arm_left"][0]; L1, L2, L3 = K["fing"]; tat = n == "ember"; C1, C2, C3 = ((.085, .050, .050), (.56, .150, .035), (.93, .43, .085)) if tat else ((.215, .105, .370), (.400, .235, .610), (.560, .390, .750)); r1 = lambda t, s, f: np.interp(t * f % 64, np.arange(65), np.random.RandomState(s).rand(65))
    def color(e, vein, x, z, sh=0):        # e: 0 at the bone, 1 at the edge
        Q = np.stack([x / 8, np.zeros(x.size), z / 8], 1); a, b = fbm(Q, 1.3, 61), fbm(Q, 9, 62, 3); c = mix(np.tile(C1, (x.size, 1)), C2, sm(.0, .40, e + (a - .5) * .5)); c = mix(c, C3, sm(.45, .95, e + (a - .5) * .7) * .75); c = mix(c, C1, sm(.90, 1.02, e) * (.8 if tat else .25)); c = mix(c, C1, vein * .62); c = c * (.86 + .28 * b)[:, None]
        if not tat: c = mix(c, (.97, .86, 1), dots(Q * (1, 0, 1) + (0, .5, 0), 1.5, .05, .20, .55, 90) * .75)
        if tat: h_ = plates(Q * (1, 0, 1) + .22 * np.stack([noise(Q, 1.7, 301), 0 * x, noise(Q, 1.7, 302)], 1), .62, 310); m_ = sm(.42, .60, fbm(Q, .45, 320)) * sm(1.02, .80, e) * sm(.05, .25, e); c = mix(c, (1., .55, .08), sm(.11, .03, h_) * m_ * .9); c = mix(c, (1., .86, .36), sm(.040, .0, h_) * m_)
        else: cl = fbm(Q, .42, 41, 3); c = mix(c, (.765, .620, .895), sm(.50, .585, cl) * sm(.10, .40, e) * .72); c = mix(c, (.250, .115, .415), sm(.60, .70, fbm(Q, .9, 47, 3)) * .35); c = mix(c, C1, vein * .55); c = mix(c, (.95, .88, 1.), dots(Q * (1, 0, 1) + (0, .5, 0), 1.2, .05, .13, .35, 90) * .7)
        return np.clip(c, 0, 1)
    def fan(cx, cz, a0, a1, La, Lb, sc_, seed, rays=2):
        def f(x, z):
            dx, dz = x - cx, z - cz; r = np.hypot(dx, dz); th = np.degrees(np.arctan2(dz, dx)); t = (th - a0) / (a1 - a0); R = lerp(La, Lb, t.clip(0, 1)); u = (t * (rays + 1)) % 1; R = R * (1 - sc_ * np.sin(np.pi * t.clip(0, 1)) * .8 - (.07 if tat else .115) * np.sin(np.pi * u) ** .8)
            if tat: R = R - R * (.015 + .13 * np.maximum(0, r1(t + 3, seed, 34) - .45) / .55 + .05 * r1(t + 3, seed + 1, 90))
            hole = tat & (fbm(np.stack([x / 8, np.full(x.size, seed * 3.), z / 8], 1), 1.5, 140 + seed, 3) > .70) & (r > .45 * R) if tat else np.zeros(x.size, bool)
            e = r / np.maximum(R, 1); v = np.exp(-(np.minimum(u, 1 - u) * np.radians(a1 - a0) / (rays + 1) * r / .55) ** 2); w2 = np.abs(((th * .9 + 9 * np.sin(r * .13)) / 5.5) % 1 - .5) * 2; v2 = sm(.86, 1, w2) * .45 * sm(.15, .4, e); return color(e, np.clip(v + v2, 0, 1), x, z), (e < 1) & (t > -.03) & (t < 1.03) & ~hole
        return f
    def sheet(x0, x1, z0a, z1a, sc_, seed, bone_z):
        def f(x, z):
            t = (x - x0) / (x1 - x0); cut = sm(-.30, -.02, t) * sm(1.45, 1.05, t); Z = lerp(z0a, z1a, t) * (1 - sc_ * np.sin(np.pi * t.clip(0, 1))) * (.35 + .65 * cut)
            if tat: Z = Z - 3.0 * np.maximum(0, r1(t + 5, seed, 22) - .4) / .6 - 1.4 * r1(t + 5, seed + 1, 60)
            e = (z - bone_z) / (Z - bone_z); u = np.abs(((t * 3 + .10 * np.sin(z * .12)) % 1) - .5) * 2; v = sm(.93, 1, u) * .8 + sm(.88, 1, np.abs(((t * 11 + .3 * np.sin(z * .2)) % 1) - .5) * 2) * .3; return color(e, np.clip(v, 0, 1), x, z), (e < 1) & (z > bone_z - .5)
        return f
    R = [("mem_a_left", xd - 1, zd - 1, xd + L1 + 1, zd + max(L1, L2) * .75 + 1, fan(xd, zd, 0, 46, L1, L2, .05, 1, 1)), ("mem_b_left", xd - 1, zd - 1, xd + L2 + 1, zd + max(L2, L3) * .75 + 1, fan(xd, zd, 0, 46, L2, L3, .05, 2, 1)), ("mem_arm_left", xe - 11, -7, xd + .6, zd + L3 + 1, sheet(xe, xd, L3 * .70, L3 - 6, .10, 3, -6)), ("mem_wing_left", 4, -7, xe + 9, zd + L3, sheet(4, xe, 22, L3 * .70, .06, 4, -7))]
    if not tat:
        E = extra(n); p = E["fan_left"][1]; R.append(("fan_left", p[0] - 1, p[2] - 4, p[0] + 38, p[2] + 47, fan(p[0], p[2], 4, 84, 30, 46, .02, 7, 3))); p = E["fanb_left"][1]; R.append(("fanb_left", p[0] - 1, p[2] - 1, p[0] + 17, p[2] + 21, fan(p[0], p[2], 24, 82, 16, 20, .02, 8, 2)))
    return R
def write(n, bones, img, Wd, Ht):
    r5 = lambda v: round(float(v), 4)
    PV = dict(SK[n]["P"]); BL = []; keep = lambda b: not b.startswith(("membrane", "wing_wart", "feet_finger"))
    for b in GEO["bones"]:
        k = b["name"]
        if not keep(k): continue
        p = PV[k.replace("_right", "_left")]; p = [-p[0], *p[1:]] if k.endswith("_right") else p; d = {"name": k, "pivot": [r5(v) for v in p]}; b.get("parent") and d.update(parent=b["parent"]); o = np.array(p) - np.array(b["pivot"])
        if "locators" in b: d["locators"] = {q: [r5(v) for v in np.array(z) + o] for q, z in b["locators"].items()}
        BL.append(d)
    names = {b["name"]: b for b in BL}
    for k, (par, p, *rt) in extra(n).items():
        d = {"name": k, "parent": par, "pivot": [r5(v) for v in p]}; rt and d.update(rotation=rt[0]); BL.append(d); names[k] = d
    for m_ in GEO["bones"]:       # places the mod asks for by name must exist wherever their old bone went
        if not keep(m_["name"]) and "locators" in m_: tgt = names[m_["parent"]]; q0 = np.array(names[m_["parent"]]["pivot"]) - np.array(OB[m_["parent"]]["pivot"]); tgt.setdefault("locators", {}).update({q: [r5(v) for v in np.array(z) + q0] for q, z in m_["locators"].items()})
    # bones hidden by the saddle keep their names, the finger bones are laid straight: their rest angle sits in the bone as before
    REST = {"wing_finger2": -45, "wing_finger3": -90}
    for k, cs in bones.items():
        base = k.rsplit("_", 1)[0]
        names[k]["cubes"] = cs
    geo = {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.evo_" + n, "texture_width": Wd, "texture_height": Ht, "visible_bounds_width": 24, "visible_bounds_height": 14, "visible_bounds_offset": [0, 4, 0]}, "bones": BL}]}
    os.makedirs(OUT, exist_ok=True); json.dump(geo, open(f"{OUT}/{n}.geo.json", "w"), separators=(",", ":")); Image.fromarray(img).save(f"{OUT}/{n}.png", optimize=True); print(n, "cubes", sum(map(len, bones.values())), "sheet", Wd, Ht, "MB", round(os.path.getsize(f"{OUT}/{n}.geo.json") / 1e6, 2), round(os.path.getsize(f"{OUT}/{n}.png") / 1e6, 2))
def main(n):
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); TD = lambda k: 58 if k in ("head", "jaw_low") else 34; MT = 3.4; PT = drg.parts(n); items = []; jobs = []; tris = []
    for k in PT:
        z = np.load(f"{H}/_g/{n}_{k}.npz"); td = TD(k)
        for tr in z["V"][z["T"]]:
            nn = nrm(np.cross(tr[1] - tr[0], tr[2] - tr[0])); i = int(np.argmax([np.linalg.norm(tr[(j + 1) % 3] - tr[j]) for j in range(3)])); x = nrm(tr[(i + 1) % 3] - tr[i]); zz = -nn; y = np.cross(zz, x); q = np.stack([(tr - tr[0]) @ x, (tr - tr[0]) @ y], 1); a, b = q.min(0) - 1.4 / td, q.max(0) + 1.4 / td; wh = np.maximum(np.ceil((b - a) * td).astype(int), 3); a = (a + b) / 2 - wh / td / 2; tris.append((k, td, tr[0], x, y, zz, a, wh, q))
    pn = wing_panels(n); sz = [t[7] for t in tris] + [np.array([math.ceil((p[3] - p[1]) * MT), math.ceil((p[4] - p[2]) * MT)]) for p in pn]; X = np.array(sz); Wd = 2048 if X.prod(1).sum() > 9e5 else 1024; pos = np.zeros_like(X); px = py = row = 0
    for i in np.lexsort((-X[:, 0], -X[:, 1])):
        if px + X[i, 0] > Wd: px = 0; py += row; row = 0
        pos[i] = px, py; px += X[i, 0]; row = max(row, X[i, 1])
    Ht = int(math.ceil((py + row) / 64) * 64); img = np.zeros((Ht, Wd, 4), np.uint8); by = {}
    for i, (k, td, p0, x, y, zz, a, wh, q) in enumerate(tris):
        uu, vv = np.meshgrid(np.arange(wh[0]), np.arange(wh[1])); lx = a[0] + (uu + .5) / td; ly = a[1] + (wh[1] - vv - .5) / td; e = np.full(lx.shape, 9.); ar = np.sign((q[1] - q[0])[0] * (q[2] - q[0])[1] - (q[1] - q[0])[1] * (q[2] - q[0])[0])
        for j in range(3): A, D = q[j], q[(j + 1) % 3]; dd = D - A; e = np.minimum(e, ar * (dd[0] * (ly - A[1]) - dd[1] * (lx - A[0])) / (np.linalg.norm(dd) + 1e-9))
        g = (e * td > -2.4).ravel(); by.setdefault(k, []).append(((p0 + lx.reshape(-1, 1) * x + ly.reshape(-1, 1) * y)[g], np.tile(-zz, (int(g.sum()), 1)), (uu.ravel() + pos[i, 0])[g], (vv.ravel() + pos[i, 1])[g], (e.ravel() * td)[g]))
    jobs = []; back = []
    for k, L in by.items():
        P, N, U, V, E = (np.concatenate(z) for z in zip(*L)); m = max(1, len(P) // 7000); [(jobs.append((n, k, a, b)), back.append((u, v, e))) for a, b, u, v, e in zip(*(np.array_split(z, m) for z in (P, N, U, V, E)))]
    with ProcessPoolExecutor(10) as pool:
        for c, (u, v, e) in zip(pool.map(chunk, jobs), back): img[v, u, :3] = c * 255; img[v, u, 3] = np.where(e > -.62, 255, 0)
    S = 8.0; bones = {}; r5 = lambda v: round(float(v), 4)
    def cube(k, c, wh, M, uv):       # M: axes of the plane as columns
        y = math.asin(np.clip(-M[2, 0], -1, 1)); rx, rz = math.atan2(M[2, 1], M[2, 2]), math.atan2(M[1, 0], M[0, 0]); bones.setdefault(k, []).append({"origin": [r5(c[0] - wh[0] / 2), r5(c[1] - wh[1] / 2), r5(c[2])], "size": [r5(wh[0]), r5(wh[1]), 0], "pivot": [r5(v) for v in c], "rotation": [r5(-math.degrees(rx)), r5(math.degrees(y)), r5(-math.degrees(rz))], "uv": {"north": {"uv": [int(uv[0]), int(uv[1])], "uv_size": [int(uv[2]), int(uv[3])]}}})
    for i, (k, td, p0, x, y, zz, a, wh, q) in enumerate(tris):
        c = p0 + x * (a[0] + wh[0] / td / 2) + y * (a[1] + wh[1] / td / 2); c = c * 8 + (0, 42, 0); s_ = wh / td * 8; cube(k, c, s_, np.stack([x, y, zz], 1), (*pos[i], *wh))
        if k.endswith("_left"): cube(k.replace("_left", "_right"), c * (-1, 1, 1), s_, np.stack([-(S_ @ x), S_ @ y, S_ @ zz], 1), (pos[i][0] + wh[0], pos[i][1], -wh[0], wh[1]))
    for i, (k, x0, z0, x1, z1, f) in enumerate(pn, len(tris)):
        W_, H_ = X[i]; uu, vv = np.meshgrid(np.arange(W_), np.arange(H_)); x = x0 + (uu.ravel() + .5) / MT; z = z0 + (H_ - vv.ravel() - .5) / MT; c, al = f(x, z); u, v = pos[i]; img[v:v + H_, u:u + W_, :3] = (c * 255).reshape(H_, W_, 3); img[v:v + H_, u:u + W_, 3] = np.where(al, 255, 0).reshape(H_, W_); w_, h_ = W_ / MT, H_ / MT; y = {"fan_left": 44, "fanb_left": 44}.get(k, 43.6) + .02 * (i - len(tris)); u, v, W_, H_ = int(u), int(v), int(W_), int(H_)
        bones.setdefault(k, []).append({"origin": [r5(x0), y, r5(z0)], "size": [r5(w_), .05, r5(h_)], "uv": {"up": {"uv": [u, v], "uv_size": [W_, H_]}, "down": {"uv": [u, v + H_], "uv_size": [W_, -H_]}}}); bones.setdefault(k.replace("_left", "_right"), []).append({"origin": [r5(-x0 - w_), y, r5(z0)], "size": [r5(w_), .05, r5(h_)], "uv": {"up": {"uv": [u + W_, v], "uv_size": [-W_, H_]}, "down": {"uv": [u + W_, v + H_], "uv_size": [-W_, -H_]}}})
    write(n, bones, img, Wd, Ht)
if __name__ == "__main__": main(sys.argv[1])
