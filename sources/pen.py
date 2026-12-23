"""Geometry kit.

Three shapes only: the straight line, the circle, and the softened circle that wraps it.
Nodes sit at the extremes, handles are level or upright, and every cut lies on a 45 degree
line. Every weight is drawn by the same instructions, so the weights interpolate exactly."""
import functools, math
import numpy as np
K = (4*2**.5-4)/3          # handle length of a true circle
R2 = 2**.5
R8 = 8**.5


def quarter(kind, a, b, k=.56, j=None):
    """'hv' leaves level and arrives upright, 'vh' leaves upright and arrives level."""
    j = k if j is None else j
    (x0, y0), (x, y) = a, b
    if kind == 'hv': return (a, (x0+(x-x0)*k, y0), (x, y-(y-y0)*j), b)
    return (a, (x0, y0+(y-y0)*k), (x-(x-x0)*j, y), b)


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



def arc(cx, cy, rx, ry, q, k=K):
    """a quarter turn, counter-clockwise: 0 right to top, 1 top to left, 2 left to bottom, 3 bottom to right"""
    P = [(cx+rx, cy), (cx, cy+ry), (cx-rx, cy), (cx, cy-ry)]
    return quarter('vh' if q % 2 == 0 else 'hv', P[q % 4], P[(q+1) % 4], k)


def seg(cx, cy, r, a, b):
    """a piece of a circle from angle a to angle b, in degrees"""
    a, b = math.radians(a), math.radians(b); L = 4/3*math.tan((b-a)/4)*r; P = lambda t: (cx+r*math.cos(t), cy+r*math.sin(t)); (x0, y0), (x1, y1) = P(a), P(b)
    return ((x0, y0), (x0-L*math.sin(a), y0+L*math.cos(a)), (x1+L*math.sin(b), y1-L*math.cos(b)), (x1, y1))


def lean(x0, y0, x1, y1, s):
    """an ellipse that fills the box and leans by s (0 upright, 1 a line): four arcs between its extreme points,
    in the same order as arc(). A positive s leans it to the left, along the falling diagonal"""
    cx, cy, w, h = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2; f = -math.asin(s); P2 = math.pi/2
    pt = lambda t: (cx+w*math.cos(t), cy+h*math.sin(t+f)); dv = lambda t: (-w*math.sin(t), h*math.cos(t+f))
    ts = [0, P2-f, 2*P2, 3*P2-f, 4*P2]; out = []
    for a, b in zip(ts, ts[1:]):
        L = 4/3*math.tan((b-a)/4); p, q, u, v = pt(a), pt(b), dv(a), dv(b)
        out.append((p, (p[0]+L*u[0], p[1]+L*u[1]), (q[0]-L*v[0], q[1]-L*v[1]), q))
    return out


def rev(c): return tuple(reversed(c))


def root(f):
    lo, hi = 0., 1.; s = 1 if f(1) > f(0) else -1
    for _ in range(60):
        m = (lo+hi)/2
        if f(m)*s > 0: hi = m
        else: lo = m
    return (lo+hi)/2


def ray(c, cx, cy, sx, sy):
    """where a curve crosses the diagonal that runs from (cx, cy) towards (sx, sy)"""
    return root(lambda t: (at(c, t)[0][0]-cx)*sy-(at(c, t)[0][1]-cy)*sx)


def slope45(c, s=1):
    """where a curve itself runs at 45 degrees"""
    return root(lambda t: at(c, t)[1][0]-s*at(c, t)[1][1])


def hook(c, end):
    """how hard a curve bends (1 / radius) at its start (end = 0) or its end (end = 1)"""
    p, q, r = (c[0], c[1], c[2]) if not end else (c[3], c[2], c[1]); L = math.dist(p, q)
    return 2/3*abs((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]))/L**3


def bends(p1, p2, p3, n):
    """the bend at n+1 places along many curves at once, each from (0, 0) over p1 and p2 to p3"""
    t = np.linspace(0, 1, n+1).reshape(-1, *[1]*np.ndim(p2[0])); u = 1-t
    dx, dy = (3*(u*u*p1[z]+2*u*t*(p2[z]-p1[z])+t*t*(p3[z]-p2[z])) for z in (0, 1)); ex, ey = (6*(u*(p2[z]-2*p1[z])+t*(p3[z]-2*p2[z]+p1[z])) for z in (0, 1))
    return (dx*ey-dy*ex)/np.hypot(dx, dy)**3


@functools.lru_cache(None)
def runout(dx, dy, k0):
    """the inside of an open end: leaves level at (0, 0) and turns to (dx, dy). Of all curves that fit, the one whose bend
    changes least, counting the step from k0, the bend of the round it leaves"""
    ch = math.hypot(dx, dy); A = (math.atan2(dy, dx)*(1.40+.75*np.arange(30)/29))[:, None, None]; M = (ch*(.24+.20*np.arange(24)/23))[None, :, None]; L = (ch*(.20+.24*np.arange(24)/23))[None, None, :]
    hx, hy = dx-M*np.cos(A)+0*L, dy-M*np.sin(A)+0*L; L = L+0*hx; K = bends((L, 0), (hx, hy), (dx, dy), 8)
    cost = np.where(hy > 0, 8*(np.diff(K, axis=0)**2).sum(0)+(K[0]-k0)**2, np.inf); q = np.unravel_index(np.argmin(cost), cost.shape)
    return ((0, 0), (float(L[q]), 0), (float(hx[q]), float(hy[q])), (dx, dy))


@functools.lru_cache(None)
def turn90(dx, dy, ks):
    """a quarter that leaves upright at (0, 0) and arrives level at (dx, dy), turning evenly; ks: the bend of what comes before it"""
    a, b = np.meshgrid(dy*(.48+.20*np.arange(41)/40), dx*(.48+.20*np.arange(41)/40), indexing='ij'); K = -bends((0, a), (dx-b, dy), (dx, dy), 10)
    cost = 10*(np.diff(K, axis=0)**2).sum(0)+1.5*(K[0]-ks)**2; q = np.unravel_index(np.argmin(cost), cost.shape)
    return ((0, 0), (0, float(a[q])), (float(dx-b[q]), dy), (dx, dy))


def bend(c, t, d, u):
    """a short curve from the point t of curve c to the point u of curve d, keeping both directions"""
    (p, a), (q, b) = at(c, t), at(d, u); L = math.dist(p, q)/3; la, lb = math.hypot(*a), math.hypot(*b)
    return (p, (p[0]+a[0]/la*L, p[1]+a[1]/la*L), (q[0]-b[0]/lb*L, q[1]-b[1]/lb*L), q)


def level(c, y): return root(lambda t: at(c, t)[0][1]-y)
def upright(c, x): return root(lambda t: at(c, t)[0][0]-x)


def wrap(r, v, h, c=1.10):
    """handle length of the outside of a round whose inside is a true circle of radius r:
    the stroke is c times its mean weight on the diagonal"""
    d = (r/R2*R2+(v+h)/2*c)/math.hypot(r+v, r+h)
    return min(.70, (8*d-4)/3)


class Path:
    def __init__(s, *xy): s.p = []; s.hole = False; (s.l(*xy) if xy else None)
    def l(s, *xy):
        for x, y in zip(xy[::2], xy[1::2]): s.p.append(('L' if s.p else 'M', (x, y))); s.x, s.y = x, y
        return s
    def b(s, c):
        """add a curve; a line is drawn to its start when the path is not already there"""
        if not s.p or math.hypot(c[0][0]-s.x, c[0][1]-s.y) > .01: s.l(*c[0])
        s.p.append(('C', c[1], c[2], c[3])); s.x, s.y = c[3]; return s
    def hv(s, x, y, k=.56, j=None): return s.b(quarter('hv', (s.x, s.y), (x, y), k, j))
    def vh(s, x, y, k=.56, j=None): return s.b(quarter('vh', (s.x, s.y), (x, y), k, j))
    def c(s, a, b, d, e, x, y): return s.b(((s.x, s.y), (a, b), (d, e), (x, y)))
    def map(s, f):
        n = Path(); n.hole = s.hole; n.p = [(q[0],)+tuple(f(*p) for p in q[1:]) for q in s.p]; n.x, n.y = n.p[-1][-1]; return n
    def back(s):
        n = Path(); n.hole = s.hole; P = s.p; n.p = [('M', P[-1][-1])]
        for i in range(len(P)-1, 0, -1): n.p.append(('L', P[i-1][-1]) if P[i][0] == 'L' else ('C', P[i][2], P[i][1], P[i-1][-1]))
        n.x, n.y = n.p[-1][-1]; return n
    def area(s):
        a = [p for q in s.p for p in q[1:]]
        return sum(a[i-1][0]*a[i][1]-a[i][0]*a[i-1][1] for i in range(len(a)))/2
    def right(s): return s if (s.area() > 0) != s.hole else s.back()   # outside runs left, holes run right


def poly(*xy): return Path(*xy)
def shift(ps, dx=0, dy=0): return [q.map(lambda x, y: (x+dx, y+dy)) for q in ps]
def spin(ps, w, h): return [q.map(lambda x, y: (w-x, h-y)) for q in ps]
def flip(ps, w): return [q.map(lambda x, y: (w-x, y)) for q in ps]
def flop(ps, h): return [q.map(lambda x, y: (x, h-y)) for q in ps]
def scale(ps, sx, sy=None): return [q.map(lambda x, y: (x*sx, y*(sy or sx))) for q in ps]
def rot(ps, a, cx=0, cy=0):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [q.map(lambda x, y: (cx+(x-cx)*c-(y-cy)*s, cy+(x-cx)*s+(y-cy)*c)) for q in ps]
def cross(a, b, c, d):
    """where line ab meets line cd"""
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    D = (x1-x2)*(y3-y4)-(y1-y2)*(x3-x4); p, q = x1*y2-y1*x2, x3*y4-y3*x4
    return ((p*(x3-x4)-(x1-x2)*q)/D, (p*(y3-y4)-(y1-y2)*q)/D)


def bounds(ps):
    from fontTools.pens.boundsPen import BoundsPen
    b = BoundsPen(None)
    for q in ps: draw(q, b)
    return b.bounds


def slant(q, s, y0):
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
        if i >= len(old) or j >= len(old) or C[i][0] != 'C' or C[j][0] != 'C': continue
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
        WORST.append((best/len(pts))**.5)
        if not first: c1, d1 = rev(c1), rev(d1)
        C[k], C[l] = ('C', c1), ('C', d1)
        if first: pass
    r = Path(); r.hole = q.hole; r.p = [('M', C[0][1][0])]+[(t, *c[1:]) for t, c in C]; r.x, r.y = r.p[-1][-1]
    if shut: r.p.pop(); r.x, r.y = r.p[-1][-1]
    return r


_t = np.linspace(0, 1, 41)[:, None]; BERN = np.hstack([(1-_t)**3, 3*_t*(1-_t)**2, 3*_t**2*(1-_t), _t**3])
WORST = []            # how far, in units, the fitted curves lie from the exact ones


def draw(path, pen):
    path = path.right(); pen.moveTo(path.p[0][1])
    P = path.p[1:]
    if P and P[-1][0] == 'L' and P[-1][1] == path.p[0][1]: P = P[:-1]
    for q in P: pen.lineTo(q[1]) if q[0] == 'L' else pen.curveTo(*q[1:])
    pen.closePath()
