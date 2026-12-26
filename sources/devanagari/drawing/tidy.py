"""The fewest points for a piece of a letter, the same ones in all weights, without moving its edge.
A piece comes as 18 outlines with the same steps (lines and curves). Points stay at corners and where a curve is highest, lowest, furthest left and furthest right.
Every other point goes if one curve can take the place of its two neighbours within TOL, in every weight."""
import math, numpy as np
TOL = .4           # units of a 1000 grid: how far the edge may move at most
SMOOTH = 2.5        # degrees: up to here two steps run on into each other
U = np.linspace(0, 1, 25)[:, None]; B4 = lambda u: np.concatenate([(1-u)**3, 3*u*(1-u)**2, 3*u*u*(1-u), u**3], -1)
def pt(c, u): return B4(np.asarray(u, float).reshape(-1, 1))@c
def split(c, t):
    a, b, d, e = c; ab, bd, de = a+(b-a)*t, b+(d-b)*t, d+(e-d)*t; p, q = ab+(bd-ab)*t, bd+(de-bd)*t; m = p+(q-p)*t
    return np.array([a, ab, p, m]), np.array([m, q, de, e])
def line(a, b): return np.array([a, a+(b-a)/3, b-(b-a)/3, b])
def gap(p): return math.dist(p[0][1], p[-1][-1]) > 1e-3
def steps(p, shut=None):
    """a path as a closed row of steps: (is it a line, four places). shut: whether a last line leads back to the start, None: where there is a gap"""
    S = []; z = np.array(p[0][1]); a = z
    for s in p[1:]:
        q = np.array(s[1:], float); S.append((s[0] == 'L', line(z, q[0]) if s[0] == 'L' else np.array([z, *q]))); z = q[-1]
    if gap(p) if shut is None else shut: S.append((True, line(z, a)))
    elif S: q = S[-1][1].copy(); q[3] = a; S[-1] = (S[-1][0], q)
    return S
def unit(v): n = math.hypot(*v); return v/n if n > 1e-9 else None
def way(c, end):
    """the direction in which a step starts (0) or ends (1)"""
    q = c if not end else c[::-1]; s = 1 if not end else -1
    for k in (1, 2, 3):
        v = q[k]-q[0]
        if math.hypot(*v) > .05: return s*v/math.hypot(*v)
    return None
def fit(Q, t0, t1):
    """one curve through the ends of Q along t0 and into t1, nearest to the rest. Gives the curve and how far it is off"""
    d = np.hypot(*np.diff(Q, axis=0).T); u = np.r_[0, np.cumsum(d)]; D = u[-1]
    if D < 1e-6: return np.array([Q[0]]*4), 0.
    u /= D; ch = math.dist(Q[0], Q[-1]); best = None; T1 = -t1
    for _ in range(14):
        b = B4(u[:, None]); r = Q-np.outer(b[:, 0]+b[:, 1], Q[0])-np.outer(b[:, 2]+b[:, 3], Q[-1]); a11, a22, a12 = b[:, 1]@b[:, 1], b[:, 2]@b[:, 2], (b[:, 1]@b[:, 2])*(t0@T1); r1, r2 = b[:, 1]@(r@t0), b[:, 2]@(r@T1); dt = a11*a22-a12*a12; x, y = ((r1*a22-r2*a12)/dt, (r2*a11-r1*a12)/dt) if abs(dt) > 1e-12 else (ch/3, ch/3)
        if x < .02*ch or y < .02*ch: x, y = max(x, ch*.05), max(y, ch*.05)
        c = np.array([Q[0], Q[0]+t0*x, Q[-1]+T1*y, Q[-1]]); F = b@c; e = off(Q, c)
        if best is None or e < best[1]: best = (c, e)
        if best[1] < TOL*.2: break
        g = 3*((1-u)**2)[:, None]*(c[1]-c[0])+6*(u*(1-u))[:, None]*(c[2]-c[1])+3*(u*u)[:, None]*(c[3]-c[2]); u = np.clip(u-((F-Q)*g).sum(1)/np.maximum((g*g).sum(1), 1e-9), 0, 1); u[0], u[-1] = 0, 1; u = np.maximum.accumulate(u)
    return best
V = np.linspace(0, 1, 61)[:, None]; BV = B4(V)
def off(Q, c):
    """the largest distance between a row of points and a curve"""
    F = BV@c; E = F[1:]-F[:-1]; W = Q[:, None]-F[:-1]; r = np.clip((W*E).sum(2)/((E*E).sum(1)+1e-12), 0, 1)[..., None]; return float(np.sqrt(((W-r*E)**2).sum(2).min(1)).max())
def reach(c):
    """how far the two handles of a plain bend may go: to where they would cross. Shares of their own length, or None for a curve that bends both ways"""
    u, v, w = c[1]-c[0], c[3]-c[2], c[3]-c[0]; den = u[0]*v[1]-u[1]*v[0]
    if abs(den) < 1e-6*(1+math.hypot(*u)*math.hypot(*v)): return None
    x, y = (w[0]*v[1]-w[1]*v[0])/den, (u[0]*w[1]-u[1]*w[0])/den; return (x, y) if x > 0 and y > 0 else None
def held(c, tol):
    """the same curve with no handle past the crossing, if that is possible within tol"""
    r = reach(c)
    if r is None or min(r) >= 1: return c, 0.
    Q = BV@c; u, v = c[1]-c[0], c[2]-c[3]; best = None
    for f in (1., .96, .92, .88):
        x = min(1, r[0]*f); y = min(1, r[1]*f)
        for a in ([x] if x < 1 else np.linspace(.7, 1.6, 46)*x):
            for b in ([y] if y < 1 else np.linspace(.7, 1.6, 46)*y):
                if a > r[0] or b > r[1] or min(a*math.hypot(*u), b*math.hypot(*v)) < .12*math.dist(c[0], c[3]): continue
                q = np.array([c[0], c[0]+u*a, c[3]+v*b, c[3]]); e = off(Q[::3], q)
                if best is None or e < best[0]: best = (e, q)
    return (best[1], best[0]) if best and best[0] <= tol else (c, 0.)
def tops(c):
    """where a curve is highest, lowest, furthest left or right: [(t, axis)]"""
    o = []
    for a in (0, 1):
        p = c[:, a]; A, B, C = p[3]-3*p[2]+3*p[1]-p[0], 2*(p[2]-2*p[1]+p[0]), p[1]-p[0]; R = np.roots([A, B, C]) if abs(A) > 1e-9 else (np.array([-C/B]) if abs(B) > 1e-9 else np.array([])); o += [(float(r.real), a) for r in R if abs(r.imag) < 1e-9 and .02 < r.real < .98]
    return sorted(o)
def tidy(paths, tol=TOL, top=True, fine=False):
    """paths: one piece in all weights. Gives back rows of (is it a line, four places) for every weight, the same number everywhere. fine: points may also go to new places, a third and two thirds of the way along each curve"""
    shut = any(map(gap, paths)); Z = [steps(p, shut) for p in paths]; assert len({len(z) for z in Z}) == 1, 'steps'; M = len(Z)
    if top:                                              # a point at every extreme that all weights have in the same step
        k = 0
        while k < len(Z[0]):
            T = [[] if z[k][0] else [x for x in tops(z[k][1]) if min(np.ptp(split(z[k][1], x[0])[0][:, x[1]^1]), np.ptp(split(z[k][1], x[0])[1][:, x[1]^1])) > 1.5] for z in Z]
            if all(T) and len({t[0][1] for t in T}) == 1:
                for z, t in zip(Z, T): a, b = split(z[k][1], t[0][0]); m = a[3]; x = t[0][1]; a[2, x] = b[1, x] = m[x]; z[k:k+1] = [(False, a), (False, b)]
            k += 1
    gone = [k for k in range(len(Z[0])) if all(np.ptp(z[k][1], axis=0).max() < .05 for z in Z)]          # a step without length in every weight
    for z in Z:
        for k in reversed(gone): z.pop(k)
    new = [False]*len(Z[0])
    if fine:
        new = []
        for k in reversed(range(len(Z[0]))):
            if any(z[k][0] for z in Z): new[:0] = [False]; continue
            new[:0] = [False, True, True]
            for z in Z: a, r = split(z[k][1], 1/3); b, c = split(r, .5); z[k:k+1] = [(False, a), (False, b), (False, c)]
    n = len(Z[0]); D0 = [[way(s[1], 0) for s in z] for z in Z]; D1 = [[way(s[1], 1) for s in z] for z in Z]; size = [[math.dist(s[1][0], s[1][3])+math.dist(s[1][0], s[1][1]) for s in z] for z in Z]
    def turn(i, m, k=None):
        """the angle at the start of step i, past steps without length"""
        a, b = (i-1) % n, i
        for _ in range(n):
            if D1[m][a] is not None: break
            a = (a-1) % n
        for _ in range(n):
            if D0[m][b] is not None: break
            b = (b+1) % n
        u, v = D1[m][a], D0[m][b]; return 0. if u is None or v is None else abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0], u@v)))
    bend = np.array([[turn(i, m) for m in range(M)] for i in range(n)])
    hard = bend.max(1) > SMOOTH                          # a corner in some weight: it stays
    axis = np.zeros(n, bool)                             # an extreme: the edge runs level or upright here and is a curve on both sides
    for i in range(n):
        a = (i-1) % n
        if hard[i] or new[i] or Z[0][a][0] and Z[0][i][0]: continue
        ok = 0
        for m in range(M):
            v = D0[m][i] if D0[m][i] is not None else D1[m][a]
            if v is not None and min(abs(v)) < .012: ok += 1
        axis[i] = ok >= M*.75 and not Z[0][a][0] and not Z[0][i][0]
    lines = [all(z[i][0] for z in Z) for i in range(n)]
    P = [[(BP[k]@s[1])[:-1] for k, s in ((1 if s[0] or fine else 0, s) for s in z)] for z in Z]
    memo = {}; dead = set()
    def join(i, k):
        """steps i to i+k-1 as one step in every weight, or None"""
        if (i, k) in memo: return memo[i, k]
        if i in dead and k > 1 and (i, k-1) in memo and memo[i, k-1] is None: memo[i, k] = None; return None
        r = []; idx = [(i+j) % n for j in range(k)]; end = (i+k) % n; allline = all(lines[j] for j in idx)
        if k == 1: memo[i, k] = [(z[i][0], z[i][1], 0.) for z in Z]; return memo[i, k]
        for m in ORDER if M == 18 else range(M):
            Q = np.concatenate([P[m][j] for j in idx]+[Z[m][idx[-1]][1][3:4]]); a = next((D0[m][j] for j in idx if D0[m][j] is not None), None); b = next((D1[m][j] for j in reversed(idx) if D1[m][j] is not None), None)
            if a is None: r.append((allline, np.array([Q[0]]*3+[Q[-1]]), 0.)); continue
            if allline:
                c = line(Q[0], Q[-1]); e = off(Q, c)
                if e > tol: memo[i, k] = None; return None
                r.append((True, c, e)); continue
            th = sum(abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0], u@v))) for u, v in zip(*[[w for w in np.diff(Q[::4], axis=0) if math.hypot(*w) > 1e-6][s] for s in (slice(None, -1), slice(1, None))]))
            if th > 135: memo[i, k] = None; return None
            c, e = fit(Q[np.r_[True, np.hypot(*np.diff(Q, axis=0).T) > 1e-7]], a, b)
            if e > tol:
                memo[i, k] = None
                if e > 6*tol: dead.add(i)          # far off: longer joins from here are no better
                return None
            r.append((False, c, e))
        if M == 18: r = [r[ORDER.index(m)] for m in range(M)]
        memo[i, k] = r; return r
    stay = hard|axis; start = int(np.flatnonzero(hard)[0]) if hard.any() else int(np.flatnonzero(stay)[0]) if stay.any() else 0
    best = {0: (0., None)}                               # the shortest row of steps from start round to start
    for j in range(1, n+1):
        c = None
        for i in range(j-1, max(-1, j-(21 if fine else 9)), -1):
            if i not in best: continue
            if i < j-1 and (hard[(start+i+1) % n] or fine and axis[(start+i+1) % n]): break
            inner = sum(1 for q in range(i+1, j) if axis[(start+q) % n])
            r = join((start+i) % n, j-i)
            if r is None: continue
            v = best[i][0]+1+1.6*inner+.02*max(e for *_, e in r)/tol          # to leave out an extreme costs more than it saves
            if c is None or v < c[0]: c = (v, i)
        if c: best[j] = c
    cut = []; j = n
    while j: i = best[j][1]; cut.append((i, j)); j = i
    cut.reverse(); out = [[] for _ in range(M)]; worst = 0
    for i, j in cut:
        for o, (l, c, e) in zip(out, join((start+i) % n, j-i)):
            if not l: c, e_ = held(c, tol); e = max(e, e_)
            o.append((l, c)); worst = max(worst, e)
    return out, n+len(gone), len(cut), worst
ORDER = [8, 0, 17, 9, 4, 13, 1, 2, 3, 5, 6, 7, 10, 11, 12, 14, 15, 16]          # the outer weights first: they rule most joins out
_u = np.linspace(0, 1, 25)[:, None]; BP = {0: B4(_u), 1: B4(np.linspace(0, 1, 9)[:, None])}

WIDE_ = 1.          # what the edge may move where points in the middle of a curve go
def best(paths, tol=TOL):
    """tidy, and once more with new places for points where some are left in the middle of a curve"""
    r = tidy(paths, tol); Z = r[0]; n = len(Z[0]); loose = 0
    for i in range(n):
        if Z[0][i-1][0] or Z[0][i][0]: continue
        g = [(way(z[i-1][1], 1), way(z[i][1], 0)) for z in Z]; g = [(u, v) for u, v in g if u is not None and v is not None]; loose += max(math.degrees(abs(math.atan2(u[0]*v[1]-u[1]*v[0], u@v))) for u, v in g) < SMOOTH and np.mean([min(abs(v)) < .02 for _, v in g]) < .7
    if loose >= 1: r = min((r, tidy(paths, WIDE_), tidy(paths, WIDE_, fine=True)), key=lambda q: (q[2], q[3]))
    Z, e = straight(r[0]); return Z, r[1], len(Z[0]), max(r[3], e)
WHY = None
FLAT = 2., .017          # an edge that bends less than this, in units and as a share of its length, is a straight line
def turn(a, b): return math.nan if a is None or b is None else math.degrees(math.atan2(a[0]*b[1]-a[1]*b[0], a@b))
def straight(Z):
    """edges that are straight but for a unit or two become straight lines, in all weights or in none. The curve that follows starts along the line"""
    worst = 0.; tried = set()
    while True:
        n = len(Z[0]); runs = []
        for i in range(n):
            for k in range(1, min(4, n-2)+1):
                J = [(i+q) % n for q in range(k)]
                if all(Z[0][j][0] for j in J): continue
                ok = True
                for z in Z:
                    a, b = z[J[0]][1][0], z[J[-1]][1][3]; L = math.dist(a, b)
                    if L < 40: ok = False; break
                    v = (b-a)/L; Q = np.concatenate([BV[::4]@z[j][1] for j in J])-a; d = np.abs(Q[:, 0]*v[1]-Q[:, 1]*v[0]).max()
                    if d > min(FLAT[0], FLAT[1]*L) or (Q@v).min() < -.5 or (Q@v).max() > L+.5: ok = False; break
                if ok: runs.append((k, i))
        runs = [r for r in sorted(runs, reverse=True) if (n, r) not in tried]
        if not runs: return Z, worst
        k, i = runs[0]; tried.add((n, runs[0])); j = (i+k-1) % n; p, q = (i-1) % n, (j+1) % n; new = []; e_ = 0.
        soft = [np.median([g for g in (abs(turn(way(z[a][1], 1), way(z[b][1], 0))) for z in Z) if g == g] or [90]) < SMOOTH for a, b in ((p, i), (j, q))]
        for z in Z:
            a, b = z[i][1][0], z[j][1][3]; v = unit(b-a); w = {}
            for side, s in ((0, p), (1, q)):
                if not soft[side]: continue
                l, c = z[s]; far = way(c, side)
                if far is None: e_ = 9.; continue
                if l: e_ = max(e_, 9. if abs(turn(way(c, 1-side), v)) > .7 else 0.); continue
                f, e = fit(BV[::2]@c, *((far, v) if side == 0 else (v, far))); f, g = held(f, .4); w[s] = (False, f); e_ = max(e_, e+g)
            new.append([w.get(m, z[m]) for m in range(n)])
            new[-1][i] = (True, line(a, b)); new[-1] = [new[-1][(i+m) % n] for m in range(n) if not 0 < m < k]
        if WHY is not None: WHY.append((k, i, round(e_, 2)))
        if e_ <= 1.6: Z = new; worst = max(worst, e_, FLAT[0]*.99); tried = set()
