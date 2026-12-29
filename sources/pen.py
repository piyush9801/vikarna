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


def hookend(xs, rx, ry):
    """where the inside of an ogonek runs into a round letter, xs beside its joining point: height and slope of the round e there"""
    t = math.asin((21+xs)/rx); return -12+ry*(1-math.cos(t)), ry/rx*math.tan(t)
def rev(c): return tuple(reversed(c))
def roomy(I, *qs, to=.62):
    """the inside corner of a heavy bowl: where the quarter is much higher than wide it would pinch, so it starts to turn earlier.
    The outermost point stays where it is, only the level end moves inwards"""
    I = list(I)
    for q in qs:
        a, b = (I[q][0], I[q][3]) if q % 2 == 0 else (I[q][3], I[q][0]); w, h = abs(a[0]-b[0]), abs(a[1]-b[1]); f = max(1, to*h/max(w, 1)); I[q] = tuple((a[0]+(x-a[0])*f, y) for x, y in I[q])
    return I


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
    """where a curve itself runs at 45 degrees; s is run over rise, so 1/F in a drawing that will be widened by F"""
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
    a, b = np.meshgrid(dy*(.48+(.20 if dx < 1.6*dy else .36)*np.arange(41)/40), dx*(.48+.20*np.arange(41)/40), indexing='ij'); K = -bends((0, a), (dx-b, dy), (dx, dy), 10)
    cost = 10*(np.diff(K, axis=0)**2).sum(0)+1.5*(K[0]-ks)**2; q = np.unravel_index(np.argmin(cost), cost.shape)
    return ((0, 0), (0, float(a[q])), (float(dx-b[q]), dy), (dx, dy))


@functools.lru_cache(None)
def sweep(ex, ey, x, y, ks, lo=34, hi=50):
    """leaves upright at (ex, ey) and rises to (x, y) at a slant between lo and hi degrees, the bend fading out evenly;
    ks: the bend of the round it grows out of"""
    dx, dy = x-ex, y-ey; best = None
    for g in np.radians(np.linspace(lo, hi, 9)):
        a, b = np.meshgrid(dy*(.14+.50*np.arange(46)/45), math.hypot(dx, dy)*(.14+.40*np.arange(46)/45), indexing='ij')
        K = -bends((0*a, a), (dx-b*np.cos(g), dy-b*np.sin(g)), (dx, dy), 12); d = np.diff(K, axis=0)
        cost = 12*(d**2).sum(0)+3*(K[0]-ks)**2+np.where(K.min(0) < 0, 1, 0)+40*np.maximum(d, 0).max(0)**2; q = np.unravel_index(np.argmin(cost), cost.shape)
        if best is None or cost[q] < best[0]: best = (cost[q], float(a[q]), float(dx-b[q]*np.cos(g)), float(dy-b[q]*np.sin(g)))
    return ((ex, ey), (ex, ey+best[1]), (ex+best[2], ey+best[3]), (x, y))


def bend(c, t, d, u):
    """a short curve from the point t of curve c to the point u of curve d, keeping both directions"""
    (p, a), (q, b) = at(c, t), at(d, u); L = math.dist(p, q); la, lb = math.hypot(*a), math.hypot(*b); a, b = (a[0]/la, a[1]/la), (b[0]/lb, b[1]/lb)
    side = lambda e, z: float(bends(*[(e[i][0]-e[0][0], e[i][1]-e[0][1]) for i in (1, 2, 3)], 1)[z])          # of all curves that fit, the one that takes over the bend at both ends and changes least on the way
    ka, kb = side(split(c, 0, t), 1) if t > .02 else side(c, 0), side(split(d, u, 1), 0) if u < .98 else side(d, 1); m, n = np.meshgrid(L*(.22+.36*np.arange(49)/48), L*(.22+.36*np.arange(49)/48), indexing='ij'); D = (q[0]-p[0], q[1]-p[1])
    K = bends((a[0]*m, a[1]*m), (D[0]-b[0]*n, D[1]-b[1]*n), D, 10); cost = 10*(np.diff(K, axis=0)**2).sum(0)+3*(K[0]-ka)**2+(K[-1]-kb)**2; i = np.unravel_index(np.argmin(cost), cost.shape); m, n = float(m[i]), float(n[i])
    return (p, (p[0]+a[0]*m, p[1]+a[1]*m), (q[0]-b[0]*n, q[1]-b[1]*n), q)


LEAD = .26            # how much later than a circle a curve reaches its straight, in parts of its own height
def eased(q):
    """a straight that runs into a curve: a circle set against a line has its whole roundness at once, and the eye sees the place. So every curve here
    starts further back on its straight, almost flat, and tightens steadily until it is as round as the circle was. The far end of the curve, its
    direction and its bend stay; only points that lie on the straight move, along it"""
    P = q.p; n = len(P); out = [tuple(c) for c in P]
    if n < 3: return q
    close = math.dist(P[-1][-1], P[0][-1]) > .01                    # the straight that closes the path
    at_ = lambda i: P[i % n][-1]
    def straight(i):
        """the straight before (-1) or after (+1) a segment: its two ends and what stands on its other side"""
        if i == 0: return (at_(-1), at_(0), n-1, 1) if close else None
        return (at_(i-1), at_(i), i-1 if i > 1 else (0 if close else n-1), i+1 if i < n-1 else (0 if close else 1)) if P[i][0] == 'L' else None
    def tangent(i, end, d):
        """does segment i run into the direction d at its end, as a curve?"""
        if i == 0 or P[i][0] != 'C': return False
        c = (P[i-1][-1], *P[i][1:]); return abs(cross_(*(c[2:4] if end else c[0:2]), *d)) < .02
    move = {}
    for i in range(1, n):
        if P[i][0] != 'C': continue
        c = (P[i-1][-1], *P[i][1:])
        if math.dist(c[0], c[3]) < 25: continue
        prv = straight(i-1) if i > 1 else straight(0) if close else straight(n-1); nxt = straight((i+1) % n) if i < n-1 or close else straight(1); ex = []
        for s, e, first in ((prv, (c[0], c[1]), True), (nxt, (c[2], c[3]), False)):
            if s is None or math.dist(s[0], s[1]) <= 8 or abs(cross_(s[0], s[1], *e)) >= .02: ex.append(None); continue
            L = math.dist(s[0], s[1]); both = tangent(s[2], True, s[:2]) if first else tangent(s[3], False, s[:2]); ex.append((L*(.47 if both else .72), ((s[0][0]-s[1][0])/L, (s[0][1]-s[1][1])/L) if first else ((s[1][0]-s[0][0])/L, (s[1][1]-s[0][1])/L)))
        if ex == [None, None]: continue
        r = lead(c, *ex)
        if r is None: continue
        out[i] = ('C', *r[1:])
        if ex[0]: move[(i-1) % n] = r[0]
    for i, p in move.items(): out[i] = (*out[i][:-1], p)
    if not close:                                                    # the path starts and ends on one point: it moves as one
        if 0 in move: out[-1] = (*out[-1][:-1], out[0][-1])
        elif out[-1][-1] != P[-1][-1]: out[0] = (*out[0][:-1], out[-1][-1])
    w = Path(); w.p = out; w.hole = q.hole; w.x, w.y = getattr(q, 'x', 0), getattr(q, 'y', 0); return w


@functools.lru_cache(None)
def fuller(A, B, cs, sn, room, kb, dc, one):
    """handles for a corner whose sides are A and B long and open by the angle (cs, sn): of all curves the one that starts flattest on its straight,
    tightens most evenly, and still stands almost as far out in the corner as the circle did (dc: its distance from the corner; room: how much further in it may stay, or a
    small counter would turn square). one: a straight stands at the first side only"""
    f = np.linspace(.42, .80, 58); a, b = np.meshgrid(A*f, B*f, indexing='ij'); v = (-cs, -sn); D = (A-B*v[0], -B*v[1])          # the first side runs along x, the second leaves the corner towards -v
    K_ = np.abs(bends((a, 0*a), (D[0]+v[0]*b, D[1]+v[1]*b), D, 24)); m = K_.mean(0); r = K_/m; d = np.diff(r, axis=0); t = np.linspace(0, 1, 25)[:, None, None]; w = 1-t
    x, y = (3*w*w*t*p+3*w*t*t*q+t**3*e-c for p, q, e, c in ((a, D[0]+v[0]*b, D[0], A), (0*a, D[1]+v[1]*b, D[1], 0))); far = np.hypot(x, y).min(0)/dc
    cost = 6*(d**2).sum(0)+225*np.maximum(0, far-1-room)**2+225*np.maximum(0, 1+room*.4-far)**2+.9*r[0]**2
    cost = cost+(1.6*np.log(K_[-1]/kb)**2 if one else .9*r[-1]**2); i, j = np.unravel_index(np.argmin(cost), cost.shape); return float(a[i, j]), float(b[i, j])


def lead(c, e0, e1, by=None):
    """the curve c with a longer, flatter run on the side(s) where a straight stands. e0, e1: how far it may go back on that straight and in which direction, or None"""
    if e0 is None: r = lead(rev(c), e1, None, by); return r and rev(r)
    p0, p1, p2, p3 = c; a, b = math.dist(p0, p1), math.dist(p2, p3)
    if a < 1 or b < 1: return None
    u, v = ((p1[0]-p0[0])/a, (p1[1]-p0[1])/a), ((p2[0]-p3[0])/b, (p2[1]-p3[1])/b); X = lambda s, t: s[0]*t[1]-s[1]*t[0]; D = (p3[0]-p0[0], p3[1]-p0[1]); z = X(u, v)
    if abs(z) < .2: return None
    A, B = X(D, v)/z, X(D, u)/z                                  # how far each handle could go before the two meet
    if A <= a or B <= b or hook(c, 1) < 1e-5: return None
    C = (p0[0]+u[0]*A, p0[1]+u[1]*A); dc = min(math.dist(at(c, t/40)[0], C) for t in range(41)); far = lambda e, L: min((by or LEAD)*(1+.9*min(1, max(0, (185-L)/110)) if abs(e[1][1]) > .9 else 1 if e1 else .42)*L, e[0]); g = far(e0, A); h = far(e1, B) if e1 else 0          # a bowl on a level stroke (D, P, B) has little room, it takes a shorter run; the small inside of a heavy arch a longer one, or its eased part is too short to see
    q0 = (p0[0]+e0[1][0]*g, p0[1]+e0[1][1]*g); q3 = (p3[0]+e1[1][0]*h, p3[1]+e1[1][1]*h) if e1 else p3; R_ = lambda z, n=2: round(z, n)
    al, bl = fuller(R_(A+g), R_(B+h), R_(-(u[0]*v[0]+u[1]*v[1]), 5), R_(abs(z), 5), R_(.17*max(g/A, h/B), 3), R_(hook(c, 1), 7), R_(dc), e1 is None)
    return (q0, (q0[0]+u[0]*al, q0[1]+u[1]*al), (q3[0]+v[0]*bl, q3[1]+v[1]*bl), q3)


@functools.lru_cache(None)
def beside(c, w0, w1, q0, q1, d0, d1):
    """the other side of a stroke: a curve from q0 to q1, leaving along d0 and arriving along d1, that keeps the stroke w0 wide at its start and w1 at its
    end and lets it change evenly between. c: the side that is drawn, the stroke lies to its left (w > 0) or right (w < 0)"""
    t = np.linspace(.12, .88, 13); T = []
    for z in t:
        (x, y), (a, b) = at(c, z); L = math.hypot(a, b); w = w0+(w1-w0)*(z*z*(3-2*z)); T.append((x-b/L*w, y+a/L*w))
    T = np.array(T); L = math.dist(q0, q1); g = np.linspace(.12, .95, 40)*L
    def err(m, n):
        cv = np.array((q0, (q0[0]+d0[0]*m, q0[1]+d0[1]*m), (q1[0]-d1[0]*n, q1[1]-d1[1]*n), q1)); Q = BERN@cv; E_ = Q[1:]-Q[:-1]; V_ = T[:, None]-Q[:-1]
        r = np.clip((V_*E_).sum(2)/((E_*E_).sum(1)+1e-9), 0, 1)[..., None]; return ((V_-r*E_)**2).sum(2).min(1).sum()
    m, n = min(((a, b) for a in g[::3] for b in g[::3]), key=lambda z: err(*z)); st = L*.05; best = err(m, n)
    while st > .05:
        for dx, dy in ((st, 0), (-st, 0), (0, st), (0, -st), (st, st), (-st, -st), (st, -st), (-st, st)):
            if min(m+dx, n+dy) > L*.08 and (r := err(m+dx, n+dy)) < best-1e-9: best = r; m += dx; n += dy; break
        else: st /= 2
    return (q0, (q0[0]+d0[0]*m, q0[1]+d0[1]*m), (q1[0]-d1[0]*n, q1[1]-d1[1]*n), q1)


def even(q, tol=1.15, cap=1.24, most=4):
    """where two curves run into each other smoothly, the bend should not jump: the long half of an inside meeting its tight half, as in 3, 2, s and ?.
    Each side's handle at such a point grows or shrinks, by at most cap, until both bend alike there; points and directions stay, a spine that turns
    from one bend to the other (s) is left alone and only its neighbour gives way, and no curve moves further than most units"""
    P = q.p; n = len(P); close = math.dist(P[-1][-1], P[0][-1]) > .01; C = {i: [np.array(P[i-1][-1], float), *[np.array(z, float) for z in P[i][1:]]] for i in range(1, n) if P[i][0] == 'C'}; J = []
    for i in C:
        j = i+1 if i < n-1 else None if close else 1
        if j not in C: continue
        a, b = C[i], C[j]; u, v = a[3]-a[2], b[1]-b[0]; lu, lv = math.hypot(*u), math.hypot(*v)
        if lu < 1 or lv < 1 or abs(u[0]*v[1]-u[1]*v[0]) > .05*lu*lv or u@v < 0 or min(math.dist(a[0], a[3]), math.dist(b[0], b[3])) < 25: continue
        J.append((i, j, u/lu, lu, lv))
    if not J: return q
    S = {(i, e): 1. for i, j, *_ in J for i, e in ((i, 1), (j, 0))}
    def bend_(c, e):
        p, h, o = (c[3], c[2], c[1]) if e else (c[0], c[1], c[2]); L = math.dist(p, h); return 2/3*((h-p)[0]*(o-p)[1]-(h-p)[1]*(o-p)[0])/L**3*(-1 if e else 1)
    hit = [w for w in J if (lambda x, y: x*y > 0 and max(x/y, y/x) > 1.3 and min(abs(x), abs(y)) > 1/1500)(bend_(C[w[0]], 1), bend_(C[w[1]], 0))]
    if not hit: return q
    spine = {i for i in C if bend_(C[i], 0)*bend_(C[i], 1) < 0}; C0 = {i: [z.copy() for z in c] for i, c in C.items()}
    for _ in range(40):
        for i, j, u, lu, lv in hit:
            x, y = abs(bend_(C[i], 1)), abs(bend_(C[j], 0))
            if max(x/y, y/x) < tol: continue
            f = (x/y)**.12
            if i not in spine: S[i, 1] = min(cap, max(1/cap, S[i, 1]*f))
            if j not in spine: S[j, 0] = min(cap, max(1/cap, S[j, 0]/f))
            C[i][2] = C[i][3]-u*lu*S[i, 1]; C[j][1] = C[j][0]+u*lv*S[j, 0]
    t = np.linspace(0, 1, 13)[:, None]; u = 1-t; line = lambda c: u**3*c[0]+3*u*u*t*c[1]+3*u*t*t*c[2]+t**3*c[3]
    for i, c in C.items():                                          # how far it went, square to the old curve
        a, b = line(C0[i]), line(c); g = np.gradient(a, axis=0); far = np.abs((b-a)[:, 0]*g[:, 1]-(b-a)[:, 1]*g[:, 0])/np.hypot(*g.T); f = min(1, most/max(1e-9, far.max()))
        if f < 1: c[1:3] = [C0[i][z]+(c[z]-C0[i][z])*f for z in (1, 2)]
    w = Path(); w.p = [('C', *[tuple(map(float, z)) for z in C[i][1:]]) if i in C else c for i, c in enumerate(P)]; w.hole = q.hole; w.x, w.y = getattr(q, 'x', 0), getattr(q, 'y', 0); return w


def settle(q, reach=2, short=170):
    """points end on whole units, and on a short curve that alone can leave a flat spot or a jump beside a join, as above the bar of the Black e.
    There the two handles at the join look for the whole units nearby on which the bend runs on most evenly through both curves"""
    P = [(c[0], *[tuple(map(float, z)) for z in c[1:]]) for c in q.p]; n = len(P); shut = math.dist(P[-1][-1], P[0][-1]) < .01; R = lambda z: (float(round(z[0])), float(round(z[1]))); done = False
    G = np.arange(-reach, reach+1); gx, gy = [z.ravel() for z in np.meshgrid(G, G)]; t = np.linspace(0, 1, 9)[:, None]; u = 1-t
    def run(p0, p1, p2, p3):
        """the logarithm of the bend at nine places; p1 or p2 may be many points at once"""
        d = [3*(u*u*(p1[z]-p0[z])+2*u*t*(p2[z]-p1[z])+t*t*(p3[z]-p2[z])) for z in (0, 1)]; e = [6*(u*(p2[z]-2*p1[z]+p0[z])+t*(p3[z]-2*p2[z]+p1[z])) for z in (0, 1)]
        k = (d[0]*e[1]-d[1]*e[0])/np.hypot(*d)**3; return k, np.log(np.maximum(np.abs(k), 1e-5))
    for i in range(1, n):
        j = i+1 if i < n-1 else 1 if shut else None
        if j is None or P[i][0] != 'C' or P[j][0] != 'C': continue
        a, b = (P[i-1][-1], *P[i][1:]), (P[i][-1], *P[j][1:])
        if not 25 < min(math.dist(a[0], a[3]), math.dist(b[0], b[3])) < short or abs(cross_(a[2], a[3], b[0], b[1])) > .05: continue
        a, b = [R(z) for z in a], [R(z) for z in b]; (ka, la), (kb, lb) = run(*a), run(*b)
        if ka.min()*ka.max() <= 0 or kb.min()*kb.max() <= 0 or ka[-1, 0]*kb[0, 0] <= 0 or abs(la[-1, 0]-lb[0, 0]) < math.log(1.2) and abs(cross_(a[2], a[3], b[0], b[1])) < .015: continue
        h, g = (a[2][0]+gx, a[2][1]+gy), (b[1][0]+gx, b[1][1]+gy); (ka, la), (kb, lb) = run(a[0], a[1], h, a[3]), run(b[0], g, b[2], b[3]); s = np.sign(ka[-1].mean())
        own = lambda k, l, o: np.where((k*s > 0).all(0), np.abs(np.diff(l, axis=0)).sum(0), 99)+.10*np.hypot(o[0]-c0[0], o[1]-c0[1])
        c0 = P[i][2]; A = own(ka, la, h); c0 = P[j][1]; B = own(kb, lb, g); w = [np.arctan2(a[3][1]-h[1], a[3][0]-h[0])[:, None], np.arctan2(g[1]-b[0][1], g[0]-b[0][0])[None, :]]
        turn = np.degrees(np.abs((w[0]-w[1]+math.pi) % (2*math.pi)-math.pi)); cost = A[:, None]+B[None, :]+3.5*np.abs(la[-1][:, None]-lb[0][None, :])+.5*turn; x, y = np.unravel_index(np.argmin(cost), cost.shape)
        P[i] = ('C', P[i][1], (int(h[0][x]), int(h[1][x])), P[i][3]); P[j] = ('C', (int(g[0][y]), int(g[1][y])), *P[j][2:]); done = True
    if not done: return q
    w = Path(); w.p = P; w.hole = q.hole; w.x, w.y = getattr(q, 'x', 0), getattr(q, 'y', 0); return w


def cross_(a, b, c, d):
    """the sine of the angle between a to b and c to d"""
    u, v = (b[0]-a[0], b[1]-a[1]), (d[0]-c[0], d[1]-c[1]); L = math.hypot(*u)*math.hypot(*v); return (u[0]*v[1]-u[1]*v[0])/L if L > 1e-9 and u[0]*v[0]+u[1]*v[1] > 0 else 1.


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


def meet(c, d):
    """where two curves cross: the place on each"""
    g = np.linspace(0, 1, 61); P = lambda c: ((1-g)**3)[:, None]*np.array(c[0])+(3*g*(1-g)**2)[:, None]*np.array(c[1])+(3*g*g*(1-g))[:, None]*np.array(c[2])+(g**3)[:, None]*np.array(c[3])
    D = ((P(c)[:, None]-P(d)[None])**2).sum(2); i, j = np.unravel_index(np.argmin(D), D.shape); t, u = float(g[i]), float(g[j])
    for _ in range(30):
        (p, a), (q, b) = at(c, t), at(d, u); e = a[0]*-b[1]+a[1]*b[0]
        if abs(e) < 1e-9: break
        r = (q[0]-p[0], q[1]-p[1]); t += (r[0]*-b[1]+r[1]*b[0])/e; u += (a[0]*r[1]-a[1]*r[0])/e
    assert math.dist(at(c, t)[0], at(d, u)[0]) < .01 and -.001 <= t <= 1.001 and -.001 <= u <= 1.001, ('no crossing', t, u); return t, u
def graft(stem, O, q):
    """a stem that melts into a round, both as one outline: it leaves the round exactly where the round stands upright, and its
    other side ends where it runs into quarter q. In two pieces, a slant and the whole units would leave a step of one unit between them"""
    s = stem if stem.area() > 0 else stem.back(); P = [c[-1] for c in s.p]; S = [(P[i-1], *c[1:]) for i, c in enumerate(s.p) if i]
    if math.dist(P[-1], P[0]) > .01: S.append((P[-1], P[0]))
    J = next(z for z in (O[0][0], O[2][0]) if any(math.dist(z, p) < .01 for p in P)); n = len(S); side = 0 if J == O[0][0] else 2          # the joint on the round
    k = next(i for i in range(n) if math.dist(S[i][0], J) < .01); S = S[k:]+S[:k]; line = lambda c: c if len(c) == 4 else (c[0], *[(c[0][0]+(c[1][0]-c[0][0])*t, c[0][1]+(c[1][1]-c[0][1])*t) for t in (1/3, 2/3)], c[1]); r = Path(*J)
    if q == side or q == side+1:          # out along the stem, back at the round, and round it to the joint
        while abs(S[-1][0][1]-J[1]) < .01 and abs(S[-1][-1][1]-J[1]) < .01: S.pop()          # the hidden foot
        t, u = meet(line(S[-1]), O[q]); last = split(line(S[-1]), 0, t); S = S[:-1]
        for c in S: r.b(c) if len(c) == 4 else r.l(*c[1])
        r.b(last) if curved(last) else r.l(*last[3])
        r.b(split(O[q], u, 1)); i = (q+1) % 4
        while i != side: r.b(O[i]); i = (i+1) % 4
    else:                                 # round it first, then the stem back to the joint
        while abs(S[0][0][1]-J[1]) < .01 and abs(S[0][-1][1]-J[1]) < .01: S.pop(0)
        t, u = meet(line(S[0]), O[q]); i = side
        while i != q: r.b(O[i]); i = (i+1) % 4
        r.b(split(O[q], 0, u)); first = split(line(S[0]), t, 1); r.b(first) if curved(first) else r.l(*first[3])
        for c in S[1:]: r.b(c) if len(c) == 4 else r.l(*c[1])
    if math.dist(r.p[-1][-1], J) < .01 and r.p[-1][0] == 'L': r.p.pop(); r.x, r.y = r.p[-1][-1]
    return r
def curved(c): (x0, y0), a, b, (x1, y1) = c; L = math.dist(c[0], c[3]) or 1; return max(abs((x1-x0)*(p[1]-y0)-(y1-y0)*(p[0]-x0))/L for p in (a, b)) > .05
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
