"""where a stroke runs into a ring side by side with it. Two edges that lie almost on each other show a sliver: the end of the stroke looks out, or the ring steps back.
Here the edge of the stroke comes down on the edge of the ring like a plane: at one point, in the same direction and with the same bend, and ends there. Strokes that cross a ring at an angle stay as they are"""
import math, numpy as np
from fair import unit, cross, tips, SOFT, REF, B, BD
from whole import area
NEAR, FLAT = 5., 22.            # units and degrees: how close two edges have to run to count as side by side
def bends(c, t):
    """places, directions and bends of curves (..., 4, 2) at t"""
    t = np.asarray(t)[:, None]; d = 3*((1-t)**2*(c[..., None, 1, :]-c[..., None, 0, :])+2*t*(1-t)*(c[..., None, 2, :]-c[..., None, 1, :])+t*t*(c[..., None, 3, :]-c[..., None, 2, :])); e = 6*((1-t)*(c[..., None, 2, :]-2*c[..., None, 1, :]+c[..., None, 0, :])+t*(c[..., None, 3, :]-2*c[..., None, 2, :]+c[..., None, 1, :])); v = np.hypot(d[..., 0], d[..., 1])
    return (1-t)**3*c[..., None, 0, :]+3*t*(1-t)**2*c[..., None, 1, :]+3*t*t*(1-t)*c[..., None, 2, :]+t**3*c[..., None, 3, :], d/np.maximum(v, 1e-9)[..., None], cross(d, e)/np.maximum(v, 1e-2)**3, v
T40 = (np.arange(40)+.5)/40
def edge(S, dx):
    """a piece as a close row of places with direction and bend; its straight sides count too"""
    c = np.array([q for _, q in S], float)+[dx, 0]; p, t, k, v = bends(c, T40); return p.reshape(-1, 2), t.reshape(-1, 2), k.ravel(), (v/40).ravel()
f_ = lambda k: np.arcsinh(k*REF)
def touch(c, kF, E, s, side, tol, old, back):
    """the best single curve from the start of c down on the edge E near its place s. side: +1 if the ink lies on the left of the way. Gives the curve and its cost"""
    p, t, k, v = E; n = len(p); w = np.cumsum(v); near = np.argsort(np.hypot(*(p-p[s]).T))[:0]; F, tF = c[0], unit(c[1]-c[0]); L = math.dist(c[0], c[3]); pos = w-w[s]; pos = (pos+w[-1]/2) % w[-1]-w[-1]/2
    way = 1. if (t[s]@unit(c[3]-c[2])) > 0 else -1.; lo, hi = np.array([-min(70., .45*L), .12, .12]), np.array([70., .75, .75]); best = None; mid, half = (lo+hi)/2, (hi-lo)/2; ord_ = np.argsort(pos); ps = pos[ord_]
    for r, m in enumerate((13, 7, 7, 7, 7)):
        g = np.stack(np.meshgrid(*[np.linspace(a, b, m) for a, b in zip(np.maximum(lo, mid-half), np.minimum(hi, mid+half))], indexing='ij'), -1).reshape(-1, 3); i = ord_[np.clip(np.searchsorted(ps, g[:, 0]*way), 0, n-1)]; tt = t[i]*way; nn = np.stack([-tt[:, 1], tt[:, 0]], -1)*side; e = p[i]+tt*((g[:, 0]*way-pos[i])*way)[:, None]+nn*.2; d = np.hypot(*(e-F).T)[:, None]
        C = np.stack([np.broadcast_to(F, e.shape), F+tF*d*g[:, 1:2], e-tt*d*g[:, 2:], e], 1); x, _, K, v_ = bends(C, np.linspace(0, 1, 17)); f = f_(K); a = (f[:, 1:]-f[:, :-1])*4.; j1 = (f[:, -1]-f_(k[i]*way))*5.; j0 = (f[:, 0]-f_(kF))*5. if kF is not None else 0*j1
        q = x[:, 2:-1:2]; near_ = p[np.abs(pos) < 130]; D = np.minimum(np.hypot(*np.moveaxis(q[:, :, None]-old[None, None], -1, 0)).min(-1), np.hypot(*np.moveaxis(q[:, :, None]-near_[None, None], -1, 0)).min(-1))/tol; D = np.where(D > 1, D+(D-1)*6, D); z = (a*a).sum(1)*.25+j1*j1+j0*j0+(D*D).sum(1)*.5; b = int(z.argmin())
        if best is None or z[b] < best[0]: best = (z[b], C[b], D[b].max())
        mid = g[b]; half = half/3.
    return best
def back(S): return [(l, c[::-1]) for l, c in reversed(S)]
def land(P, tol, tell=None):
    """P: [(hole, rows of steps in all weights, dx in all weights)], as in whole.py. Gives the same letter with its strokes landed"""
    M = len(P[0][1]); R = {}
    for i, (h, Z, dx) in enumerate(P):
        if h: continue
        while True:
            hit = False
            for a, k in tips(Z, tol):
                n = len(Z[0]); new = {}
                for out in (0, 1):                                    # the side that runs into the round end, then the side that leaves it, walked backwards
                    Y = [[z[(a+k+j) % n] for j in range(n)] for z in Z] if out else None; Y = [back(y) for y in Y] if out else [[z[(a+j) % n] for j in range(n)] for z in Z]          # the round end stands first, its side edge last
                    m = 1
                    while m < 4 and all(not y[-m][0] and not y[-m-1][0] for y in Y) and np.median([math.dist(y[-m][1][0], y[-m][1][3]) for y in Y]) < 50 and n-m > k+1: m += 1          # a short curve beside the end belongs to it
                    if any(y[-m][0] for y in Y): continue
                    hits = []
                    for j, (h_, Z_, d_) in enumerate(P):
                        if j == i: continue
                        o = []
                        for y, z, x0, x1 in zip(Y, Z_, dx, d_):
                            E = R.setdefault((j, len(o)), edge(z, x1)); e = y[-1][1][3]+[x0, 0]; u = unit(y[-1][1][3]-y[-1][1][2]); d = np.hypot(*(E[0]-e).T); s = int(d.argmin()); o.append((d[s], abs(math.degrees(math.asin(np.clip(cross(u, E[1][s]), -1, 1)))), s))
                        if max(q[0] for q in o) < NEAR and max(q[1] for q in o) < FLAT: hits.append((max(q[0] for q in o), j, [q[2] for q in o]))
                    if not hits: continue
                    _, j, S_ = min(hits); res = []
                    for w_, (y, x0, s) in enumerate(zip(Y, dx, S_)):
                        g = 1 if area(Z[w_]) > 0 else -1; g = -g if out else g; c0 = y[-m][1]+[x0, 0]; old = np.concatenate([BD[::2]@(q+[x0, 0]) for _, q in y[-m:]]); pr = y[-m-1]; kF = None
                        if not pr[0] and abs(math.degrees(math.atan2(float(cross(pr[1][3]-pr[1][2], c0[1]-c0[0])), float((pr[1][3]-pr[1][2])@(c0[1]-c0[0]))))) < SOFT: kF = float(bends(np.array(pr[1], float), [1.])[2][0])
                        c = np.array([c0[0], c0[1], old[-1]-(y[-1][1][3]-y[-1][1][2]), old[-1]]); res.append(touch(c, kF, R[j, w_], s, g, tol[w_]*1.5, old, None))
                    new[out] = (m, [q[1]-[x0, 0] for q, x0 in zip(res, dx)]); tell is not None and tell.append((i, j, 'out' if out else 'in', round(max(q[2] for q in res), 2), [round(float(q[0]), 1) for q in res]))
                if not new: continue
                hit = True; W = []
                for w_, z in enumerate(Z):
                    r = [z[(a+k+j) % n] for j in range(n-k)]
                    if 1 in new: m, c = new[1]; r = [(False, c[w_][::-1])]+r[m:]
                    if 0 in new: m, c = new[0]; r = r[:-m]+[(False, c[w_])]
                    A, E_ = r[-1][1][3], r[0][1][0]; W.append(r+[(True, np.array([A, A+(E_-A)/3, A+(E_-A)*2/3, E_]))])
                Z = W; P[i] = (h, Z, dx); break
            if not hit: break
    return P
