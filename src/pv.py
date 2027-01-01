"""blender -b -P pv.py -- dragon out.png view,view [clip time]   : draws the model file as the mod does   INTERNAL"""
import sys, os, json, math, bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths; H = paths.BUILD; a = sys.argv[sys.argv.index("--") + 1:]; n, out, views = a[0], os.path.abspath(a[1]), a[2].split(","); clip, tm = (a[3], float(a[4])) if len(a) > 4 else (None, 0)
G = json.load(open(f"{H}/_out/{n}.geo.json"))["minecraft:geometry"][0]; TW, TH = G["description"]["texture_width"], G["description"]["texture_height"]; AN = json.load(open(f"{H}/_out/{n}.animation.json"))["animations"] if clip else {}
def R(r): x, y, z = (math.radians(-r[0]), math.radians(r[1]), math.radians(-r[2])); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z); return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def val(ch):
    if ch is None: return np.zeros(3)
    if isinstance(ch, list): return np.array([eval(str(v), {"math": type("M", (), {"sin": lambda d: math.sin(math.radians(d)), "cos": lambda d: math.cos(math.radians(d)), "abs": abs, "clamp": lambda v, a, b: max(a, min(b, v))}), "query": type("Q", (), {"anim_time": tm, "yaw_speed": YAW * math.sin(CLK * 1.35), **{q: 0 for q in ("head_x_rotation", "head_y_rotation", "body_x_rotation", "body_y_rotation", "ground_speed")}})}) for v in ch], float)
    if not isinstance(ch, dict): return np.full(3, float(ch))
    K = sorted((float(k), v) for k, v in ch.items()); g = lambda v: val(v.get("post", v.get("vector")) if isinstance(v, dict) else v); i = max([j for j, (t, _) in enumerate(K) if t <= tm] or [0]); j = min(i + 1, len(K) - 1); f = 0 if i == j else (tm - K[i][0]) / (K[j][0] - K[i][0]); return g(K[i][1]) * (1 - f) + g(K[j][1]) * f
YAW = float(os.environ.get('YAW', 0)); CLK = 0.; W = {}; B = {b["name"]: b for b in G["bones"]}
def world(k):
    if k in W: return W[k]
    b = B[k]; p = np.array(b["pivot"], float); r = np.array(b.get("rotation", [0, 0, 0]), float); t = np.zeros(3)
    if clip: c = AN[clip]["bones"].get(k, {}); r = r + val(c.get("rotation")); t = val(c.get("position"))
    M = R(r); z_ = val(AN[clip]['bones'].get(k, {}).get('scale', [1, 1, 1])) if clip else np.ones(3); M = M @ np.diag(z_); m = (M, p + t - M @ p)
    if "parent" in b: Q, s = world(b["parent"]); m = (Q @ M, Q @ m[1] + s)
    W[k] = m; return m
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; V, UV, L = [], [], []; OWN = []; L0, L1 = np.array((.2, 1, -.7)), np.array((-.2, 1, .7)); L0, L1 = L0 / np.linalg.norm(L0), L1 / np.linalg.norm(L1)
for b in G["bones"]:
    M, s = world(b["name"])
    for c in b.get("cubes", []):
        o, z = np.array(c["origin"], float), np.array(c["size"], float); x0, y0, z0 = o; x1, y1, z1 = o + z
        FC = {"north": [[x0, y1, z0], [x1, y1, z0], [x1, y0, z0], [x0, y0, z0]], "south": [[x1, y1, z1], [x0, y1, z1], [x0, y0, z1], [x1, y0, z1]], "east": [[x1, y1, z0], [x1, y1, z1], [x1, y0, z1], [x1, y0, z0]], "west": [[x0, y1, z1], [x0, y1, z0], [x0, y0, z0], [x0, y0, z1]], "up": [[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]], "down": [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]]}; flat = "north" not in c["uv"]
        for f_, u in c["uv"].items():
            if flat and f_ == "down": continue
            q = np.array(FC[f_], float); (U0, V0), (du, dv) = u["uv"], u["uv_size"]
            if "rotation" in c: p = np.array(c["pivot"], float); q = (q - p) @ R(c["rotation"]).T + p
            OWN.append((b['name'], q.copy())); q = q @ M.T + s; UV += [(U0 / TW, 1 - V0 / TH), ((U0 + du) / TW, 1 - V0 / TH), ((U0 + du) / TW, 1 - (V0 + dv) / TH), (U0 / TW, 1 - (V0 + dv) / TH)]; nn = np.cross(q[1] - q[0], q[3] - q[0]); nn /= np.linalg.norm(nn) + 1e-9
            g = min(1, .4 + .6 * (max(nn @ L0, 0) + max(nn @ L1, 0))) if not flat else min(1, .4 + .78 * max(abs(nn) @ abs(L0), 0)); V.append(q / 16); L += [g] * 4
V = np.array(V).reshape(-1, 3); low = V[:, 1].min(); print("BOX", V.min(0).round(2), V.max(0).round(2)); C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); me = bpy.data.meshes.new("d"); k = len(V) // 4; me.from_pydata((V @ C.T).tolist(), [], np.arange(k * 4).reshape(k, 4).tolist()); u = me.uv_layers.new(name="u"); u.data.foreach_set("uv", np.array(UV).ravel()); co = me.color_attributes.new("l", "FLOAT_COLOR", "CORNER"); q = np.ones((k * 4, 4)); q[:, :3] = np.array(L)[:, None] ** 2.2; co.data.foreach_set("color", q.ravel())
m = bpy.data.materials.new("m"); m.use_nodes = True; N = m.node_tree.nodes; l = m.node_tree.links; N.clear(); im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(f"{H}/_out/{n}.png"); im.interpolation = "Closest"; at = N.new("ShaderNodeVertexColor"); at.layer_name = "l"; mu = N.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; e = N.new("ShaderNodeEmission"); t = N.new("ShaderNodeBsdfTransparent"); ms = N.new("ShaderNodeMixShader"); o = N.new("ShaderNodeOutputMaterial"); gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
l.new(im.outputs[0], mu.inputs[6]); l.new(at.outputs[0], mu.inputs[7]); l.new(mu.outputs[2], e.inputs[0]); l.new(im.outputs[1], gt.inputs[0]); l.new(gt.outputs[0], ms.inputs[0]); l.new(t.outputs[0], ms.inputs[1]); l.new(e.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], o.inputs[0]); me.materials.append(m); bpy.context.collection.objects.link(bpy.data.objects.new("d", me))
ww = bpy.data.worlds.new("w"); sc.world = ww; ww.use_nodes = True; ww.node_tree.nodes["Background"].inputs[0].default_value = (.36, .50, .66, 1); sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 960, 600; hz = B["head"]["pivot"][2] / 16; HM = world("head"); hp = (HM[0] @ (np.array(B["head"]["pivot"]) + (0, 0, -7)) + HM[1]) / 16
from mathutils import Vector
VW = {"q": ((7, 5.5, -11), (0, 2.4, -.2), 52), "top": ((.1, 17, 1), (0, 2, 1), 52), "side": ((14, 3.2, .5), (0, 2.4, .8), 46), "front": ((0, 3, -14), (0, 2.6, 0), 52), "back": ((-6, 5.5, 13), (0, 2.6, 1), 50), "head": (tuple(hp + (1.9, .55, -1.9)), tuple(hp), 32), "face": (tuple(hp + (-1.0, .75, -4.4)), tuple(hp + (0, -.45, 0)), 40), "headf": (tuple(hp + (.4, .35, -2.7)), tuple(hp), 30), "body": ((3.4, 4.6, -4), (0, 2.7, 0), 46)}
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co
if os.environ.get("FILM"):
    VW.update(beh=((3.2, 6.4, 15), (0, 1.6, 0), 50), sideair=((15, 2.2, .5), (0, 1.8, 1.2), 58), qg=((8.5, 4.2, -10.5), (0, 1.9, .4), 50), sg=((14.5, 2.6, .6), (0, 1.7, 1.0), 44))
    BN = {}; [BN.setdefault(n_, []).append(i) for i, (n_, _) in enumerate(OWN)]; LQ = np.array([q_ for _, q_ in OWN]); E_, T_, f = VW[views[0]]; E_, T_ = Vector(C @ np.array(E_, float)), Vector(C @ np.array(T_, float)); co.location = E_; co.rotation_euler = (T_ - E_).to_track_quat("-Z", "Y").to_euler(); cam.lens_unit = "FOV"; cam.angle = math.radians(f); sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.eevee.taa_render_samples = 4; sc.render.image_settings.file_format = "JPEG"; fr = 0; NQ = np.arange(len(LQ))
    if clip in ("idle", "walk", "sit"):
        g_ = bpy.data.meshes.new("g"); g_.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); gm = bpy.data.materials.new("g"); gm.use_nodes = True; gm.node_tree.nodes.clear(); ge = gm.node_tree.nodes.new("ShaderNodeEmission"); ge.inputs[0].default_value = (.13, .22, .09, 1); go = gm.node_tree.nodes.new("ShaderNodeOutputMaterial"); gm.node_tree.links.new(ge.outputs[0], go.inputs[0]); g_.materials.append(gm); bpy.context.collection.objects.link(bpy.data.objects.new("g", g_))
    LEN = AN[clip].get("animation_length") or 1.79
    for fr in range(int(float(os.environ["FILM"]) * 24)):
        CLK = fr / 24; tm = CLK % LEN; W.clear(); Q = np.empty_like(LQ)
        for n_, ix in BN.items(): M, s = world(n_); Q[ix] = LQ[ix] @ M.T + s
        P = Q / 16; nn = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; me.vertices.foreach_set("co", (P.reshape(-1, 3) @ C.T).ravel()); g = np.minimum(1, .4 + .6 * (np.maximum(nn @ L0, 0) + np.maximum(nn @ L1, 0))); q = np.ones((len(P) * 4, 4)); q[:, :3] = np.repeat(g, 4)[:, None] ** 2.2; me.color_attributes["l"].data.foreach_set("color", q.ravel()); me.update(); sc.render.filepath = f"{out[:-4]}_{fr:04d}.jpg"; bpy.ops.render.render(write_still=True)
    views = []
for v in views: E_, T_, f = VW[v]; E_, T_ = Vector(C @ np.array(E_, float)), Vector(C @ np.array(T_, float)); co.location = E_; co.rotation_euler = (T_ - E_).to_track_quat("-Z", "Y").to_euler(); cam.lens_unit = "FOV"; cam.angle = math.radians(f); sc.render.filepath = f"{out[:-4]}_{v}.png"; bpy.ops.render.render(write_still=True)
