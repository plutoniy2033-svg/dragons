"""blender -b -P mesh.py -- dragon part/parts   INTERNAL"""
import sys, os, time, bpy, numpy as np, openvdb as vdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import drg; from drg import H; from scipy_free import islands
os.makedirs(H + "/_g", exist_ok=True); n, i, m_ = sys.argv[sys.argv.index("--") + 1:]; P = drg.parts(n); names = sorted(P, key=lambda k: -np.prod(np.max([p[2] for p in P[k][0].p], 0) - np.min([p[1] for p in P[k][0].p], 0)) / P[k][1] ** 3)[int(i)::int(m_)]
for k in names:
    s, h, tris = P[k]; lo = np.min([p[1] for p in s.p if not p[5]], 0) - .08; hi = np.max([p[2] for p in s.p if not p[5]], 0) + .08; N = np.ceil((hi - lo) / h).astype(int); A = np.empty(N, np.float32); y, z = np.meshgrid(np.arange(N[1]), np.arange(N[2]), indexing="ij")
    for a in range(0, N[0], 12): b = min(N[0], a + 12); Q = np.stack([np.repeat(np.arange(a, b), y.size), np.tile(y.ravel(), b - a), np.tile(z.ravel(), b - a)], 1) * h + lo; A[a:b] = s.d(Q).reshape(b - a, N[1], N[2])
    g = vdb.FloatGrid(.6); g.copyFromArray(A); v, q = g.convertToQuads(0.0); v = v * h + lo; q = islands(q, len(v), 60); m = bpy.data.meshes.new(k); m.from_pydata(v.tolist(), [], q.tolist()); m.update(); o = bpy.data.objects.new(k, m); bpy.context.collection.objects.link(o); o.modifiers.new("t", "TRIANGULATE"); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, tris / (2 * len(q))); d.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([x.co for x in e.vertices]); T = np.array([p.vertices for p in e.polygons]); c = V[T]; nn = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); ar = np.linalg.norm(nn, axis=1) / 2; ok = ar > 1e-6; T, c, nn = T[ok], c[ok], nn[ok]; mid = c.mean(1); u = nn / np.linalg.norm(nn, axis=1)[:, None]
    if np.mean(s.d(mid + u * .012) - s.d(mid - u * .012)) < 0: T = T[:, ::-1]
    np.savez(f"{H}/_g/{n}_{k}.npz", V=V, T=T); print("PART", n, k, N, len(q), len(T), flush=True)
