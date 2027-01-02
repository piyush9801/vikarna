"""a whole letter: its pieces as one shape, and round ends that lie hidden inside another stroke made plain"""
import math, numpy as np, pyclipper
from tidy import line, way, B4
K_ = 1024.; _F = B4(np.linspace(0, 1, 49)[1:, None]); NZ, EO = pyclipper.PFT_NONZERO, pyclipper.PFT_EVENODD
def area(S): return sum(float(np.dot(c[:-1, 0], c[1:, 1])-np.dot(c[1:, 0], c[:-1, 1])) for _, c in S)/2
def outline(S, hole, dx=0.):
    """a piece as a row of points, close together, the outside running left and a hole running right"""
    q = np.concatenate([c[3:4] if l else _F@c for l, c in S])+[dx, 0]; x, y = q.T; w = float(np.dot(x, np.roll(y, -1))-np.dot(np.roll(x, -1), y))
    if (w > 0) == bool(hole): q = q[::-1]
    return np.round(q*K_).astype(np.int64)
def size(R): return sum(pyclipper.Area(r) for r in R)/K_**2
def clip(kind, A, B, fa, fb):
    c = pyclipper.Pyclipper(); [c.AddPath(q, t, True) for t, R in ((pyclipper.PT_SUBJECT, A), (pyclipper.PT_CLIP, B)) for q in R if len(q) > 2 and abs(pyclipper.Area(q)) > K_]; return c.Execute(kind, fa, fb)
def union(L):
    """L: [(steps, hole, dx)]"""
    return clip(pyclipper.CT_UNION, [outline(*q) for q in L if q[0]], [], NZ, NZ)          # all in one group: a hole takes away only from what stands in its own group
def differ(a, b):
    """the area that belongs to only one of two shapes, in square units"""
    return abs(size(clip(pyclipper.CT_XOR, a, b, EO, EO)))
def bounds(a): q = np.concatenate([np.array(r) for r in a])/K_; return (*q.min(0), *q.max(0))
def caps(Z):
    """round ends: (s, k), where the k curves from s on lead half round, in every weight"""
    n = len(Z[0]); o = []
    for s in range(n):
        for k in (2, 3, 4):
            if n < k+2: break
            ok = 0
            for z in Z:
                q = [z[(s+i) % n] for i in range(k)]
                if any(l for l, _ in q): ok = -99; break
                d = [(way(c, 0), way(c, 1)) for _, c in q]
                if any(v is None for p in d for v in p): ok = -99; break
                g = [math.degrees(math.atan2(a[0]*b[1]-a[1]*b[0], a@b)) for a, b in d]; w = q[-1][1][3]-q[0][1][0]; w = w/max(math.hypot(*w), 1e-9); ok += min(g)*max(g) > 0 and 165 < abs(sum(g)) < 195 and (k > 2 or min(map(abs, g)) > 60) and abs(w@d[0][0]) < .5
            if ok == len(Z): o.append((s, k)); break
    return o
def cutoff(Z, s_, f):
    """the round end at s as a straight cut, f of the way out to its tip. f: one number, or for each weight one for either side"""
    s, k_ = s_; n = len(Z[0]); t = (s+k_-1) % n; new = []; ln = [all(z[(s+k) % n][0] for z in Z) for k in (-1, k_)]
    for z, (fa, fb) in zip(Z, f if isinstance(f, list) else [(f, f)]*len(Z)):
        r = [z[(t+1+k) % n] for k in range(n-k_)]; a, b = z[s][1][0], z[t][1][3]; d = way(z[s][1], 0); e = way(z[t][1], 1); tip = max((z[(s+i) % n][1][3] for i in range(k_-1)), key=lambda p: (p-a)@d); A, B = a+d*((tip-a)@d)*fa, b-e*((tip-b)@-e)*fb; mid = [(True, line(A, B))]
        if f != 0.:
            if ln[0]: r[-1] = (True, line(r[-1][1][0], A))
            else: mid.insert(0, (True, line(a, A)))
            if ln[1]: r[0] = (True, line(B, r[0][1][3]))
            else: mid.append((True, line(B, b)))
        new.append(r+mid)
    return new
def plain(P, most=1., rest_=5.):
    """P: [(hole, rows of steps in all weights, dx in all weights)]. Gives the same letter with plain hidden ends, and how many there were.
    Ends that lie fully inside first; then those that look out by a crumb, up to rest_ square units, where the plain cut is the cleaner edge"""
    M = len(P[0][1]); done = 0; old = None; order = (0, M-1, *range(1, M-1))
    for i, (h, Z, dx) in enumerate(P):
        if h: continue                                   # the white inside a ring is never a hidden end
        for _ in range(3):
            for s, most_ in [(s, v) for v in (most, rest_) for s in caps(Z)]:
                old = old or [union([(Z_i[m], h_i, d_i[m]) for h_i, Z_i, d_i in P]) for m in range(M)]; rest = [[outline(Z_i[m], h_i, d_i[m]) for j, (h_i, Z_i, d_i) in enumerate(P) if j != i] for m in range(M)]
                for f in (0., .3, .5, .7, .85, 1.):
                    new = cutoff(Z, s, f)
                    if all(differ(old[m], clip(pyclipper.CT_UNION, [outline(new[m], h, dx[m])]+rest[m], [], NZ, NZ)) <= most_ for m in order): break
                else:
                    if max(math.dist(z[s[0]][1][0], z[(s[0]+s[1]-1) % len(z)][1][3]) for z in Z) > 160: continue          # a bowl, not the end of a stroke
                    ok = lambda m, q: differ(old[m], clip(pyclipper.CT_UNION, [outline(cutoff([Z[m]], s, [q])[0], h, dx[m])]+rest[m], [], NZ, NZ)) <= most_
                    F = (.5, .3, .7, 0., 1., 1.3, -.4, 1.7); Q = sorted(((a, b) for a in F for b in F), key=lambda q: abs(q[0]-.5)+abs(q[1]-.5)); q = next((q for q in Q if all(ok(m, q) for m in order)), None); f = [q]*M if q else [next((q for q in Q if ok(m, q)), None) for m in range(M)]          # each side of the stroke as far as it needs to go
                    if None in f: continue
                    new = cutoff(Z, s, f)
                P[i] = (h, new, dx); Z = new; done += 1; break
            else: break
    return P, done
