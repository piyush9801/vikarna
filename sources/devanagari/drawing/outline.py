"""Outlines: straight lines and curves, and what the other files need to move, measure and lean them"""
import math
import numpy as np


def split(c, t0=0., t1=1.):
    def left(c, t):
        a, b, d, e = c; m = lambda p, q: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)
        ab, bd, de = m(a, b), m(b, d), m(d, e); p, q = m(ab, bd), m(bd, de)
        return (a, ab, p, m(p, q))
    rev = lambda c: tuple(reversed(c))
    if t1 < 1: c = left(c, t1)
    if t0 > 0: c = rev(left(rev(c), 1-t0/t1))
    return c
def at(c, t):
    s = 1-t
    p = tuple(s**3*c[0][i]+3*s*s*t*c[1][i]+3*s*t*t*c[2][i]+t**3*c[3][i] for i in (0, 1))
    d = tuple(3*s*s*(c[1][i]-c[0][i])+6*s*t*(c[2][i]-c[1][i])+3*t*t*(c[3][i]-c[2][i]) for i in (0, 1))
    return p, d
def rev(c): return tuple(reversed(c))
class Path:
    def __init__(s, *xy): s.p = []; s.hole = False; (s.l(*xy) if xy else None)
    def l(s, *xy):
        for x, y in zip(xy[::2], xy[1::2]): s.p.append(('L' if s.p else 'M', (x, y))); s.x, s.y = x, y
        return s
    def b(s, c):
        """add a curve; a line is drawn to its start when the path is not already there"""
        if not s.p or math.hypot(c[0][0]-s.x, c[0][1]-s.y) > .01: s.l(*c[0])
        s.p.append(('C', c[1], c[2], c[3])); s.x, s.y = c[3]; return s
    def map(s, f):
        n = Path(); n.hole = s.hole; n.p = [(q[0],)+tuple(f(*p) for p in q[1:]) for q in s.p]; n.x, n.y = n.p[-1][-1]; return n
    def back(s):
        n = Path(); n.hole = s.hole; P = s.p; n.p = [('M', P[-1][-1])]
        for i in range(len(P)-1, 0, -1): n.p.append(('L', P[i-1][-1]) if P[i][0] == 'L' else ('C', P[i][2], P[i][1], P[i-1][-1]))
        n.x, n.y = n.p[-1][-1]; return n
    def area(s):
        a = [p for q in s.p for p in q[1:]]
        return sum(a[i-1][0]*a[i][1]-a[i][0]*a[i-1][1] for i in range(len(a)))/2
def poly(*xy): return Path(*xy)
def shift(ps, dx=0, dy=0): return [q.map(lambda x, y: (x+dx, y+dy)) for q in ps]
def bounds(ps):
    from fontTools.pens.boundsPen import BoundsPen
    b = BoundsPen(None)
    for q in ps:
        b.moveTo(q.p[0][1])
        for c in q.p[1:]: b.lineTo(c[1]) if c[0] == 'L' else b.curveTo(*c[1:])
        b.closePath()
    return b.bounds
def lines(p):
    """the pieces of an outline as short straight lines"""
    z = s = None; o = []
    for c in p.p:
        if c[0] == 'M': z = s = c[1]
        elif c[0] == 'L': o.append((z, c[1])); z = c[1]
        else: P = [at((z, *c[1:]), t/10)[0] for t in range(11)]; o += list(zip(P, P[1:])); z = c[-1]
    if z != s: o.append((z, s))
    return o
def flat(p, n=24):
    """the outline as points"""
    z = p.p[0][1]; o = [z]
    for q in p.p[1:]: o += [q[1]] if q[0] == 'L' else [at((z, *q[1:]), t/n)[0] for t in range(1, n+1)]; z = q[-1]
    return o
def slant(q, s, y0, still=()):
    """leans a path by s around the height y0. A square standing on its corner only moves, it stays square.
    Where two curves met at an upright tangent, the node moves to the new extreme point and the rest is fitted again"""
    P = [c[-1] for c in q.p]
    if len(P) == 4 and all(c[0] != 'C' for c in q.p):
        xs, ys = sorted(p[0] for p in P), sorted(p[1] for p in P); cx, cy = (xs[0]+xs[3])/2, (ys[0]+ys[3])/2
        if abs(xs[1]-cx)+abs(xs[2]-cx)+abs(ys[1]-cy)+abs(ys[2]-cy) < .1: return q.map(lambda x, y: (x+s*(cy-y0), y))
    n = q.map(lambda x, y: (x+s*(y-y0), y)); C = []; last = n.p[0][1]
    for c in n.p[1:]: C.append((c[0], (last,)+c[1:])); last = c[-1]
    if math.dist(last, n.p[0][1]) > .01: C.append(('L', (last, n.p[0][1]))); shut = True
    else: shut = False
    old = []; last = q.p[0][1]
    for c in q.p[1:]: old.append((last,)+c[1:]); last = c[-1]
    N = len(C)
    for i in range(N):
        j = (i+1) % N
        if i in still or i >= len(old) or j >= len(old) or C[i][0] != 'C' or C[j][0] != 'C': continue
        a, b = old[i], old[j]; u, v = (a[3][0]-a[2][0], a[3][1]-a[2][1]), (b[1][0]-b[0][0], b[1][1]-b[0][1])
        if abs(u[0]) > .02*abs(u[1]) or abs(v[0]) > .02*abs(v[1]) or u[1]*v[1] <= 0: continue
        side = [a[0][0]-a[3][0], b[3][0]-b[0][0]]
        if side[0]*side[1] <= 0: continue                     # a point of inflection, not an extreme
        up = side[0] < 0                                      # the right side of a curve: its extreme moves up, on the left it moves down
        first = (a[0][1] > a[3][1]) == up                     # is the new extreme on the curve before the node?
        k, l = (i, j) if first else (j, i); c, d = C[k][1], C[l][1]
        if not first: c, d = rev(c), rev(d)                   # now c runs into the node and d leaves it
        sg = 1 if up else -1; lo, hi = .3, 1.
        f = lambda t: at(c, t)[1][0]*sg
        if f(lo) <= 0 or f(hi) >= 0: continue
        for _ in range(50):
            t = (lo+hi)/2
            if f(t) > 0: lo = t
            else: hi = t
        c1, rest = split(c, 0, lo), split(c, lo, 1); e = c1[3]; pts = [at(rest, t/6)[0] for t in range(1, 7)]+[at(d, t/14)[0] for t in range(1, 14)]
        s1 = 1 if e[1] < d[3][1] else -1; w = (d[2][0]-d[3][0], d[2][1]-d[3][1]); L = math.hypot(*w); w = (w[0]/L, w[1]/L); z = abs(d[3][1]-e[1])
        PT = np.array(pts)
        def err(p):
            cv = np.array((e, (e[0], e[1]+s1*p[0]), (d[3][0]+w[0]*p[1], d[3][1]+w[1]*p[1]), d[3])); Q = BERN@cv; E_ = Q[1:]-Q[:-1]; V_ = PT[:, None]-Q[:-1]
            r = np.clip((V_*E_).sum(2)/((E_*E_).sum(1)+1e-9), 0, 1)[..., None]; return ((V_-r*E_)**2).sum(2).min(1).sum()
        p = [z*.6, L*1.1]; st = z*.12; best = err(p)
        while st > .08:
            for dx, dy in ((st, 0), (-st, 0), (0, st), (0, -st), (st, st), (-st, -st), (st, -st), (-st, st)):
                r = err((p[0]+dx, p[1]+dy))
                if r < best-1e-9: best = r; p = [p[0]+dx, p[1]+dy]; break
            else: st /= 2
        d1 = (e, (e[0], e[1]+s1*p[0]), (d[3][0]+w[0]*p[1], d[3][1]+w[1]*p[1]), d[3])
        if not first: c1, d1 = rev(c1), rev(d1)
        C[k], C[l] = ('C', c1), ('C', d1)
    r = Path(); r.hole = q.hole; r.p = [('M', C[0][1][0])]+[(t, *c[1:]) for t, c in C]; r.x, r.y = r.p[-1][-1]
    if shut: r.p.pop(); r.x, r.y = r.p[-1][-1]
    return r
_t = np.linspace(0, 1, 41)[:, None]; BERN = np.hstack([(1-_t)**3, 3*_t*(1-_t)**2, 3*_t**2*(1-_t), _t**3])
