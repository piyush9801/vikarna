"""Whole units for curves. Used twice: by the code that draws the Devanagari masters (cubic curves), and by build.py, which turns them into the quadratic curves of a font file.
Rounding each point by itself leaves small flats and corners where a curve runs on through a point. seat() looks for whole numbers that keep it running on, in all 18 masters"""
import math, numpy as np
R = lambda v: math.floor(round(v, 3)+.5); R_ = lambda v: math.floor(v+.5); MODEL = []
def model(axes=None, places=None):
    """how a font stores the masters: each as whole numbers on top of a share of the masters stored before it. The shares are given twice: as they are, and as a font file gives them back, whose places on the axes are rounded.
    axes: {name: (lowest, default, highest)}, places: [{name: value}] for every master, both on the inner scale of the designspace"""
    if axes:
        from fontTools.varLib.models import VariationModel, normalizeLocation; from fontTools.misc.fixedTools import floatToFixedToFloat
        at = [normalizeLocation(p, axes) for p in places]; m, n = (VariationModel([{t: f(v) for t, v in q.items()} for q in at], list(axes)) for f in (float, lambda v: floatToFixedToFloat(v, 14))); assert m.reverseMapping == n.reverseMapping
        MODEL[:] = [(m.reverseMapping[i], w, v) for i, (w, v) in enumerate(zip(m.deltaWeights, n.deltaWeights))]
    return MODEL
def bend(a, p, b):
    """by how many degrees the outline turns at p"""
    ux, uy, vx, vy = p[0]-a[0], p[1]-a[1], b[0]-p[0], b[1]-p[1]; return abs(math.degrees(math.atan2(ux*vy-uy*vx, ux*vx+uy*vy))) if (ux or uy) and (vx or vy) else 0
def seat(F_, on, far=False):
    """the points of one outline in whole units, in all masters. on: which of them lie on the outline.
    The grid of a master is shifted by the share it takes from others, so the places are looked for on that grid. far: a handle may go two units away where one does not make the curve smooth"""
    n = len(on); out = {}; D = []; same = [[any(on[k] and on[j % n] and abs(f[k][a]-f[j % n][a]) < .02 for f in F_ for j in (k-1, k+1)) for a in (0, 1)] for k in range(n)]          # an upright stays upright, a level edge level
    for m, W, _ in model():
        f = F_[m]; o = [(sum(D[j][k][0]*w for j, w in W.items()), sum(D[j][k][1]*w for j, w in W.items())) for k in range(n)]; q = [(u+R(x-u), v+R(y-v)) for (x, y), (u, v) in zip(f, o)]
        twin = lambda i, j: on[i] and on[j] and math.dist(f[i], f[j]) < 1          # a straight piece that has no length in this weight: its two ends are one point, and what counts is the handle behind it
        B = [(i-2) % n if twin(i, i-1) else (i-1) % n for i in range(n)]; N = [(i+2) % n if twin(i, (i+1) % n) else (i+1) % n for i in range(n)]
        J = [i for i in range(n) if on[i] and not (on[B[i]] and on[N[i]]) and bend(f[B[i]], f[i], f[N[i]]) < 1.5]; is_ = set(J); fixed = {i for i in range(n) if B[i] != (i-1) % n or N[i] != (i+1) % n}
        for turn in range(6 if far else 4):
            w = turn > 3; bad = [i for i in J if bend(q[B[i]], q[i], q[N[i]]) > (.5 if w else .25)]
            if not bad: break
            for k in dict.fromkeys(k for i in bad for k in (i, B[i], N[i]) if k not in fixed):
                near = [i for i in J if k in (B[i], i, N[i])]; x, y = q[k]; best = None
                D_ = (-2, -1, 0, 1, 2) if w and not on[k] else (-1, 0, 1)
                for dx in (0,) if same[k][0] else D_:
                    for dy in (0,) if same[k][1] else D_:
                        c = (x+dx, y+dy); d = math.dist(c, f[k])
                        if d > (2.3 if w and not on[k] else 1.3): continue
                        q[k] = c; v = sum(bend(q[B[i]], q[i], q[N[i]])**2 for i in near)+(.1 if w else .35)*d*d
                        if best is None or v < best[0]: best = v, c
                q[k] = best[1] if best else (x, y)
        out[m] = q; D.append([(round(x-u), round(y-v)) for (x, y), (u, v) in zip(q, o)])
    return kept(out)
def kept(q):
    """the points as a font file keeps them and gives them back"""
    D, out = [], {}
    for m, W, V in model():
        d = np.array([[R_(v) for v in p] for p in q[m]], float)
        for j, w in W.items(): d -= D[j]*w          # one share after the other, as the font tools do it: many places lie exactly between two units, and the order decides them
        D.append(np.round(d)); z = 0*d
        for j, w in V.items(): z += D[j]*w
        out[m] = [(int(x), int(y)) for x, y in np.round(z+D[-1])]
    return [out[m] for m in range(len(q))]
CLOSE = 1.          # how closely a font curve follows the drawn one, in units of a 2000 grid. The Latin is built with the same
def quadratic(ds):
    """turns the curves of all masters of a designspace, loaded, into those of a font file: the same number of points in every master, whole units, smooth where the drawing is smooth"""
    from fontTools.cu2qu import curves_to_quadratic; ax = {a.name: tuple(a.map_forward(v) for v in (a.minimum, a.default, a.maximum)) for a in ds.axes}; model(ax, [s.location for s in ds.sources]); F = [s.font for s in ds.sources]
    for g in F[0].keys():
        Gs = [f[g] for f in F]
        for k in range(len(Gs[0])):
            Cs = [G[k] for G in Gs]; kinds = [p.type for p in Cs[0]]; assert all([p.type for p in c] == kinds for c in Cs), g
            if 'curve' not in kinds: continue
            i0 = next(i for i, t in enumerate(kinds) if t); kinds = kinds[i0:]+kinds[:i0]; P = [[(p.x, p.y) for p in list(c)[i0:]+list(c)[:i0]] for c in Cs]; pts = [[p[0]] for p in P]; on = [1]; i = 1; n = len(kinds)
            while i <= n:
                if kinds[i % n] == 'line': [q.append(p[i % n]) for q, p in zip(pts, P)]; on.append(1); i += 1; continue
                assert kinds[i % n] is None and kinds[(i+2) % n] == 'curve', (g, kinds)
                cs = curves_to_quadratic([(p[i-1], p[i % n], p[(i+1) % n], p[(i+2) % n]) for p in P], [CLOSE]*len(P)); cs = [[c[0]]*2+[c[-1]]*(len(c)-2) if math.dist(c[0], c[-1]) < 8 else c for c in cs]             # a piece of a few units is a straight step: rounding its handles would ripple the edge
                [q.extend(c[1:]) for q, c in zip(pts, cs)]; on += [0]*(len(cs[0])-2)+[1]; i += 3
            assert all(math.dist(q[0], q[-1]) < 1e-6 for q in pts), g; pts = [q[:-1] for q in pts]; on = on[:-1]
            for c, q in zip(Cs, seat(pts, on, True)):
                T = type(c[0]); c.points[:] = [T(x, y, None if not o else 'line' if on[j-1] else 'qcurve') for j, ((x, y), o) in enumerate(zip(q, on))]
