"""the two grown dragons, sculpted on the bones of the mod's wyvern.  INTERNAL
working unit = 8 model pixels, y counted from the back line (42 px); front is -z, the dragon's left is +x; only the left limbs are sculpted, the right ones are mirrored"""
import sys, os, math, json, zipfile, numpy as np
import paths
H = paths.BUILD
from sculpt import Part, frame, nrm, on
SKIN, BELLY, HORN, CLAW, EYE, MOUTH, TOOTH, PUPIL, SOFT = range(9)
JAR = paths.mod(); ORIG = lambda p: json.loads(zipfile.ZipFile(JAR).read("data/uselessreptile/biscuit_roll/" + p)); GEO = ORIG("models/entity/wyvern/wyvern.geo.json")["minecraft:geometry"][0]; OB = {b["name"]: b for b in GEO["bones"]}
w = lambda x, y, z: np.array([x / 8, (y - 42) / 8, z / 8]); lerp = lambda a, b, t: a + (b - a) * t
def skel(neck, tail, arm, fore, fing, ntail, wing=(6.5, 44.3, -6.75)):
    """pivots in pixels: neck/tail joints by z, wing lengths"""
    P = {b["name"]: list(b["pivot"]) for b in GEO["bones"]}
    for i, z in enumerate(neck): P[f"neck{i + 1}" if i < 5 else "head"] = [0, 44.1 + (.5 if i > 3 else 0), z]
    hz = neck[5]; P["blink"] = [0, 43.6, hz - 2]; P["jaw_low"] = [0, 43.1, hz - 5]
    for i in range(ntail): P[f"tail{i + 1}"] = [0, 44, tail[0] + tail[1] * i]
    P["wing_left"] = list(wing); e = wing[0] + arm; P["shoulder_arm_left"] = [e, 43.6, -5.7]
    for n in ("fingers", "wing_finger1", "wing_finger2", "wing_finger3", "wing_finger4"): P[n + "_left"] = [e + fore, 43.6, -5.6]
    return dict(P=P, arm=arm, fore=fore, fing=fing, ntail=ntail, tail=tail, neck=neck)
SK = {"ember": skel((-11, -18.5, -26, -33.5, -41, -48), (17, 15), 25, 37, (70, 68, 58), 7, (7.0, 46.0, -6.0)), "violet": skel((-11, -14.5, -18, -21.5, -25, -28.5), (17, 13.5), 22, 34, (66, 60, 48), 6, (6.0, 46.0, -6.0))}
# four legs each: joints of the hind and the front ones, and the height of the sole
LIMB = {"ember": dict(leg=(6.2, 41, 11.5), leg_mid=(8, 29.5, 6.5), leg_ground=(8, 18.5, 14.5), feet=(8, 12.6, 12.6), arm=(7, 39.5, -7), arm_low=(8.4, 27.5, -2.6), hand=(8.4, 13.6, -7), sole=10.), "violet": dict(leg=(5.4, 40.5, 12.5), leg_mid=(6.8, 30, 7.8), leg_ground=(6.8, 20.5, 14.8), feet=(6.8, 15.2, 13.0), arm=(5.4, 39.5, -6.5), arm_low=(6.6, 28.5, -3.4), hand=(6.6, 16.0, -6.6), sole=13.)}
for n_, L_ in LIMB.items(): SK[n_]["P"].update({f"{k}_left": list(L_[k]) for k in ("leg", "leg_mid", "leg_ground", "feet")})
def thorn(s, a, d, L, r, m=HORN, bend=(0, 0, 0)):
    a = np.asarray(a, float); d = nrm(d); b = np.asarray(bend, float); q = [a + d * L * t + b * L * t * t for t in (0, .35, .7, 1)]; [s.cone(q[i], q[i + 1], r * (1, .74, .42)[i], r * (.74, .42, .05)[i], m) for i in range(3)]
# ================================================= ember: long, bony, spiked, huge
def E_front():
    s = Part(); c = w
    s.ell(c(0, 42, -3), (.88, .92, 1.14), SKIN, .1); s.ell(c(0, 38.6, -7), (.66, .80, .84), SKIN, .25); s.cone(c(0, 43, -7), c(0, 44, -13), .66, .54, SKIN, .2); s.cone(c(0, 42.5, 2), c(0, 43, 8), .74, .66, SKIN, .2)
    for q in (-1, 1): s.ell(c(q * 5.6, 44.2, -5.6), (.52, .46, .66), SKIN, .16); s.ell(c(q * 3.8, 40, -7.2), (.44, .62, .46), SKIN, .16); s.cone(c(q * 4.8, 45.8, -8), c(q * 3.6, 46.2, 6), .15, .13, SKIN, .12); s.ell(c(q * 4.6, 41.5, 1), (.34, .52, .7), SKIN, .16)
    for q in (-1, 1): s.ell(c(q * 6.6, 45.2, -5.8), (.40, .44, .62), SKIN, .12); [thorn(s, c(q * (6.2 + .9 * i), 47.0 - .5 * i, -7 + 2.6 * i), (q * .75, 1, .5), .62 - .08 * i, .12, HORN, (0, 0, .3)) for i in range(3)]; [s.cone(c(q * 4.6, 45, -4 + 2.1 * i), c(q * 4.4, 37.5, -5 + 2.4 * i), .075, .06, SKIN, .09) for i in range(5)]       # shoulders, ribs
    for i in range(8): z = -11 + i * 2.3; s.box(c(0, 34.2 + abs(i - 1.6) * .50 + max(0, i - 4) * .45, z), (.56 - .03 * i, .11, .175), BELLY, .03, frame((0, .12, 1)), .05)
    s.top = Part(); sk = Part(); sk.p = list(s.p)       # what the saddle has to hide lives in a part of its own
    for i, z in enumerate((-9.5, -6, -2.4, 1.2, 4.6)):
        h = (.62, .80, .92, .84, .74)[i]; T = s if i == 0 else s.top; thorn(T, c(0, 48.0, z), (0, 1, .55), h, .17, HORN, (0, 0, .35))
        for q in (-1, 1): thorn(T, on(sk, c(q * 2.9, 46.6, z + 1.4), (q * .5, 1, 0)), (q * .55, 1, .95), h * .55, .075)
    return s
def E_back():
    s = Part(); c = w; s.cone(c(0, 43, 4), c(0, 43.4, 11), .66, .62, SKIN, .1); s.cone(c(0, 43.4, 11), c(0, 44, 18), .62, .44, SKIN, .15)
    for q in (-1, 1): s.ell(c(q * 3.6, 42.2, 11.4), (.46, .60, .64), SKIN, .16); s.cone(c(q * 3.4, 46.2, 5), c(q * 1.8, 46.4, 17), .12, .09, SKIN, .1)
    for i in range(6): s.box(c(0, 37.8 + i * .42, 5 + i * 2.2), (.34 - .025 * i, .09, .155), BELLY, .03, frame((0, .20, 1)), .045)
    s.top = Part(); sk = Part(); sk.p = list(s.p)
    for i, z in enumerate((7.6, 11, 14.4)):
        h = (.70, .62, .56)[i]; thorn(s.top, c(0, 47.8 - i * .4, z), (0, 1, .65), h, .15, HORN, (0, 0, .35))
        for q in (-1, 1): thorn(s.top, on(sk, c(q * 2.5, 46, z + 1.4), (q * .5, 1, 0)), (q * .6, 1, 1), h * .55, .066)
    return s
def seg(z0, z1, r0, r1, y0=44, y1=44, n=2, spine=.36, belly=1, flat=1.):
    """a piece of neck or tail between two joints"""
    s = Part(); a, b = w(0, y0, z0), w(0, y1, z1); d = np.sign(z1 - z0); s.cone(a, b, r0, r1, SKIN, .05); s.cone(a + (0, r0 * .45, 0), b + (0, r1 * .45, 0), r0 * .74, r1 * .74, SKIN, .1)
    for q in (-1, 1): s.cone(a + (q * r0 * .55, .05, 0), b + (q * r1 * .55, .05, 0), r0 * .60, r1 * .60, SKIN, .1)
    for i in range(n):
        t = (i + .5) / n; p = a + (b - a) * t; r = lerp(r0, r1, t); L = abs(z1 - z0) / 8 / n
        if belly: s.box(p - (0, r * .92, 0), (r * .66, .070, L * .46), BELLY, .03, frame((0, -.10 * d, d)), .04)
        if spine: thorn(s, p + (0, r * 1.08, 0), (0, 1, .7), spine * (r / .4) ** .5 * (1.55 if i % 2 else 1.15), .36 * r, HORN, (0, 0, .35)); [thorn(s, p + (q * r * .80, r * .62, L * .3), (q * .8, .7, 1), spine * .56 * (r / .4) ** .5, .19 * r) for q in (-1, 1)]
    return s
RN = (.72, .64, .57, .52, .48, .46); RT = (.52, .45, .385, .32, .26, .205, .15, .09)
def E_neck(i): z = SK["ember"]["neck"]; return lambda: seg(z[i] + 1, z[i + 1] - 1, RN[i], RN[i + 1], 44, 44.1, 2, .36)
def E_tail(i):
    t = SK["ember"]["tail"]
    def f():
        s = seg(t[0] + t[1] * i - 1, t[0] + t[1] * (i + 1) + (1 if i < 6 else 6), RT[i], RT[i + 1], 44, 44, 3, .42)
        if i == 6:
            e = w(0, 44, t[0] + t[1] * 7 + 4)
            for q in (-1, 1): thorn(s, e - (0, 0, .5), (q * .75, .05, 1), 1.15, .10, HORN, (-q * .10, 0, .1)); thorn(s, e - (0, 0, 1.1), (q * .9, .05, 1), .75, .08, HORN, (-q * .1, 0, .1))
            thorn(s, e - (0, 0, .2), (0, .05, 1), 1.0, .11, HORN)
        return s
    return f
HK = 1.08       # the head against the plan
def hc(): z0 = SK["ember"]["neck"][5]; return lambda x, y, z: w(x * HK, y * HK + 44, z0 + z * HK)
def E_head():
    s = Part(); s.eyes = []; c = hc(); s.cone(c(0, 0, 3), c(0, .3, -2), .47, .50, SKIN, .1); s.ell(c(0, .8, -4), (.58, .44, .66), SKIN, .1); s.cone(c(0, 1.1, -6.5), c(0, .3, -14), .34, .22, SKIN, .10); s.ell(c(0, .2, -16), (.30, .20, .32), SKIN, .08); s.ell(c(0, -.6, -11), (.31, .13, .84), SKIN, .10)
    for q in (-1, 1):
        # the brow: a slab of bone that hangs over the eye and falls towards the nose
        s.cone(c(q * 1.0, 2.0, -11.6), c(q * 2.6, 3.0, -7.6), .085, .15, SKIN, .04); s.cone(c(q * 2.6, 3.0, -7.6), c(q * 3.6, 4.0, -3.4), .15, .19, SKIN, .05); s.cone(c(q * 1.7, 2.75, -9.6), c(q * 3.7, 3.6, -5.6), .06, .085, HORN, .02)
        s.ell(c(q * 2.9, -1.0, -3.8), (.34, .40, .56), SKIN, .10); s.cone(c(q * 3.1, .1, -7.0), c(q * 1.5, -.6, -14.6), .15, .08, SKIN, .05); s.cone(c(q * 1.75, -1.1, -7), c(q * 1.6, -1.1, -16), .13, .11, SKIN, .06)
        s.ell(c(q * 1.2, 1.05, -17.4), (.07, .05, .13), PUPIL, .015, None, True); s.cone(c(q * .9, 1.75, -16.8), c(q * 1.6, 1.3, -15.2), .07, .055, SKIN, .03); s.ell(c(q * 2.55, .35, -11), (.04, .05, .40), SKIN, .06, None, True)       # hollow cheek
        e = c(q * 2.85, 1.45, -7.3); R = frame((q, .02, -.62)); s.ell(e, (.17, .085, .16), PUPIL, .03, R, True); s.ell(e - R[:, 2] * .03, (.125, .088, .11), EYE, 0, R); s.eyes.append((e - R[:, 2] * .03, R, .120))
        [(lambda P_: [s.cone(P_[i], P_[i + 1], (.27, .235, .19, .14, .085)[i], (.235, .19, .14, .085, .015)[i], HORN) for i in range(5)])([c(q * x, y, z) for x, y, z in ((2.3, 3.2, -3.0), (3.5, 5.0, 1.6), (4.9, 7.6, 6.2), (5.7, 11.4, 9.4), (5.3, 15.4, 10.6), (4.3, 19.2, 10.2))])]; thorn(s, c(q * 3.2, 2.7, -1.8), (q * .62, .22, 1), 1.55, .17, HORN, (-q * .10, .34, 0)); thorn(s, c(q * 3.6, .4, -1.4), (q * .95, -.12, .9), 1.15, .13, HORN, (-q * .12, .1, .1)); thorn(s, c(q * 3.3, -1.7, -1.8), (q * .8, -.5, .9), .85, .11, HORN, (0, .12, .1)); thorn(s, c(q * 1.0, 4.0, -1.2), (q * .12, .7, 1), .95, .11)
        for i in range(5): thorn(s, c(q * (1.3 + .55 * i), 2.6 + .32 * i, -12 + 1.9 * i), (q * .45, 1, .6), .20 + .05 * i, .055)
        for i, L in enumerate((.30, .46, .22, .38, .20, .30, .16, .22, .13)): z = -17.2 + i * 1.25; x = 1.15 + .13 * i; p = c(q * x, -1.45, z); d = np.array([q * .10, -1, -.10 + .03 * i]); s.cone(p + (0, .05, 0), p + d * L * .55, .058, .040, TOOTH); s.cone(p + d * L * .55, p + d * L + (0, 0, .05), .040, .006, TOOTH)
    thorn(s, c(0, 1.7, -15.6), (0, 1, .35), .62, .11, HORN, (0, 0, .25)); [thorn(s, c(0, 2.2 + .42 * i, -12.4 + 2.5 * i), (0, 1, .8), .28 + .07 * i, .08) for i in range(4)]
    s.box(c(0, -1.65, -9.5), (.24, .03, 1.05), MOUTH, .02); return s
def E_jaw():
    s = Part(); c0 = hc(); T = frame((0, .13, 1)); pv = w(*SK["ember"]["P"]["jaw_low"]); c = lambda x, y, z: pv + T @ (c0(x, y, z) - pv)        # it never closes quite: the teeth show
    s.cone(c(0, -2.9, -1.5), c(0, -2.7, -16.2), .36, .19, SKIN, .1); s.ell(c(0, -2.9, -16), (.25, .15, .26), SKIN, .08)
    for q in (-1, 1):
        s.cone(c(q * 2.3, -2.3, -2.4), c(q * 1.25, -2.2, -16.2), .18, .115, SKIN, .08)
        for i, L in enumerate((.40, .20, .34, .18, .28, .15, .20, .12)): z = -16.8 + i * 1.35; p = c(q * (.98 + .16 * i), -1.75, z); d = np.array([q * .16, 1, -.06]); s.cone(p - (0, .05, 0), p + d * L * .55, .055, .038, TOOTH); s.cone(p + d * L * .55, p + d * L + (0, 0, .04), .038, .006, TOOTH)
        for i in range(4): thorn(s, c(q * (1.4 + .34 * i), -3.3, -14 + 3.2 * i), (q * .6, -.8, .9), .32 + .10 * i, .085)
    thorn(s, c(0, -3.7, -15.4), (0, -1, .35), .55, .11); s.box(c(0, -1.75, -9), (.24, .03, .95), MOUTH, .02); s.cone(c(0, -1.55, -4), c(.0, -1.2, -11), .13, .10, MOUTH, .05); s.cone(c(0, -1.2, -11), c(.3, -1.0, -14.5), .10, .03, MOUTH, .04); [s.box(c(0, -4.1 + .06 * i, -12 + 2.4 * i), (.20 + .02 * i, .05, .14), BELLY, .02, None, .03) for i in range(4)]; return s
def limbs4(n, r=1., claws=.42, spk=0):
    """hind and front legs, cat-like: strong above, thin over the paw"""
    L = LIMB[n]; J = {k: w(*v) for k, v in L.items() if k != "sole"}; g = (L["sole"] - 42) / 8; O = {}; up = np.array([0, 1., 0])
    a, b, d, f = J["leg"], J["leg_mid"], J["leg_ground"], J["feet"]; A = Part(); A.cone(a, b, .60 * r, .36 * r, SKIN, .1); A.ell(a + (b - a) * .42 + (.03, .08, .10), (.46 * r, .80 * r, .62 * r), SKIN, .16); B = Part(); B.cone(b, d, .34 * r, .20 * r, SKIN, .1); B.ell(b + (d - b) * .28 + (0, 0, .08), (.30 * r, .46 * r, .36 * r), SKIN, .14); C = Part(); C.cone(d, f, .21 * r, .20 * r, SKIN, .08); C.ell(d + (0, .02, .06), (.20 * r, .22 * r, .22 * r), SKIN, .08)
    def paw(p, z0, wd):
        F = Part(); y = g + .15 * r; q = np.array([p[0], y, p[2]]); F.cone(p, q + (0, .08, -.10), .205 * r, .24 * r, SKIN, .08); F.ell(q + (0, .02, -.18), (wd, .17 * r, .36 * r), SKIN, .10)
        for x in (-1, -.34, .34, 1): e = np.array([p[0] + x * wd * .92, y - .02, p[2] - .52 * r + abs(x) * .09]); F.ell(e, (.105 * r, .115 * r, .20 * r), SKIN, .05); thorn(F, e + (0, .01, -.12 * r), (x * .10, -.10, -1), claws, .075 * r, CLAW, (0, -.26, 0))
        return F
    O.update(leg_left=A, leg_mid_left=B, leg_ground_left=C, feet_left=paw(f, 0, .27 * r)); a, b, d = J["arm"], J["arm_low"], J["hand"]; A = Part(); A.cone(a, b, .54 * r, .33 * r, SKIN, .1); A.ell(a + (b - a) * .35 + (.05, 0, -.02), (.44 * r, .74 * r, .54 * r), SKIN, .16); B = Part(); B.cone(b, d, .32 * r, .205 * r, SKIN, .1); B.ell(b + (d - b) * .28, (.31 * r, .50 * r, .34 * r), SKIN, .14); O.update(arm_left=A, arm_low_left=B, hand_left=paw(d, 0, .29 * r))
    if spk:
        [thorn(O["arm_low_left"], b + (d - b) * t + (.05, 0, .22), (.25, .55, 1), .62 - .3 * t, .11) for t in (.05, .28, .50)]; h, m_ = J["leg_mid"], J["leg_ground"]; [thorn(O["leg_mid_left"], h + (m_ - h) * t + (.05, 0, .26), (.2, .5, 1), .55 - .25 * t, .10) for t in (.30, .55)]; thorn(O["leg_left"], h + (0, .1, -.30), (.1, .5, -1), .34, .11)
    return O
def limb_wing(n, r=1., spk=1):
    K = SK[n]; P = K["P"]; a, b, d = (w(*P[k]) for k in ("wing_left", "shoulder_arm_left", "fingers_left")); A = Part(); A.cone(a - (.25, 0, 0), b, .36 * r, .24 * r, SKIN, .1); A.ell(a + (b - a) * .35 + (0, .03, .05), ((b - a)[0] * .42, .30 * r, .36 * r), SKIN, .15); A.ell(b, (.27 * r,) * 3, SKIN, .1)
    B = Part(); B.cone(b, d, .23 * r, .15 * r, SKIN, .1); B.ell(b + (d - b) * .28 + (0, .02, .04), ((d - b)[0] * .28, .20 * r, .25 * r), SKIN, .12); B.ell(d, (.20 * r,) * 3, SKIN, .08)
    if spk: [thorn(B, b + (d - b) * t + (0, .10, -.14), (.55, .2, -1), .30 - .1 * t, .07) for t in (.12, .32, .52, .72)]; thorn(A, b + (0, .12, -.1), (.2, .5, -1), .42, .1); [thorn(A, a + (b - a) * t + (0, .26, 0), (.4, 1, .4), .24, .06) for t in (.35, .6, .85)]
    O = {"wing_left": A, "shoulder_arm_left": B}
    for i, L in enumerate(K["fing"]):
        ang = -(0, 45, 90)[i] * math.pi / 180; f = Part(); u = np.array([math.cos(ang), 0, -math.sin(ang)]); v = np.array([-u[2], 0, u[0]]); q = [d + u * L / 8 * t + (v * .20 * (t * t) * (L / 40) if i == 0 else 0) for t in (0, .3, .62, 1)]; [f.cone(q[j], q[j + 1], (.135, .10, .068)[j] * r, (.10, .068, .02)[j] * r, SKIN, .04) for j in range(3)]; [f.ell(q[j], ((.13, .10)[j - 1] * r,) * 3, SKIN, .05) for j in (1, 2)]
        O[f"wing_finger{i + 1}_left"] = f
    T = Part(); T.cone(d, d + (.02, 0, -.35), .11 * r, .085 * r, SKIN, .05); thorn(T, d + (.02, 0, -.35), (.25, -.05, -1), .55 if spk else .3, .09 * r, CLAW, (.1, -.35, 0)); O["wing_finger4_left"] = T; return O
# ================================================= violet: smooth, soft, wide face, big eyes, ear fins, a second fan at the tail
def V_front():
    s = Part(); c = w; s.ell(c(0, 42.2, -2.5), (.80, .84, 1.18), SKIN, .1); s.ell(c(0, 39.4, -6), (.62, .74, .78), SKIN, .25); s.cone(c(0, 43, -7), c(0, 44, -13), .74, .66, SKIN, .2); s.cone(c(0, 42.8, 2), c(0, 43, 8), .74, .66, SKIN, .2)
    for q in (-1, 1): s.ell(c(q * 4.8, 45.0, -5.2), (.46, .42, .66), SKIN, .2); s.ell(c(q * 4.2, 40.5, -6.6), (.44, .62, .50), SKIN, .2)
    s.top = Part()
    for i, z in enumerate((-9, -5.4, -1.8, 1.8, 5)): T_ = s if i == 0 else s.top; T_.cone(c(0, 48.0 + (.4, .7, .7, .6, .4)[i], z - 1), c(0, 49.6 + (.2, .6, .6, .5, .3)[i], z + 1.5), .115, .03, SOFT, .03)
    return s
def V_back():
    s = Part(); c = w; s.cone(c(0, 42.8, 4), c(0, 43.2, 11), .66, .64, SKIN, .1); s.cone(c(0, 43.2, 11), c(0, 44, 19), .64, .46, SKIN, .15)
    for q in (-1, 1): s.ell(c(q * 3.4, 42.4, 11.6), (.46, .62, .74), SKIN, .2)
    s.top = Part(); [s.top.cone(c(0, 48.2 - i * .5, z - 1), c(0, 49.6 - i * .5, z + 1.4), .10, .03, SOFT, .03) for i, z in enumerate((8.4, 11.8, 15))]; return s
VN = (.68, .64, .61, .59, .59, .60); VT = (.48, .40, .33, .265, .205, .15, .09)
def smooth(z0, z1, r0, r1, bump=2):
    s = seg(z0, z1, r0, r1, 44, 44.1, 2, 0, 0); a, b = w(0, 44, z0), w(0, 44.1, z1)
    for i in range(bump): t = (i + .5) / bump; r = lerp(r0, r1, t); p = a + (b - a) * t + (0, r * 1.05, 0); s.cone(p - (0, 0, .10), p + (0, .24 * r + .06, .20), .085, .025, SOFT, .03)
    return s
def V_neck(i): z = SK["violet"]["neck"]; return lambda: smooth(z[i] + 1, z[i + 1] - 1, VN[i], VN[i + 1], 1)
def V_tail(i): t = SK["violet"]["tail"]; return lambda: smooth(t[0] + t[1] * i - 1, t[0] + t[1] * (i + 1) + 1, VT[i], VT[i + 1])
def V_head():
    """broad and flat like a salamander's, short round nose, large eyes set wide, soft lobes for ears"""
    s = Part(); s.eyes = []; z0 = SK["violet"]["neck"][5]; c = lambda x, y, z: w(x, y + 44, z0 + z); s.cone(c(0, 0, 3), c(0, .8, -3), .62, .70, SKIN, .1); s.ell(c(0, 1.3, -5), (.98, .66, .98), SKIN, .12); s.ell(c(0, .3, -11), (.82, .50, .80), SKIN, .18); s.ell(c(0, -.2, -15), (.56, .36, .42), SKIN, .16)
    for q in (-1, 1):
        s.ell(c(q * 5.4, .1, -5.4), (.40, .44, .70), SKIN, .18); s.cone(c(q * 2.8, 3.9, -12.2), c(q * 5.9, 4.7, -8.2), .10, .14, SKIN, .08); s.cone(c(q * 5.9, 4.7, -8.2), c(q * 7.1, 4.2, -4.6), .14, .12, SKIN, .08); s.ell(c(q * 1.5, 1.3, -17.6), (.06, .045, .09), PUPIL, .02, None, True)
        e = c(q * 5.9, 2.0, -9.4); R = frame((q * .84, .16, -.62)); s.ell(e, (.38, .30, .15), PUPIL, .04, R, True); s.ell(e - R[:, 2] * .10, (.375, .305, .20), EYE, 0, R); s.eyes.append((e - R[:, 2] * .10, R, .36))
        for x, y, z, d, L, wd, th in ((4.4, 5.6, -2.4, (q * .30, .80, .90), 1.55, .33, .17), (6.7, 3.4, -1.6, (q * .85, .34, .95), 1.02, .22, .11), (7.0, .8, -1.8, (q * .95, -.04, .95), .80, .18, .10), (6.2, -1.6, -2.2, (q * .85, -.40, .95), .60, .14, .09), (1.7, 6.4, -4.0, (q * .15, .85, .75), .52, .11, .09)): p = c(q * x, y, z); d = nrm(d); R = frame(d, (-q * .5, 1, -.35)); s.ell(p + d * L * .40, (wd, th, L * .62), SOFT if L < 1.2 else SKIN, .07, R)
    [s.cone(c(0, 6.0 - .55 * i, -5.5 - 2.4 * i), c(0, 7.0 - .55 * i, -4.0 - 2.4 * i), .075, .025, SOFT, .03) for i in range(3)]; s.box(c(0, -1.9, -9), (.44, .02, .60), MOUTH, .02); return s
def V_jaw():
    s = Part(); z0 = SK["violet"]["neck"][5]; c = lambda x, y, z: w(x, y + 44, z0 + z); s.ell(c(0, -2.6, -6), (.84, .27, .90), SKIN, .1); s.ell(c(0, -2.5, -11.4), (.68, .22, .74), SKIN, .15); s.box(c(0, -1.9, -9), (.42, .02, .56), MOUTH, .02); s.ell(c(0, -1.85, -8.6), (.24, .06, .50), SOFT, .03); return s
def parts(n):
    """bone -> (sculpt, grid, triangles)"""
    if n == "ember": O = {"front": (E_front(), .030, 1000), "back": (E_back(), .028, 620), "head": (E_head(), .0205, 2500), "jaw_low": (E_jaw(), .0195, 1000), **{f"neck{i + 1}": (E_neck(i)(), .024, 330) for i in range(5)}, **{f"tail{i + 1}": (E_tail(i)(), .022, 360 - 25 * i) for i in range(7)}}; L = {**limbs4(n, 1.14, .50, 1), **limb_wing(n, 1.10)}
    else: O = {"front": (V_front(), .030, 760), "back": (V_back(), .030, 400), "head": (V_head(), .023, 1700), "jaw_low": (V_jaw(), .023, 320), **{f"neck{i + 1}": (V_neck(i)(), .028, 190) for i in range(5)}, **{f"tail{i + 1}": (V_tail(i)(), .026, 210) for i in range(6)}}; L = {**limbs4(n, 1.0, .22), **limb_wing(n, 1.0, 0)}
    O["spikes_front"] = (O["front"][0].top, .024, 260); O["spikes_back"] = (O["back"][0].top, .022, 200)
    T = dict(leg_left=260, leg_mid_left=240, leg_ground_left=120, feet_left=420, wing_left=300, shoulder_arm_left=330, arm_left=240, arm_low_left=260, hand_left=420, wing_finger4_left=110); O.update({k: (v, .022, T.get(k, 130)) for k, v in L.items()}); O["blink"] = (lids(n), .022, 160); return O
def lids(n):
    s = Part(); h = (E_head if n == "ember" else V_head)()
    for e, R, r in h.eyes: s.ell(e + R[:, 2] * .012, np.array((1.06, .92 if n == "ember" else 1.0, .92 if n == "ember" else .62)) * r, SKIN, 0, R)
    return s
# the bones that are not in the mod's wyvern: parent and pivot
def extra(n):
    E = {}; K = SK[n]; P = K["P"]
    for q, s in ((1, "left"), (-1, "right")):       # the skins of the wing are bones of their own: they shrink when the wing is folded
        m = lambda p: [q * p[0], *p[1:]]; E[f"mem_wing_{s}"] = (f"wing_{s}", m([P["wing_left"][0], 43.6, -5.6])); E[f"mem_arm_{s}"] = (f"shoulder_arm_{s}", m(P["shoulder_arm_left"])); E[f"mem_a_{s}"] = (f"wing_finger1_{s}", m(P["fingers_left"])); E[f"mem_b_{s}"] = (f"wing_finger2_{s}", m(P["fingers_left"]), [0, -45 * q, 0])
    for i in range(5, K["ntail"]): E[f"tail{i + 1}"] = (f"tail{i}", K["P"][f"tail{i + 1}"])
    for q, s in ((1, "left"), (-1, "right")):
        L = LIMB[n]; m = lambda k: [q * L[k][0], *L[k][1:]]; E[f"arm_{s}"] = ("front", m("arm")); E[f"arm_low_{s}"] = (f"arm_{s}", m("arm_low")); E[f"hand_{s}"] = (f"arm_low_{s}", m("hand"))
        if n == "violet": E[f"fan_{s}"] = ("tail6", [q * .8, 44, K["tail"][0] + K["tail"][1] * 5 + 5]); E[f"fanb_{s}"] = ("tail1", [q * 3.6, 44.5, 22])
    return E
