"""curves that change their bend slowly. Where two curves meet, the edge may bend much harder on one side than on the other, go flat between two bends or keep a trace of a corner:
the eye feels a bump there, even when it cannot name it. Each run of curves gets new lengths for its handles, its inner points slide along the edge, and the edge stays where it was within a few units.
The points stay the same ones in every weight"""
import math, numpy as np
SOFT = 8.            # degrees: up to here two curves are meant to run on into each other
NS = 12; _t = np.linspace(0, 1, NS)
B = np.stack([(1-_t)**3, 3*_t*(1-_t)**2, 3*_t*_t*(1-_t), _t**3], 1); D1 = np.stack([3*(1-_t)**2, 6*_t*(1-_t), 3*_t*_t], 1); D2 = np.stack([6*(1-_t), 6*_t], 1)
_d = np.linspace(0, 1, 41)[:, None]; BD = np.hstack([(1-_d)**3, 3*_d*(1-_d)**2, 3*_d*_d*(1-_d), _d**3])
REF = 150.           # below this radius the bend is compared as a ratio, above it as a difference
def unit(v): return v/np.maximum(np.hypot(v[..., 0], v[..., 1]), 1e-9)[..., None]
def cross(a, b): return a[..., 0]*b[..., 1]-a[..., 1]*b[..., 0]
def curves(x, run):
    """the curves of one run for many sets of numbers: x (sets, 2n handles as logs of their length, n-1 slides, n-1 turns). Gives (sets, n, 4, 2)"""
    P, T, H, idx, closed = run; n = H.shape[1]; h = np.exp(x[:, :2*n]).reshape(-1, n, 2)*H[idx]; m = P.shape[1]; P_, T_ = P[idx].copy(), T[idx].copy()
    k = m if closed else m-2; s, a = x[:, 2*n:2*n+k], x[:, 2*n+k:2*n+2*k]; q = slice(None) if closed else slice(1, -1); c, z = np.cos(a), np.sin(a); t = T_[:, q]; t = np.stack([t[..., 0]*c-t[..., 1]*z, t[..., 0]*z+t[..., 1]*c], -1); P_[:, q] = P_[:, q]+t*s[..., None]
    t0, t1 = T_.copy(), T_.copy(); t0[:, q] = t; t1[:, q] = t
    if not closed: t0[:, 0] = run[1][idx][:, 0]; t1[:, -1] = run[1][idx][:, -1]
    i = np.arange(n); j = (i+1) % m; a_, b_ = P_[:, i], P_[:, j]; return np.stack([a_, a_+t0[:, i]*h[..., :1], b_-t1[:, j]*h[..., 1:], b_], 2)
def bend(c):
    d = np.einsum('ti,bnik->bntk', D1, c[:, :, 1:]-c[:, :, :-1]); e = np.einsum('ti,bnik->bntk', D2, c[:, :, 2:]-2*c[:, :, 1:-1]+c[:, :, :-2]); v = np.hypot(d[..., 0], d[..., 1]); return cross(d, e)/np.maximum(v, 1e-2)**3, v
def away(p, Q):
    """how far points (sets, s, 2) are from the old edge (sets, q, 2), with a sign"""
    a, b = Q[:, None, :-1], Q[:, None, 1:]; e = b-a; w = p[:, :, None]-a; r = np.clip((w*e).sum(-1)/np.maximum((e*e).sum(-1), 1e-9), 0, 1); v = w-r[..., None]*e; d = (v*v).sum(-1); k = d.argmin(-1); g = np.take_along_axis
    return np.sqrt(g(d, k[..., None], -1)[..., 0]+1e-12)*np.sign(g(cross(np.broadcast_to(e, w.shape), w), k[..., None], -1)[..., 0]+1e-12)
def foot(p, Q):
    """for points (weights, s, 2): the place and the direction of the nearest bit of the old edge"""
    a, e = Q[:, None, :-1], (Q[:, 1:]-Q[:, :-1])[:, None]; w = p[:, :, None]-a; r = np.clip((w*e).sum(-1)/np.maximum((e*e).sum(-1), 1e-9), 0, 1); d = ((w-r[..., None]*e)**2).sum(-1); k = d.argmin(-1)[..., None]; i = np.arange(len(p))[:, None]; E = unit(e)[i, 0, k[..., 0]]; q = (a+r[..., None]*e)[i, np.arange(p.shape[1])[None], k[..., 0]]
    return q, np.stack([-E[..., 1], E[..., 0]], -1)
def cost(x, run, F, tol, free):
    c = curves(x, run); k, v = bend(c); f = np.arcsinh(k*REF); L = ((v[..., 1:]+v[..., :-1])/2).sum((1, 2))/(NS-1); ds = (v[..., 1:]+v[..., :-1])/2/(NS-1); n = c.shape[1]
    a = (f[..., 1:]-f[..., :-1])*np.sqrt(L[:, None, None]/np.maximum(ds, .2)); i = np.arange(n if run[4] else n-1); j = (i+1) % n; J = (f[:, i, -1]-f[:, j, 0])*6.
    p = np.einsum('ti,bnik->bntk', B, c)[:, :, 1:-1]; o = ((p.reshape(len(x), -1, 2)-F[0][run[3]])*F[1][run[3]]).sum(-1)/tol[run[3]][:, None]; o = np.where(np.abs(o) > 1, o+np.sign(o)*(np.abs(o)-1)*5, o)
    return np.concatenate([a.reshape(len(x), -1)*.5, J, o*free, x*.02], 1)
def solve(P, T0, H, Q, tol, free, fixed, closed):
    """P: the points of a run in every weight, T0: the directions there, H: the handles"""
    M, n = H.shape[0], H.shape[1]; k = P.shape[1] if closed else P.shape[1]-2; N = 2*n+2*k; x = np.zeros((M, N)); lim = np.concatenate([np.full((M, 2*n), 1.1), np.repeat(tol[:, None]*6, k, 1), np.full((M, k), .12)], 1); lim[:, 2*n+k:][:, fixed] = 1e-9
    lim[:, 2*n:2*n+k] = np.minimum(lim[:, 2*n:2*n+k], .45*np.minimum(*(np.hypot(*np.moveaxis(P[:, a]-P[:, b], -1, 0)) for a, b in (((np.arange(k)+(0 if closed else 1)), (np.arange(k)+(0 if closed else 1))-1), ((np.arange(k)+(0 if closed else 1)), (np.arange(k)+(1 if closed else 2)) % P.shape[1])))))
    step = np.array([.004]*(2*n)+[.05]*k+[.001]*k); mu = np.full(M, .03); idx = np.arange(M); I = np.repeat(idx, N); mid = lambda x: np.einsum('ti,bnik->bntk', B, curves(x, (P, T0, H, idx, closed)))[:, :, 1:-1].reshape(M, -1, 2)
    for _ in range(16):
        F = foot(mid(x), Q); r = cost(x, (P, T0, H, idx, closed), F, tol, free); e = (r*r).sum(1); e0 = e.copy()
        y = np.repeat(x, N, 0)+np.tile(np.diag(step), (M, 1)); J = (cost(y, (P, T0, H, I, closed), F, tol, free).reshape(M, N, -1)-r[:, None])/step[None, :, None]; A = np.einsum('mir,mjr->mij', J, J); g = np.einsum('mir,mr->mi', J, r); dg = np.einsum('mii->mi', A)
        better = np.zeros(M, bool)
        for _ in range(4):
            d = np.linalg.solve(A+np.einsum('mi,ij->mij', dg*mu[:, None]+1e-6, np.eye(N)), -g[..., None])[..., 0]; z = np.clip(x+d, -lim, lim); rz = cost(z, (P, T0, H, idx, closed), F, tol, free); ez = (rz*rz).sum(1); ok = (ez < e*(1-1e-5)) & ~better
            x[ok], r[ok], e[ok] = z[ok], rz[ok], ez[ok]; better |= ok; mu = np.where(ok, mu*.4, np.where(better, mu, mu*5))
            if better.all(): break
        if (e > e0*.997).all(): break
    return x
def rough(c):
    """how badly each joint and each curve of a run bends: (weights,) for c (weights, n, 4, 2)"""
    k, v = bend(c); return k, v
def faults(c, closed, lo=1.5):
    """the worst fault of a run in each weight: a jump at a joint, a flat place between two bends, a short hard bend"""
    k, v = bend(c); M, n = c.shape[:2]; o = np.zeros(M); ds = (v[..., 1:]+v[..., :-1])/2/(NS-1)
    for i in range(n if closed else n-1):
        j = (i+1) % n; a, b = k[:, i, -1], k[:, j, 0]; q = np.maximum(abs(a), abs(b))/np.maximum(np.minimum(abs(a), abs(b)), 1e-6); w = np.minimum(1.6, 100*abs(abs(a)-abs(b))); o = np.maximum(o, np.where(a*b > 0, (q-1)*np.maximum(.25, w)/1.1, np.where(abs(a-b) > 1/250, 3, 0)))
        u, t = c[:, i, 3]-c[:, i, 2], c[:, j, 1]-c[:, j, 0]; g = np.degrees(np.abs(np.arctan2(cross(u, t), (u*t).sum(-1)))); o = np.maximum(o, g/.8)
    for m in range(M):
        s = np.concatenate([[0], np.cumsum(np.concatenate([np.r_[d, 0] for d in ds[m]]))])[:-1]; K = k[m].ravel(); x = np.arange(0, s[-1], 4.)
        if len(x) < 18: continue
        z = np.interp(x, s+np.arange(len(s))*1e-6, K); z = z*np.sign(np.median(z)); N = len(z)
        for i in range(5, N-5):
            l, r = z[max(0, i-22):i].max(), z[i+1:i+23].max(); h = min(l, r)
            if h > 1/400 and z[i] < .5*h and z[i] > -1/900 and z[i] <= z[i-3:i+4].min(): o[m] = max(o[m], (h/max(z[i], 1/3000)-1)/1.6)
            if z[i] > 1/90 and z[i] >= z[i-4:i+5].max():
                h = max(z[max(0, i-12):i].min(), z[i+1:i+13].min(), 1/2000)
                if z[i] > 2.4*h: o[m] = max(o[m], (z[i]/h-1)/2)
    return o
def tips(Z, tol):
    """the round ends of strokes: (first step, how many), no wider than a stroke and turning the way the whole piece turns"""
    from whole import area, caps
    n = len(Z[0]); g = np.sign([area(z) for z in Z]); o = []
    for a, k in caps(Z):
        q = [[z[(a+i) % n][1] for i in range(k)] for z in Z]; w = np.array([math.dist(x[0][0], x[-1][3]) for x in q]); t = np.array([sum(cross(x[3]-x[0], y[3]-y[0]) for x, y in zip(z, z[1:])) for z in q])
        if (w < tol*30).all() and (np.sign(t) == g).all() and not any({(a+i) % n for i in range(k)} & {(b+i) % n for i in range(l)} for b, l in o): o.append((a, k))
    return o
def merged(Z, tol):
    """a very short curve between two others holds nothing and often keeps a corner: it becomes part of the curve beside it"""
    from tidy import fit
    i = 0
    while i < len(Z[0]) and len(Z[0]) > 4:
        n = len(Z[0]); c = np.array([z[i][1] for z in Z], float); L = np.hypot(*(c[:, 3]-c[:, 0]).T); done = False
        if not any(z[i][0] for z in Z) and np.median(L) < 11 and L.max() < 26:
            best = None
            for a, b in ((i-1, i), (i, (i+1) % n)):
                if any(z[a][0] or z[b][0] for z in Z): continue
                A, B_ = np.array([z[a][1] for z in Z], float), np.array([z[b][1] for z in Z], float); u, v = A[:, 3]-A[:, 2], B_[:, 1]-B_[:, 0]; g = np.degrees(np.abs(np.arctan2(cross(u, v), (u*v).sum(-1))))
                if g.max() > 30: continue
                new = []; e = 0.
                for x, y, t in zip(A, B_, tol):
                    Q = np.concatenate([(BD[::2]@x)[:-1], BD[::2]@y]); f, o = fit(Q[np.r_[True, np.hypot(*np.diff(Q, axis=0).T) > 1e-7]], unit(x[1]-x[0]), unit(y[3]-y[2])); new.append(f); e = max(e, o/t)
                if best is None or e < best[0]: best = (e, a % n, b, new)
            if best and best[0] < 1.:
                _, a, b, new = best
                Z = [[(False, f) if k == a else z[k] for k in range(n) if k != b] for z, f in zip(Z, new)]; done = True
        if not done: i += 1
    return [[(l, c) for l, c in z] for z in Z]
def rising(Z, tol, slope=0.):
    """a slanting straight that turns into the level by a few degrees just before its highest or lowest point: one soft curve instead of a straight and a crumb"""
    from tidy import fit
    i = 0
    while i < len(Z[0]) and len(Z[0]) > 4:
        n = len(Z[0]); j = (i+1) % n; A, C_ = np.array([z[i][1] for z in Z], float), np.array([z[j][1] for z in Z], float); done = False
        for a, b in ((A, C_), (C_, A)):                                # the straight first, or the curve first
            l, c = (i, j) if a is A else (j, i)
            if not all(z[l][0] for z in Z) or any(z[c][0] for z in Z): continue
            d = unit(a[:, 3]-a[:, 0]); g = np.degrees(np.abs(np.arctan2(cross(unit(c_ := b[:, 1]-b[:, 0]), unit(b[:, 3]-b[:, 2])), (unit(c_)*unit(b[:, 3]-b[:, 2])).sum(-1)))); u, v = A[:, 3]-A[:, 2], C_[:, 1]-C_[:, 0]; k = np.degrees(np.abs(np.arctan2(cross(u, v), (u*v).sum(-1)))); far = b[:, 3]-b[:, 2] if a is A else b[:, 1]-b[:, 0]; L = np.hypot(*(b[:, 3]-b[:, 0]).T)
            if g.max() > 13 or g.min() < .8 or k.max() > 2.5 or np.median(np.abs(unit(far)[:, 1])) > .03 or L.max() > 140 or np.median(np.abs(d[:, 1])) < .02: continue
            new = []; e = 0.
            for x, y, t in zip(A, C_, tol):
                Q = np.concatenate([(BD[::2]@x)[:-1], BD[::2]@y]); f, o = fit(Q[np.r_[True, np.hypot(*np.diff(Q, axis=0).T) > 1e-7]], unit(x[1]-x[0]), unit(y[3]-y[2])); new.append(f); e = max(e, o/t)
            if e < 1.5: Z = [[(False, f) if q == i else z[q] for q in range(n) if q != j] for z, f in zip(Z, new)]; done = True; break
        if not done: i += 1
    return Z
def loosened(Z, slope=0.):
    """a short straight piece between two bends that turn the same way is no bar and no upright: it may bend along with them"""
    n = len(Z[0]); out = [list(z) for z in Z]
    for i in range(n):
        if not all(z[i][0] for z in Z) or any(z[i-1][0] or z[(i+1) % n][0] for z in Z): continue
        R = np.array([[z[(i+k) % n][1] for k in (-1, 0, 1)] for z in Z], float); d = unit(R[:, 1, 3]-R[:, 1, 0]); u, v = unit(R[:, 0, 3]-R[:, 0, 2]), unit(R[:, 2, 1]-R[:, 2, 0]); w0, w1 = unit(R[:, 0, 1]-R[:, 0, 0]), unit(R[:, 2, 3]-R[:, 2, 2]); L = np.hypot(*(R[:, 1, 3]-R[:, 1, 0]).T)
        if L.max() > 260 or min((u*d).sum(1).min(), (d*v).sum(1).min()) < .99: continue
        s0, s1 = cross(w0, u), cross(v, w1)
        if not ((s0 > .01) & (s1 > .01)).all() and not ((s0 < -.01) & (s1 < -.01)).all(): continue
        if abs(d[:, 1]).max() < .007 or abs(d[:, 0]).max() < .007 or slope and abs(d[:, 0]-slope*d[:, 1]).max() < .007: continue          # a bar or an upright
        for z in out: z[i] = (False, z[i][1])
    return out
RAY = (np.arange(24)+.5)/24; BR = np.stack([(1-RAY)**3, 3*RAY*(1-RAY)**2, 3*RAY**2*(1-RAY), RAY**3], 1); DR = np.stack([(1-RAY)**2, 2*RAY*(1-RAY), RAY**2], 1)*3
def width(R, hole=False):
    """how thick the stroke is at 24 places of every step of one outline (n, 4, 2): the widest circle that lies inside and touches the edge there. Unlike a ray straight across, it never jumps at a corner"""
    p = np.einsum('ti,nik->ntk', BR, R).reshape(-1, 2); d = unit(np.einsum('ti,nik->ntk', DR, R[:, 1:]-R[:, :-1]).reshape(-1, 2)); q = np.roll(p, -1, 0); a = (p[:, 0]*q[:, 1]-q[:, 0]*p[:, 1]).sum(); n = np.stack([-d[:, 1], d[:, 0]], 1)*(1 if (a > 0) != hole else -1)
    w = p[None]-p[:, None]; f = (w*n[:, None]).sum(-1)
    with np.errstate(divide='ignore', invalid='ignore'): return np.where(f > .05, (w*w).sum(-1)/f, np.inf).min(1)
def by_corner(R, near):
    """which of those places lie close to a corner? There the circle shrinks to nothing, and a small move of the corner would look like a thinner stroke"""
    u, v = unit(np.roll(R[:, 3]-R[:, 2], 1, 0)), unit(R[:, 1]-R[:, 0]); c = R[np.degrees(np.abs(np.arctan2(cross(u, v), (u*v).sum(-1)))) > 25, 0]; p = np.einsum('ti,nik->ntk', BR, R).reshape(-1, 2)
    return np.zeros(len(p), bool) if not len(c) else np.hypot(*np.moveaxis(p[:, None]-c[None], -1, 0)).min(1) < near
def fair(Z, tol=None, worst=1., tell=None, slope=0., stroke=None):
    """Z: one piece as rows of steps (is it a line, four places), one row for every weight. stroke: how thick an upright is in every weight; an edge may move by about a seventh of it at most, and no stroke may become more than an eighth thicker or thinner than it was"""
    if tol is None: tol = np.full(len(Z), 3.)
    Z = loosened(rising(merged(Z, tol), tol, slope), slope)
    M, n = len(Z), len(Z[0]); R = np.array([[c for _, c in z] for z in Z], float); curve = [not any(z[i][0] for z in Z) for i in range(n)]
    def soft(i):
        """do the curves before and after point i run on into each other, in every weight?"""
        a, b = R[:, i-1], R[:, i]; u, v = a[:, 3]-a[:, 2], b[:, 1]-b[:, 0]
        if (np.hypot(*u.T) < .3).any() or (np.hypot(*v.T) < .3).any(): return False
        return bool((np.degrees(np.abs(np.arctan2(cross(u, v), (u*v).sum(-1)))) < SOFT).all())
    link = [curve[i-1] and curve[i] and soft(i) for i in range(n)]; ends = [] if all(link) and n < 6 else tips(Z, tol)
    for a, k in ends: link[a] = link[(a+k) % n] = False          # the round end of a stroke lies hidden inside another stroke: it stays as it is, and the edges beside it do not follow its bend
    hidden = {(a+j) % n for a, k in ends for j in range(k)}
    if all(link) and n > 1: runs = [(list(range(n)), True)]
    else:
        st = [i for i in range(n) if curve[i] and not link[i]]; runs = []
        for i in st:
            r = [i]
            while link[(r[-1]+1) % n] and len(r) < n: r.append((r[-1]+1) % n)
            runs.append((r, False))
    cap = np.full(M, 1e9) if stroke is None else np.asarray(stroke)*.15; near = R.copy(); old = R.copy()
    for r, closed in runs:
        c = R[:, r]; m = len(r)
        if m == 1 and not closed or r[0] in hidden: continue
        size = np.hypot(*np.moveaxis(c[:, :, 3]-c[:, :, 0], -1, 0))
        if size.min() < 1.5: continue
        f0 = faults(c, closed)
        if f0.max() < worst: continue
        P = np.concatenate([c[:, :, 0], c[:, -1:, 3]], 1) if not closed else c[:, :, 0]; ta, tb = unit(c[:, :, 1]-c[:, :, 0]), unit(c[:, :, 3]-c[:, :, 2])
        H = np.stack([np.hypot(*np.moveaxis(c[:, :, 1]-c[:, :, 0], -1, 0)), np.hypot(*np.moveaxis(c[:, :, 3]-c[:, :, 2], -1, 0))], -1); k = P.shape[1]; T = np.zeros((M, k, 2)); fixed = []
        for i in range(k):
            if not closed and i == 0: T[:, 0] = ta[:, 0]; continue
            if not closed and i == k-1: T[:, -1] = tb[:, -1]; continue
            u, v = tb[:, i-1], ta[:, i]; w = unit(u*H[:, i-1, 1:]+v*H[:, i, :1]); ax = [np.median(np.minimum(abs(u[:, a]), abs(v[:, a]))) < .02 for a in (0, 1)]
            if any(ax): a = ax.index(True); s = np.sign(w[:, 1-a]); w = np.zeros_like(w); w[:, 1-a] = s; fixed.append(i if closed else i-1)          # an extreme stays level or upright
            T[:, i] = w
        Q = np.einsum('ti,bnik->bntk', BD[::2], c).reshape(M, -1, 2); best = (f0.copy(), c.copy())
        for far, free in ((1., 1.), (1., .4), (1., .15), (1.8, .4), (3., .4), (3., .15)):          # first as close to the old edge as possible; only a weight that still shows the fault may move further
            w = np.arange(M) if far == 1. else np.flatnonzero(best[0] >= worst*.8)
            if not len(w): break
            x = solve(P[w], T[w], H[w], Q[w], tol[w]*far, free, fixed, closed); y = curves(x, (P[w], T[w], H[w], np.arange(len(w)), closed)); f = faults(y, closed); off = np.abs(away(np.einsum('ti,bnik->bntk', BD[::2], y).reshape(len(w), -1, 2), Q[w])).max(1); ok = (f < best[0][w]-.05) & (off < np.minimum(tol[w]*far*1.35, cap[w]))
            best[0][w[ok]] = f[ok]; best[1][w[ok]] = y[ok]
            if far == 1.: near[:, r] = best[1]
            if best[0].max() < worst*.8: break
        if tell is not None: tell.append((r, f0, best[0].copy(), np.abs(away(np.einsum('ti,bnik->bntk', BD[::2], best[1]).reshape(M, -1, 2), Q)).max(1)))
        R[:, r] = best[1]
    if stroke is not None:          # the thickness of the strokes stays: where the repair of one curve would change it, a smaller repair of that curve, or none
        for m in range(M):
            w0 = width(old[m]); inside = (w0 < 1.5*stroke[m]) & ~by_corner(old[m], 1.2*stroke[m]); most = max(stroke[m]/8, 1.5); good = lambda C: not inside.any() or (np.abs(width(C)[inside]-w0[inside]) > most).sum() < 5          # fewer than five places: a fifth of one step
            if good(R[m]): continue
            C = old[m].copy()
            for r, _ in runs:
                for new in (R[m], near[m]):
                    T_ = C.copy(); T_[r] = new[r]
                    if (T_ != C).any() and good(T_): C = T_; break
            R[m] = C
    return [[(z[i][0], R[m, i]) for i in range(n)] for m, z in enumerate(Z)]
