import numpy as np
def islands(q, n, least):
    """drops crumbs: connected pieces with fewer than `least` faces"""
    l = np.arange(n)
    while True:
        m = l[q].min(1); k = l.copy(); np.minimum.at(k, q.ravel(), np.repeat(m, 4)); k = k[k]
        if (k == l).all(): break
        l = k
    c = np.bincount(l[q[:, 0]], minlength=n); return q[c[l[q[:, 0]]] >= least]
