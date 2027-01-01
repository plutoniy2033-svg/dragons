"""movements of both dragons: the flight of the mod's wyvern, own ways of standing, walking and sleeping.  python anim.py   INTERNAL"""
import sys, json, copy, math, numpy as np; from drg import *
A = ORIG("animations/entity/wyvern/wyvern.animation.json"); sin = lambda d: math.sin(math.radians(d)); cos = lambda d: math.cos(math.radians(d))
def rm(r): x, y, z = -r[0], r[1], -r[2]; cx, sx, cy, sy, cz, sz = cos(x), sin(x), cos(y), sin(y), cos(z), sin(z); return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def eu(M): y = math.asin(np.clip(-M[2, 0], -1, 1)); return [-math.degrees(math.atan2(M[2, 1], M[2, 2])), math.degrees(y), -math.degrees(math.atan2(M[1, 0], M[0, 0]))]
ENV = lambda t: {"math": type("M", (), {"sin": sin, "cos": cos, "abs": abs, "clamp": lambda v, a, b: max(a, min(b, v))}), "query": type("Q", (), {"anim_time": t, **{q: 0 for q in ("yaw_speed", "head_x_rotation", "head_y_rotation", "body_x_rotation", "body_y_rotation", "ground_speed")}})}
def val(ch, t):
    if ch is None: return np.zeros(3)
    if isinstance(ch, list): return np.array([eval(str(v), ENV(t)) for v in ch], float)
    K = sorted((float(k), v) for k, v in ch.items()); g = lambda v: val(v.get("post", v.get("vector")) if isinstance(v, dict) else v, t); i = max([j for j, (q, _) in enumerate(K) if q <= t] or [0]); j = min(i + 1, len(K) - 1); f = 0 if i == j else (t - K[i][0]) / (K[j][0] - K[i][0]); return g(K[i][1]) * (1 - f) + g(K[j][1]) * f
class Rig:
    def __init__(s, n): s.B = {b["name"]: b for b in json.load(open(f"{H}/_out/{n}.geo.json"))["minecraft:geometry"][0]["bones"]}
    def world(s, k, bones, t):
        b = s.B[k]; p = np.array(b["pivot"], float); c = bones.get(k, {}); M = rm(np.array(b.get("rotation", [0, 0, 0])) + val(c.get("rotation"), t)); m = (M, p + val(c.get("position"), t) - M @ p)
        if "parent" in b: Q, z = s.world(b["parent"], bones, t); m = (Q @ M, Q @ m[1] + z)
        return m
    def at(s, k, bones, t): M, z = s.world(k, bones, t); return M @ np.array(s.B[k]["pivot"], float) + z
def two(h, tgt, l1, l2, pole):
    d = tgt - h; L = min(np.linalg.norm(d), (l1 + l2) * .998); L = max(L, abs(l1 - l2) * 1.02); u = nrm(d); c = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); v = nrm(np.asarray(pole, float) - u * (np.asarray(pole, float) @ u)); return h + u * l1 * c + v * l1 * math.sqrt(1 - c * c), h + u * L
def axes(x, z): x = nrm(x); z = np.asarray(z, float); z = nrm(z - x * (z @ x)); return np.stack([x, np.cross(z, x), z], 1)
def key(T, V): return {f"{t:.4f}": {"post": [round(float(q), 3) for q in v], "lerp_mode": "catmullrom"} for t, v in zip(T, V)}
def unwrap(V): V = [np.array(v, float) for v in V]; [V.__setitem__(i, V[i] - 360 * np.round((V[i] - V[i - 1]) / 360)) for i in range(1, len(V))]; return V
def mir(V): return [np.array(v) * (1, -1, -1) for v in V]
def lay(rig, bones, T, f, half):
    """f(t) -> rotations of the left limbs; the right ones do the same half a turn later (half) or at once"""
    L = [f(t) for t in T]; n = len(T) - 1
    for k in L[0]:
        v = unwrap([q[k] for q in L]); bones[k + "_left"] = {**bones.get(k + "_left", {}), "rotation": key(T, v), "position": [0, 0, 0]}; r = [v[(i + n // 2) % n] for i in range(n)] + [v[n // 2]] if half else v; bones[k + "_right"] = {**bones.get(k + "_right", {}), "rotation": key(T, unwrap(mir(r))), "position": [0, 0, 0]}
def fold(bones, sw=.30, sa=.26, sf=.24):
    for q in ("left", "right"):
        for k, z in (("mem_wing", (1, 1, sw)), ("mem_arm", (1, 1, sa)), ("mem_a", (1, 1, sf)), ("mem_b", (1, 1, sf))): bones[f"{k}_{q}"] = {"scale": list(z)}
HQ = "-query.head_x_rotation/5"; HY = "-(query.head_y_rotation-query.body_y_rotation)/6"
# what differs between the light cat and the heavy old one
CFG = {"violet": dict(crouch=1.6, fx=7.2, fz=-8.5, hx=7.4, hz=14.5, neck=(-15, -13, -8, -1, 4), head=30, wneck=(-7, -6, -3, 1, 3), whead=11, tail=(-9, -5, 0, 4, 5, 5), chest=-4, walk=1.25, step=8.5, lift=5.5, roll=2.6, beat=1.45, amp=33, wing=(.52, .36, .70), wrist=(.20, .10, -.88), fing=(-134, -103, -71), hint=(.16, -.34, 1), fold=(.58, .40, .40)),
       "ember": dict(crouch=1.2, fx=9.4, fz=-9.5, hx=9.0, hz=14.5, neck=(-17, -16, -8, 5, 12), head=27, wneck=(-6, -7, -2, 6, 9), whead=8, tail=(-11, -6, -1, 4, 6, 7, 6), chest=-5, walk=1.9, step=10, lift=7, roll=3.6, beat=2.15, amp=30, wing=(.55, .62, .62), wrist=(.45, .50, -.66), fing=(-108, -80, -52), hint=(.2, -.55, .5), fold=(.70, .66, .60))}
def quad(rig, an, n):
    c_ = CFG[n]; P = SK[n]["P"]; l1, l2 = SK[n]["arm"], SK[n]["fore"]; L = LIMB[n]; J = {k: np.array(v, float) for k, v in L.items() if k != "sole"}; SO = L["sole"]; NT = SK[n]["ntail"]; FA = [J[k] for k in ("arm", "arm_low", "hand")]; HA = [J[k] for k in ("leg", "leg_mid", "leg_ground")]; h_s, a_s = J["hand"][1] - SO, J["leg_ground"][1] - SO
    turn = lambda d0, d1: axes(d1, (1, 0, 0)) @ axes(d0, (1, 0, 0)).T
    def wings(bones, up=1., out=0., wav=1.6, per=8.):
        def f(t):
            M, z = rig.world("front", bones, t); h = M @ np.array(P["wing_left"], float) + z; k = wav * sin(t * 360 / per); a, b = c_["wing"], c_["wrist"]; el = h + nrm((a[0] + out, a[1] * up + k * .010, a[2])) * l1; wr = el + nrm((b[0] + out, b[1] * up + k * .014, b[2])) * l2; A1 = axes(el - h, (-.2, -.8, .6)); A2 = axes(wr - el, c_["hint"]); return {"wing": eu(M.T @ A1), "shoulder_arm": eu(A1.T @ A2), "fingers": [0, 0, 0], **{f"wing_finger{i + 1}": [0, c_["fing"][i], 0] for i in range(3)}, "wing_finger4": [0, 20, 0]}
        return f
    def limb(bones, par, names, K, x, z, pole, step=0, lift=0, ph0=0., sole=0., per=2., duty=.62):
        a, b = np.linalg.norm(K[1] - K[0]), np.linalg.norm(K[2] - K[1])
        def f(t):
            M, o = rig.world(par, bones, t); h = M @ K[0] + o; ph = (t / per + ph0) % 1
            if ph < duty: s_, y_, k_ = -1 + 2 * ph / duty, 0, 0                      # the paw stays on the ground, the body moves over it
            else: q = (ph - duty) / (1 - duty); s_, y_, k_ = 1 - 2 * (q * q * (3 - 2 * q)), math.sin(math.pi * q) ** .8, math.sin(math.pi * q)
            tg = np.array([x, sole + y_ * lift, z + s_ * step]); kn, an_ = two(h, tg, a, b, pole); W1, W2 = turn(K[1] - K[0], kn - h), turn(K[2] - K[1], an_ - kn); W3 = rm([32 * k_ if step else 0, 0, 0]); return {names[0]: eu(M.T @ W1), names[1]: eu(W1.T @ W2), names[2]: eu(W2.T @ W3)}
        return f
    fore = lambda b, **k: limb(b, "front", ("arm", "arm_low", "hand"), FA, **{**dict(x=c_["fx"], z=c_["fz"], pole=(.12, 0, 1), sole=h_s), **k}); hind = lambda b, **k: limb(b, "back", ("leg", "leg_mid", "leg_ground"), HA, **{**dict(x=c_["hx"], z=c_["hz"], pole=(.12, 0, -1), sole=a_s), **k})
    def common(b, y, neck, head, sway, per=8.):
        w_ = 360 / per; b["dragon"] = {"rotation": [0, 0, 0], "position": [0, f"{y}+math.sin(query.anim_time*{w_:.3f})*0.3", 0]}
        for i in range(5): b[f"neck{i + 1}"] = {"rotation": [f"{neck[i]}+math.sin(query.anim_time*{w_:.3f}-{i * 22})*1.1{HQ}", HY, 0]}
        b["head"] = {"rotation": [f"{head}+math.sin(query.anim_time*{w_:.3f}-120)*1.5{HQ}", HY, f"math.sin(query.anim_time*{w_:.3f}*0.5)*4"]}
        for i in range(NT): b[f"tail{i + 1}"] = {"rotation": [c_["tail"][i], f"math.sin(query.anim_time*{w_:.3f}-{i * 34})*{sway * (.6 + .16 * i):.2f}", 0]}
        for q, s in ((1, "left"), (-1, "right")):
            b[f"feet_{s}"] = {"rotation": [0, 0, 0]}
            if n == "violet": b[f"fan_{s}"] = {"rotation": [0, -20 * q, f"{-q}*(9+math.sin(query.anim_time*{w_:.3f}-150)*6)"]}; b[f"fanb_{s}"] = {"rotation": [0, -14 * q, -12 * q]}
        if n == "ember": b["jaw_low"] = {"rotation": [f"-3-math.sin(query.anim_time*{w_:.3f})*3", 0, 0]}
    Y0 = -SO - c_["crouch"]; T8 = np.linspace(0, 8, 9)
    for c, T in (("idle", T8), ("dance", np.linspace(0, 1.5, 7))): b = {}; common(b, Y0, c_["neck"], c_["head"], 4.); b["front"] = {"rotation": key(T, [(c_["chest"] + .7 * sin(t * 45), 0, 0) for t in T])}; b["back"] = {"rotation": [0, 0, 0]}; lay(rig, b, T, fore(b), False); lay(rig, b, T, hind(b), False); lay(rig, b, T, wings(b), False); an[c] = {"loop": True, "animation_length": float(T[-1]), "bones": b}
    W = c_["walk"]; T = np.linspace(0, W, 17); b = {}; common(b, Y0 - .5, c_["wneck"], c_["whead"], 6., W); w_ = 360 / W; r = c_["roll"]         # one side after the other, hind paw first; the shoulders roll, the head stays quiet
    b["dragon"]["position"] = key(T, [(0, Y0 - .6 + .6 * sin(2 * w_ * t + 40), 0) for t in T]); b["front"] = {"rotation": key(T, [(1.5 * sin(2 * w_ * t), 3.2 * sin(w_ * t + 90), r * sin(w_ * t)) for t in T])}; b["back"] = {"rotation": key(T, [(0, -3.6 * sin(w_ * t + 90), -r * .9 * sin(w_ * t - 90)) for t in T])}; b["head"]["rotation"][2] = f"-math.sin(query.anim_time*{w_:.3f})*{r}"; b["neck1"]["rotation"][1] = f"-math.sin(query.anim_time*{w_:.3f}+90)*3.2{HY}"
    lay(rig, b, T, hind(b, step=c_["step"], lift=c_["lift"], per=W), True); lay(rig, b, T, fore(b, step=c_["step"], lift=c_["lift"], ph0=.75, per=W), True); lay(rig, b, T, wings(b, 1.05, 0, 2.4, W), False); an["walk"] = {"loop": True, "animation_length": W, "bones": b}
    # rest: the light one curls up and sleeps, the old one lies like a sphinx and watches
    b = {}; br = lambda t: sin(t * 45); K_ = lambda f: key(T8, [f(t) for t in T8]); lie = n == "violet"; common(b, 0, (0,) * 5, 0, 0); b["dragon"] = {"rotation": [0, 0, 0], "position": K_(lambda t: (0, (-32.2 if lie else -30.5) + .35 * br(t), 0))}; b["front"] = {"rotation": K_(lambda t: (.6 * br(t) - (0 if lie else 9), 12 if lie else 0, 0))}; b["back"] = {"rotation": K_(lambda t: (-.5 * br(t), -12 if lie else 0, 0))}
    if lie:
        for i, y in enumerate((16, 19, 21, 19, 14)): b[f"neck{i + 1}"] = {"rotation": [(5, 3, 0, -3, -4)[i], y, 0]}
        b["head"] = {"rotation": K_(lambda t: (.6 + .3 * br(t), 14, 4))}; b["blink"] = {"scale": [1, 1, 1]}
        for i, y in enumerate((-30, -36, -40, -38, -30, -18)): b[f"tail{i + 1}"] = {"rotation": [(-13, 2, 6, 5, 1, 0)[i], y, 0]}
    else:
        for i in range(5): b[f"neck{i + 1}"] = {"rotation": [f"{(-16, -15, -6, 7, 14)[i]}+math.sin(query.anim_time*45-{i * 22})*1.2{HQ}", HY, 0]}
        b["head"] = {"rotation": [f"26+math.sin(query.anim_time*45-120)*1.5{HQ}", HY, 0]}
        for i, y in enumerate((-8, -14, -20, -24, -24, -20, -14)): b[f"tail{i + 1}"] = {"rotation": [(-14, -2, 6, 6, 3, 1, 0)[i], y, 0]}
    if lie:
        for q, s in ((1, "left"), (-1, "right")): b[f"fan_{s}"] = {"rotation": [0, -30 * q, 0]}
    lay(rig, b, T8, fore(b, x=c_["fx"] + (2 if lie else 1.5), z=-19, pole=(1, .7, .5), sole=h_s), False); lay(rig, b, T8, hind(b, x=c_["hx"] + 5.5, z=8, pole=(1, .6, -.7), sole=a_s - 1), False); lay(rig, b, T8, wings(b, .95 if lie else 1.15, .02, .8), False); an["sit"] = {"loop": True, "animation_length": 8.0, "bones": b}
    for c in ("idle", "walk", "dance", "sit"): fold(an[c]["bones"], *(np.array(c_["fold"]) * (.8 if c == "sit" else 1)).round(2).tolist())
    # ---- in the air: long glides on raised wings; the beat goes down fast and comes up slowly, joint after joint; the tail follows late and swings out in the turns
    B_ = c_["beat"]
    def air(c, per, A, bias, sweep, bend, tip, leg):
        d = an[c]; d["animation_length"] = per; d["loop"] = True; b = d["bones"]; w_ = 360 / per; T = np.linspace(0, per, 17); wave = lambda t, lag: math.cos(math.radians(w_ * t - lag) + .42 * math.sin(math.radians(w_ * t - lag)))
        lay(rig, b, T, lambda t: {"wing": [6 * math.sin(math.radians(w_ * t)) * A / 30, sweep, -(bias + A * wave(t, 0))], "shoulder_arm": [0, bend, -(-.35 * bias + A * .50 * wave(t, 52))], "fingers": [0, tip, -(-.25 * bias + A * .62 * wave(t, 98))], "wing_finger1": [0, 0, 0], "wing_finger2": [0, -.4 * tip, 0], "wing_finger3": [0, -.7 * tip, 0], "wing_finger4": [0, 0, 0]}, False)
        p = b["dragon"].get("position"); b["dragon"]["position"] = [0, f"{-37 if n == 'ember' else -36}-math.cos(query.anim_time*{w_:.3f}-60)*{(1.3 if n == 'ember' else 2.2) * A / 32:.2f}", 0]; b["dragon"]["rotation"] = [0, 0, "query.yaw_speed*4"]
        for i in range(5): b[f"neck{i + 1}"] = {"rotation": [f"math.cos(query.anim_time*{w_:.3f}-{30 + i * 18})*{A * .06:.2f}-(query.head_x_rotation-query.body_x_rotation)/6", f"-query.yaw_speed*0.8{HY}", 0]}
        b["head"] = {"rotation": [f"7-math.cos(query.anim_time*{w_:.3f}-110)*{A * .10:.2f}-(query.head_x_rotation-query.body_x_rotation)/6", HY, "-query.yaw_speed*2.5"]}
        for i in range(NT): b[f"tail{i + 1}"] = {"rotation": [f"{(2, 1, 0, -1, -1, -1, 0)[i]}-math.cos(query.anim_time*{w_:.3f}-{70 + i * 30})*{1.2 + A * .11:.2f}-query.body_x_rotation/9", f"query.yaw_speed*{1.6 + .5 * i:.1f}+math.sin(query.anim_time*{w_ / (1 if A < 10 else 2):.3f}-{i * 32})*{2.2 + .4 * i:.1f}" if A < 10 else f"query.yaw_speed*{1.6 + .5 * i:.1f}", "query.yaw_speed*1.5"]}
        for q, s in ((1, "left"), (-1, "right")):
            b[f"arm_{s}"] = {"rotation": [f"{66 + leg}+math.sin(query.anim_time*{w_:.3f})*3", 0, -5 * q]}; b[f"arm_low_{s}"] = {"rotation": [16, 0, 0]}; b[f"hand_{s}"] = {"rotation": [44, 0, 0]}; b[f"leg_{s}"] = {"rotation": [f"{70 + leg}+math.sin(query.anim_time*{w_:.3f}-40)*3", 0, -4 * q]}; b[f"leg_mid_{s}"] = {"rotation": [20, 0, 0]}; b[f"leg_ground_{s}"] = {"rotation": [-8, 0, 0]}; b[f"feet_{s}"] = {"rotation": [48, 0, 0]}
            if n == "violet": b[f"fan_{s}"] = {"rotation": [0, f"{-6 * q}+query.yaw_speed*2", f"{-q}*(7+math.cos(query.anim_time*{w_:.3f}-250)*{3 + A * .40:.1f})-query.yaw_speed*3"]}; b[f"fanb_{s}"] = {"rotation": [0, 0, f"{-q}*(6+math.cos(query.anim_time*{w_:.3f}-90)*{2 + A * .2:.1f})"]}
    air("fly.straight", B_, c_["amp"], 6, 4, -6, -4, 0); air("fly.glide", B_ * 3.2, 3.2, 12, 3, -5, -6, 6); air("fly.down", B_ * 1.6, 3.5, 5, 12, -50, -14, 14)
    for c in ("fly.idle", "fly.back", "fly.attack"):
        b = an[c]["bones"]; w_ = 360 / (an[c].get("animation_length") or 1.7917)
        for q, s in ((1, "left"), (-1, "right")): b[f"arm_{s}"] = {"rotation": [f"30+math.sin(query.anim_time*{w_:.3f})*6", 0, -9 * q]}; b[f"arm_low_{s}"] = {"rotation": [-38, 0, 0]}; b[f"hand_{s}"] = {"rotation": [40, 0, 0]}
        if n == "violet":
            for q, s in ((1, "left"), (-1, "right")): b[f"fan_{s}"] = {"rotation": [0, 0, f"{-q}*(6+math.sin(query.anim_time*{w_:.3f}-70)*14)"]}
        for i in range(5): b[f"neck{i + 1}"] = {"rotation": [f"{((-10, -8, -4, 2, 6) if n == 'violet' else (-14, -11, -3, 9, 13))[i]}{HQ}", HY, 0]}
        b["head"] = {"rotation": [f"16{HQ}", HY, 0]}
def main(n):
    a = copy.deepcopy(A); rig = Rig(n); an = a["animations"]
    for c in an.values():
        c["bones"] = {k: v for k, v in c.get("bones", {}).items() if k in rig.B}
        if "jaw_low" in c["bones"]:          # the jaw of the mod's model rests upside down, ours does not
            neg = lambda v: [f"-({v[0]})", *v[1:]] if isinstance(v, list) else {t: ({**z, **{k: neg(z[k]) for k in ("post", "pre", "vector") if k in z}} if isinstance(z, dict) else neg(z)) for t, z in v.items()} if isinstance(v, dict) else f"-({v})"; J = c["bones"]["jaw_low"]; "rotation" in J and J.update(rotation=neg(J["rotation"]))
        for i in range(5, SK[n]["ntail"]):
            if "tail5" in c["bones"]: c["bones"][f"tail{i + 1}"] = c["bones"]["tail5"]
    quad(rig, an, n)
    an["blink"]["bones"] = {"blink": {"scale": {"0.0": [.01, .01, .01], "3.2": [.01, .01, .01], "3.24": [1, 1, 1], "3.40": [1, 1, 1], "3.44": [.01, .01, .01], "3.5": [.01, .01, .01]}}}
    # the rider does not bob with the body: on a big one a deep bob pushes his eyes into the back
    import re
    for k, c in an.items():
        if k in ("fly.idle", "fly.back") and "dragon" in c["bones"]: p = c["bones"]["dragon"].get("position"); c["bones"]["dragon"]["position"] = json.loads(re.sub(r"\*(5\.5|3\.5)(?=\D|$)", lambda m: "*1.2" if n == "ember" else "*2", json.dumps(p)).replace('"-35', '"-37' if n == "ember" else '"-35.5')) if p else p
    for k, c in an.items():
        if k != "blink": c["bones"].setdefault("blink", {"scale": [.01, .01, .01]})
        if k.startswith("fly"): [c["bones"].setdefault(f"{m}_{q}", {"scale": [1, 1, 1]}) for m in ("mem_wing", "mem_arm", "mem_a", "mem_b") for q in ("left", "right")]
    json.dump(a, open(f"{H}/_out/{n}.animation.json", "w"), separators=(",", ":"))
if __name__ == "__main__": [main(n) for n in (sys.argv[1:] or ("ember", "violet"))]
