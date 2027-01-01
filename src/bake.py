"""painting tools: noise, smooth steps, mixing of colours, the light of the game"""
import math, numpy as np
from sculpt import nrm
def hsh(i, s): n = (i[:, 0] * 73856093 ^ i[:, 1] * 19349663 ^ i[:, 2] * 83492791 ^ s * 2654435) & 0x7fffffff; n = (n * 1103515245 + 12345) & 0x7fffffff; n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff; return (n >> 7) % 65536 / 65535.
def noise(P, f, s=0):
    q = P * f + 100; i = np.floor(q).astype(np.int64); u = q - i; u = u * u * (3 - 2 * u); o = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1): w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2]); o = o + w * hsh(i + (dx, dy, dz), s)
    return o
fbm = lambda P, f, s=0, n=4: sum(noise(P, f * 2 ** k, s + k * 7) * .5 ** k for k in range(n)) / sum(.5 ** k for k in range(n))
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))      # works downhill too when a > b
mix = lambda a, b, t: a + (np.asarray(b) - a) * t[:, None]
def skin_bump(P): w = P + .10 * np.stack([noise(P, 3, 50), noise(P, 3, 51), noise(P, 3, 52)], 1); return .016 * np.abs(2 * noise(w * (1, 1.2, 2.1), 5.5, 1) - 1) + .008 * np.abs(2 * noise(w * (1, 1, 1.8), 13, 2) - 1) + .003 * noise(P, 34, 3)
def metal_bump(P): return -.006 * sm(.60, .68, fbm(P, 9, 20, 3)) + .002 * noise(P, 40, 21)
def grad(f, P, e): return np.stack([f(P + d) - f(P - d) for d in np.eye(3) * e], 1) / (2 * e)
L0, L1 = nrm((.2, 1, -.7)), nrm((-.2, 1, .7))
def lit(n):       # the light an entity gets, mean over the ways it may face
    o = 0
    for a in np.arange(4) * math.pi / 4 + .2: c, s = math.cos(a), math.sin(a); m = np.stack([n[:, 0] * c - n[:, 2] * s, n[:, 1], n[:, 0] * s + n[:, 2] * c], 1); o = o + np.minimum(1, .4 + .6 * (np.maximum(m @ L0, 0) + np.maximum(m @ L1, 0)))
    return o / 4
