"""The pen of Vikarna for Hindi. A letter is written as the path of a hand; the pen gives it weight.
How thick a stroke is goes up and down in one wave round the clock, as in the English o: strokes that fall are thick, strokes that rise are thin.
Every stroke becomes one outline with the same steps in every weight, so all weights run through one variable font."""
import math, numpy as np
from outline import Path
from match import Op
CALM, FULL = .15, (10., 20.)                    # a full bowl gets all the contrast, a small turn hardly any: the sizes of round between which it grows
STEP = .3; TURN = {}         # TURN: pieces that are no plain turn in some weight, and so in none (data/splits.json)


def segs(d):
    """M, L, C (a curve) and A (cx cy rx ry from to: part of an oval), in a hundredth of the height"""
    t = d.replace(',', ' ').split(); i = 0; out = []; P = None
    def num(n):
        nonlocal i; v = [float(x) for x in t[i:i+n]]; i += n; return v
    while i < len(t):
        if t[i].isalpha(): op = t[i]; i += 1
        if op == 'M': P = tuple(num(2)); continue
        if op == 'L': Q = tuple(num(2)); s = ('L', P, Q)
        elif op == 'C': v = num(6); s = ('C', P, tuple(v[:2]), tuple(v[2:4]), tuple(v[4:]))
        else:
            cx, cy, rx, ry, a, b = num(6); at = lambda g: (cx+rx*math.cos(math.radians(g)), cy+ry*math.sin(math.radians(g)))
            if P is not None and math.dist(P, at(a)) > .02: out.append(('L', P, at(a)))
            k = 1 if b > a else -1; cuts = [a]+[90*g for g in (range(math.floor(a/90)+1, math.ceil(b/90)) if k > 0 else range(math.ceil(a/90)-1, math.floor(b/90), -1)) if min(abs(90*g-a), abs(90*g-b)) > 7]+[b]
            for u, v in zip(cuts, cuts[1:]): out.append(('A', cx, cy, rx, ry, u, v))
            P = at(b); continue
        if math.dist(P, Q if op == 'L' else s[-1]) > .02 or op == 'C': out.append(s)
        P = s[-1]
    return out
def walk(s):
    """points along one piece, evenly spaced, and the way the hand goes there"""
    if s[0] == 'L': u = np.linspace(0, 1, max(3, int(math.dist(s[1], s[2])/STEP)))[:, None]; a, b = np.array(s[1]), np.array(s[2]); return a+(b-a)*u, np.repeat((b-a)[None], len(u), 0)
    if s[0] == 'C':
        a, b, c, d = map(np.array, s[1:]); f = lambda u: a*(1-u)**3+3*b*u*(1-u)**2+3*c*u*u*(1-u)+d*u**3; u = np.linspace(0, 1, 400)[:, None]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(f(u), axis=0).T))]; u = np.interp(np.linspace(0, L[-1], max(12, int(L[-1]/STEP))), L, u[:, 0])[:, None]
        return f(u), 3*((1-u)**2*(b-a)+2*u*(1-u)*(c-b)+u*u*(d-c))
    _, cx, cy, rx, ry, g, h = s; k = 1 if h > g else -1; u = np.radians(np.linspace(g, h, 400)); L = np.r_[0, np.cumsum(np.hypot(rx*np.diff(np.cos(u)), ry*np.diff(np.sin(u))))]; u = np.interp(np.linspace(0, L[-1], max(12, int(L[-1]/STEP))), L, u)
    return np.stack([cx+rx*np.cos(u), cy+ry*np.sin(u)], 1), k*np.stack([-rx*np.sin(u), ry*np.cos(u)], 1)
def wave(f, V, h, l):
    """how thick a stroke is whose side looks towards f, and how fast that changes"""
    A, C = (V+h)/2, (V-h)/2; S = l*A*.32; return A+C*np.cos(2*f)+S*np.sin(2*f), -2*C*np.sin(2*f)+2*S*np.cos(2*f)
CAP = .38; GAIN = 1.2; END = (.75, 20.)          # the most thick and thin (.322 is a true nib); how much more than the table; how calm an open end is and over how many units
def most(V, h, cap=None): A, C = (V+h)/2, (V-h)/2; return math.sqrt(max(0, (A*(cap or CAP))**2-C*C))/(A*.32)          # more lean than this would give the pen a dent
def side(f, V, h, l, k): t, dt = wave(f, V, h, l); return np.stack([t*np.cos(f)-dt*np.sin(f), t*np.sin(f)+dt*np.cos(f)], 1)/2*k
def soften(L, c, s):
    t = np.linspace(0, L[-1], max(8, int(L[-1]/.5))); g = np.exp(-.5*(np.arange(-30, 31)*.5/s)**2); return np.interp(L, t, np.convolve(np.pad(np.interp(t, L, c), 30, mode='edge'), g/g.sum(), 'valid'))
def bent(p):
    d = np.gradient(p, axis=0); d = d/np.maximum(np.hypot(*d.T), 1e-9)[:, None]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); return d, np.gradient(a)/np.maximum(np.gradient(L), 1e-6), L
def leans(p, l, ends, V=0):
    """the lean of the pen at every point: it grows with the size of the round. The tightest turn within four units decides, so a straight that runs into a small turn does not lean; an open end stays calm"""
    d, c, L = bent(p); T = np.linspace(0, L[-1], max(8, int(L[-1]/.5))); a = np.abs(np.interp(T, L, soften(L, c, .6))); a = np.max([np.roll(np.pad(a, 8, mode='edge'), k)[8:-8] for k in range(-8, 9)], 0)
    r = 1/np.maximum(np.interp(L, T, a), 1e-4); on = r < 75; f = np.clip((r-max(0, V/2-6)-FULL[0])/(FULL[1]-FULL[0]), 0, 1); f = f*f*(3-2*f)          # a heavy pen has less room inside a turn: the room that is left decides, so a small ring in a heavy weight stays calm
    if not on.any(): return np.full(len(p), l*CALM)
    f = soften(L, np.interp(L, L[on], f[on]), EASE)
    for e, s in zip(ends, (L, L[-1]-L)):
        if e: u = np.clip(s/END[1], 0, 1); f = f*(END[0]+(1-END[0])*u*u*(3-2*u))
    return l*(CALM+(1-CALM)*f)
EASE = 2.6          # over how many units a free pen changes its lean along a stroke
ROOM = .12; SLOW = 6.; WHOLE = 0          # how much lean a small turn allows; over how many units the lean gives way; a steady lean keeps the outside of the round in place all along
def calm(p, l, V, h, k):
    """a steady lean still gives way inside a small turn: it takes no more than the room inside the turn allows, or the inside of the turn pinches to a corner"""
    if abs(l) < 1e-6 or len(p) < 4: return np.full(len(p), l)
    d, c, L = bent(p); T = np.linspace(0, L[-1], max(8, int(L[-1]/.5))); a = np.abs(np.interp(T, L, soften(L, c, .6))); a = np.max([np.roll(np.pad(a, 8, mode='edge'), j)[8:-8] for j in range(-8, 9)], 0)
    A = (V+h)/2*k; cap = ROOM*np.maximum(1/np.maximum(np.interp(L, T, a), 1e-4)-A/2, 0)/(.32*A)
    return np.sign(l)*soften(L, np.minimum(abs(l), cap), SLOW) if ROOM else np.full(len(p), l)
ROUND = (4.6, 3.6); TILT = (.34, .24); NEAR = 8.; GIVE = 5.          # how far the lowest point of the white may slide to the side, as a share of its half width (the English o: .37); over how many units around a turn; how softly
def soft(p, l, V, h, k):
    """the white inside a turn tilts no more than it does in the English o: a small turn gets a small lean, and its inside stays round"""
    if len(p) < 6: return l
    d, c, L = bent(p); T = np.linspace(0, L[-1], max(8, int(L[-1]/.5))); a = np.abs(np.interp(T, L, soften(L, c, .8))); n = int(NEAR*2); a = np.max([np.roll(np.pad(a, n, mode='edge'), j)[n:-n] for j in range(-n, n+1)], 0); R = 1/np.maximum(np.interp(L, T, a), 1e-4); A = (V+h)/2*k
    cap = (TILT[0]+(TILT[1]-TILT[0])*min(1, max(0, (V-10.5)/8)))*np.maximum(R-A/2, 0)/(.64*A); return np.sign(l)*np.maximum(np.abs(l)-soften(L, np.maximum(np.abs(l)-cap, 0), GIVE), 0)
def steady(p, l):
    """a ring is one turn of the hand: one lean all the way round, or its inside gets flat sides"""
    w = np.hypot(*np.diff(p, axis=0).T); return np.full(len(p), float(((l[:-1]+l[1:])/2*w).sum()/max(w.sum(), 1e-9)))
def keep(p, V, h, l, k, whole=False):
    """the outside of a round stays the circle it was, all the thick and thin happens on the inside: the hand moves out by what the leaning pen lacks there"""
    if np.abs(l).max() < 1e-3: return p
    d, c, L = bent(p); w = np.tanh(soften(L, c, 2)*45); m = np.abs(l)/np.abs(l).max(); big = np.clip((m-CALM)/(1-CALM), 0, 1) if np.ptp(l) > 1e-3 and not whole else np.ones(len(p)); n = np.stack([d[:, 1], -d[:, 0]], 1)*np.where(w >= 0, 1, -1)[:, None]; f = np.arctan2(n[:, 1], n[:, 0])
    return p+(side(f, V, h, 0*l, k)-side(f, V, h, l, k))*(np.abs(w)*big)[:, None]
def cubic(Q, t0, t1, least=0):
    """one curve through the ends of Q along t0 and against t1, nearest to the rest"""
    u = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; D = u[-1]
    if D < 1e-6: return Q[0], Q[0], Q[-1], 0.
    u /= D; best = None; ch = np.hypot(*(Q[-1]-Q[0]))
    for _ in range(9):
        b0, b1, b2, b3 = (1-u)**3, 3*u*(1-u)**2, 3*u*u*(1-u), u**3; A = np.stack([np.outer(b1, t0).ravel(), np.outer(b2, t1).ravel()], 1); r = (Q-np.outer(b0+b1, Q[0])-np.outer(b2+b3, Q[-1])).ravel()
        (x, y), *_ = np.linalg.lstsq(A, r, rcond=None)
        if least: x, y = min(max(x, ch*least), ch*.62), min(max(y, ch*least), ch*.62)
        elif x < ch*.03 or y < ch*.03: x = y = ch/3
        c = np.array([Q[0], Q[0]+t0*x, Q[-1]+t1*y, Q[-1]]); F = np.stack([b0, b1, b2, b3], 1)@c; e = np.hypot(*(F-Q).T).max()
        if best is None or e < best[0]: best = (e, c)
        g = 3*((1-u)**2)[:, None]*(c[1]-c[0])+6*(u*(1-u))[:, None]*(c[2]-c[1])+3*(u*u)[:, None]*(c[3]-c[2]); u = np.clip(u-((F-Q)*g).sum(1)/np.maximum((g*g).sum(1), 1e-9), 0, 1); u[0], u[-1] = 0, 1; u = np.maximum.accumulate(u)
    return best[1][1], best[1][2], Q[-1], best[0]
def ease_in(P, T, way, kinds, own, sg, rho):
    """the inside of a tight turn: its curve starts a little earlier and ends a little later, along the strokes it joins, until it is round enough. P: the points, T: their directions"""
    P = [np.array(p, float) for p in P]; new = {}; m = len(kinds); i = -1; runs = []
    while i+1 < m:
        i += 1; i0 = i
        while way[i] and i+1 < m and own[i+1] == own[i]: i += 1
        runs.append((i0, i))
    O = [p.copy() for p in P]
    for r, (i0, i1) in enumerate(runs):
        if way[i0] != sg or i1 != i0 and own[i0] != own[i1]: continue
        A, B, t0, t1 = O[i0], O[i1+1], T[i0], T[i1+1]; den = t0[0]*t1[1]-t0[1]*t1[0]; th = math.atan2(abs(den), float(t0@t1))
        if not math.radians(38) < th < math.radians(125) or abs(den) < .3: continue
        w = B-A; a = (w[0]*t1[1]-w[1]*t1[0])/den; b = float((t0[0]*w[1]-t0[1]*w[0])/den)
        if a <= .05 or b <= .05: continue
        room = [0., 0.]
        if r > 0 and way[i0-1] != sg: q = math.dist(O[runs[r-1][0]], A); room[0] = q*(.4 if kinds[i0-1] == 'L' or not way[i0-1] else .2)
        if r+1 < len(runs) and way[i1+1] != sg: q = math.dist(O[runs[r+1][1]+1], B); room[1] = q*(.4 if kinds[i1+1] == 'L' or not way[i1+1] else .2)
        a2, b2 = a, b
        if a*a/b < rho: a2 = min(math.sqrt(rho*b), a+room[0])
        if b*b/a2 < rho: b2 = min(math.sqrt(rho*a2), b+room[1])
        if a2*a2/b2 < rho: a2 = min(math.sqrt(rho*b2), a+room[0])
        if a2-a < .02 and b2-b < .02: continue
        k = 4/3*math.tan(th/4)/math.tan(th/2); P[i0] = A-t0*(a2-a); P[i1+1] = B+t1*(b2-b); new[i0] = (P[i0], P[i0]+t0*k*a2, P[i1+1]-t1*k*b2, P[i1+1])
    return P, new
def loops(E, d):
    """where the inside of a tight turn folds over itself: the fold goes, the two sides meet in one corner"""
    v = np.diff(E, axis=0); bad = np.flatnonzero((v*d[:-1]).sum(1) < -1e-7)
    if not len(bad): return E, np.arange(len(E), dtype=float)
    E = E.copy(); at = np.arange(len(E), dtype=float); runs = np.split(bad, np.flatnonzero(np.diff(bad) > 6)+1)
    for r in runs:
        i0, i1 = r[0], r[-1]+1; best = None
        for a in range(i0, max(-1, i0-160), -1):
            A, u = E[a], E[min(a+1, i0)]-E[a] if a < i0 else E[i0]-E[a]
            if a == i0: continue
            b = np.arange(i1, min(len(E)-1, i1+160))
            if not len(b): break
            B, w = E[b], E[b+1]-E[b]; den = u[0]*w[:, 1]-u[1]*w[:, 0]; den = np.where(abs(den) < 1e-12, 1e-12, den); q = B-A; s = (q[:, 0]*w[:, 1]-q[:, 1]*w[:, 0])/den; t = (q[:, 0]*u[1]-q[:, 1]*u[0])/den; ok = np.flatnonzero((s >= 0) & (s <= 1) & (t >= 0) & (t <= 1))
            if len(ok): best = (a, b[ok[0]], A+u*s[ok[0]]); break
        if best: a, b, X = best; E[a+1:b+1] = X; at[a+1:b+1] = a+1
    return E, at


def slim(q, t):
    """how much of its weight one edge of a branch has along the way"""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; return (1-t[1]*np.sin(math.pi*np.clip((s-t[2])/(t[3]-t[2]), 0, 1))**2)[:, None]
SPLIT = {}                                       # name of a stroke -> its piece -> in how many curves it is drawn, the same in every weight (data/splits.json)
def trace(path, V, h, lean, k=1, a='sq', b='sq', fixed=None, fx=1, name=None):
    """one stroke as outlines. a, b: how the start and the end are cut: an angle, 'sq' square to the stroke, or None for a round end that is hidden in another stroke. fixed: one steady lean. fx: how much wider the squares are"""
    late = fixed[1:] if isinstance(fixed, tuple) else None; fixed = fixed[0] if late else fixed          # (lean, from, over[, before the end, over]): the pen starts upright and takes its lean only after so many units, or a level bar would turn into the round with a dent
    thin = None
    if path[0] == 'T': _, *z, path = path.split(' ', 5); thin = [float(x) for x in z]          # T side share from to: a branch is thinner where it leaves its upright. One edge (1 left, -1 right) gives way by up to this share, between two places along the path
    S = segs(path); parts = []; many = SPLIT.get(name, {}); own = []; way = []
    for i, s in enumerate(S):
        n = 1 if s[0] == 'L' else many.get(i, 1); q, v = walk(s); m = len(q)-1; own += [i]*n; tu = np.unwrap(np.arctan2(v[:, 1], v[:, 0])); g = math.degrees(tu[-1]-tu[0]); ok = s[0] == 'A' or s[0] == 'C' and abs(g) > 40 and np.ptp(tu) < abs(tu[-1]-tu[0])+.05; way += [0 if not TURN.get((name, i), ok) else 1 if g > 0 else -1]*n          # which side is the inside of the turn
        for j in range(n): parts.append((q[m*j//n:m*(j+1)//n+1], v[m*j//n:m*(j+1)//n+1]))
    S = [S[i] for i in own]; p = np.concatenate([q if i == 0 else q[1:] for i, (q, _) in enumerate(parts)])*[fx, 1]; d = np.concatenate([q if i == 0 else q[1:] for i, (_, q) in enumerate(parts)])*[fx, 1]
    kinds = [s[0] for s in S]; B = np.r_[0, np.cumsum([len(q)-1 for q, _ in parts])]; shut = math.dist(p[0], p[-1]) < .02 and a is None and b is None; lim = most(V, h); lean = max(-lim, min(lim, lean*GAIN)); n = len(p)
    l = soft(p, calm(p, max(-lim, min(lim, float(fixed))), V, h, k), V, h, k) if fixed is not None else steady(p, leans(np.concatenate([p[-90:-1], p, p[1:90]]), lean, (0, 0), V*k)[89:89+n]) if shut else soft(p, leans(p, lean, (a is not None, b is not None), V*k), V, h, k)
    if late:
        way_ = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; z = np.clip((way_-late[0])/late[1], 0, 1); l = l*z*z*(3-2*z)
        if len(late) > 2: z = np.clip((way_[-1]-way_-late[2])/late[3], 0, 1); l = l*z*z*(3-2*z)          # and stands upright again before the stroke ends in another one
    q = keep(np.concatenate([p[-90:-1], p, p[1:90]]), V, h, np.concatenate([l[-90:-1], l, l[1:90]]), k)[89:89+n] if shut else keep(p, V, h, l, k, fixed is not None and bool(WHOLE)); d = d/np.maximum(np.hypot(*d.T), 1e-9)[:, None]
    m = q-p; dm = np.gradient(q, axis=0); ds = np.maximum(np.hypot(*dm.T), 1e-9)[:, None]; still = np.hypot(*np.gradient(m, axis=0).T) < 1e-6; d = np.where(still[:, None], d, dm/ds); d /= np.hypot(*d.T)[:, None]
    R = max(V, h)*k*.5; cut = []; x0 = x1 = 0
    if not shut:
        for e, c, P, w in ((0, a, q[0], -d[0]), (1, b, q[-1], d[-1])):
            if c is None: cut.append(None); continue
            u = np.array([-w[1], w[0]]) if c == 'sq' else np.array([math.cos(math.radians(c)), math.sin(math.radians(c))]); cut.append(((p[0], p[-1])[e] if c != 'sq' else P, u)); s = abs(u[0]*w[1]-u[1]*w[0]); far = R*(1.4+1.6*abs(u@w)/max(s, .2)); t = np.arange(1, int(far/STEP)+2)[:, None]*STEP
            if e == 0: x0 = len(t); q = np.concatenate([(P+w*t)[::-1], q]); d = np.concatenate([np.repeat(-w[None], x0, 0), d]); l = np.concatenate([np.full(x0, l[0]), l])
            else: x1 = len(t); q = np.concatenate([q, P+w*t]); d = np.concatenate([d, np.repeat(w[None], x1, 0)]); l = np.concatenate([l, np.full(x1, l[-1])])
    f = np.arctan2(d[:, 0], -d[:, 1]); N = side(f, V, h, l, k); B = B+x0; out = []
    for sg in (1, -1):          # the left edge and the right edge
        E, at = loops(q+sg*N*(1 if thin is None or thin[0] not in (0, sg) else slim(q, thin)), d); v = np.gradient(E, axis=0); J = list(B); T = [None]*len(B); lo, hi = 0, len(E)-1; e0, e1 = E[0], E[-1]
        for e, c in enumerate(cut):
            if c is None: continue
            P, u = c; g = (E[:, 0]-P[0])*u[1]-(E[:, 1]-P[1])*u[0]; z = np.flatnonzero((g[:-1] > 0) != (g[1:] > 0))
            if not len(z): continue
            home = x0 if e == 0 else len(E)-1-x1; i = z[np.argmin(abs(z-home))]; t = g[i]/(g[i]-g[i+1]); X = E[i]+(E[i+1]-E[i])*t
            if e == 0: lo, e0 = i+1, X
            else: hi, e1 = i, X
        E = np.concatenate([[e0], E[lo:hi+1], [e1]]) if any(c is not None for c in cut) else E; sh = 1-lo if any(c is not None for c in cut) else 0; at = at if not sh and len(at) == len(E) else np.r_[0, at[lo:hi+1]+sh, len(E)-1]; dd = d if len(d) == len(E) else np.concatenate([[d[max(lo-1, 0)]], d[lo:hi+1], [d[min(hi+1, len(d)-1)]]])
        J = [min(max(j+sh, 0), len(E)-1) for j in J]; J[0], J[-1] = 0, len(E)-1; v = np.gradient(E, axis=0) if len(E) > 2 else dd
        if shut: v[0] = v[-1] = E[1]-E[-2]
        for i in range(len(J)):
            j = J[i]; c = dd[j]; ax = 0 if abs(c[0]) < .06 else 1 if abs(c[1]) < .06 else None
            if ax is not None and 0 < i < len(J)-1:
                reach = 45 if sg in (way[i-1], way[i]) else 20; w = [m for m in range(max(1, j-min(reach, (j-J[i-1])*2//3)), min(len(E)-1, j+min(reach, (J[i+1]-j)*2//3)+1)) if (E[m, ax]-E[m-1, ax])*(E[m+1, ax]-E[m, ax]) < 0]
                if w and 'L' not in (kinds[i-1], kinds[i]): j = J[i] = min(w, key=lambda m: abs(m-j))
            t = v[j].copy() if np.hypot(*v[j]) > 1e-6 else c.copy()
            if ax is not None and (abs(t[ax]) < .09*np.hypot(*t) or 0 < i < len(J)-1): t = np.zeros(2); t[1-ax] = math.copysign(1, c[1-ax])
            if 0 < i < len(J)-1 and 'L' in (kinds[i-1], kinds[i]): t = dd[j].copy()
            T[i] = t/np.hypot(*t)
        for i in range(1, len(J)): J[i] = max(J[i], J[i-1])
        ops = []; rho_ = ROUND[0]+(ROUND[1]-ROUND[0])*min(1, max(0, (V-10.5)/8)); PT, NEW = ease_in([E[j] for j in J], T, way, kinds, own, sg, rho_) if ROUND[0] and not shut else ([E[j] for j in J], {})
        i = -1
        while i+1 < len(J)-1:
            i += 1; i0 = i
            while way[i] and i+1 < len(kinds) and own[i+1] == own[i]: i += 1          # a quarter turn is one clean curve on both sides, without the corners a heavy pen would leave
            if i0 in NEW: z = NEW[i0]; ops.append(('C', *map(tuple, z))); continue
            Q = E[J[i0]:J[i+1]+1]
            if len(Q) > 1 and (math.dist(PT[i0], E[J[i0]]) > 1e-9 or math.dist(PT[i+1], E[J[i+1]]) > 1e-9): u0, u1 = T[i0], T[i+1]; Q = Q[((Q-PT[i0])@u0 > 1e-6) & ((PT[i+1]-Q)@u1 > 1e-6)] if len(Q) else Q; Q = np.concatenate([[PT[i0]], Q, [PT[i+1]]])
            Q = Q[np.r_[True, np.hypot(*np.diff(Q, axis=0).T) > 1e-6]] if len(Q) > 1 else Q
            if len(Q) < 2: Q = np.stack([PT[i0], PT[i+1]])
            if kinds[i] == 'L': ops.append(('L', tuple(PT[i]), tuple(PT[i+1]))); continue
            c1, c2, z, _ = cubic(Q, T[i0], -T[i+1], .22 if NEW and any(j in (i0-1, i+1) or own[j] in (own[i0-1] if i0 else -1, own[min(i+1, len(own)-1)]) for j in NEW) else 0); ops.append(('C', tuple(Q[0]), tuple(c1), tuple(c2), tuple(z)))
        out.append(ops)
    Lf, Rt = out; back = lambda o: [(z[0], *reversed(z[1:])) for z in reversed(o)]; pt = lambda z: tuple(map(float, z))
    def closed(o, hole):
        p = Path(); p.p = [('M', pt(o[0][1]))]+[(z[0], *map(pt, z[2:])) for z in o]; p.x, p.y = p.p[-1][-1]; p.hole = hole; return p
    area = lambda o: sum(z[1][0]*z[-1][1]-z[-1][0]*z[1][1] for z in o)/2
    if shut:
        L_, R_ = (Lf, Rt) if area(Lf) > 0 or area(Rt) > 0 else (back(Lf), back(Rt)); o, i = (L_, R_) if abs(area(L_)) > abs(area(R_)) else (R_, L_); return [closed(o, False), closed(back(i), True)]
    def cap(P, w, l, rev):
        """the round of the pen itself, from one edge to the other"""
        g = math.atan2(w[1], w[0]); l = max(-most(V, h, .322), min(most(V, h, .322), l)); F = np.linspace(g+math.pi/2, g-math.pi/2, 61); Q = P+side(F, V, h, np.full(61, l), k); o = []
        tg = lambda i: np.array([math.sin(F[i]), -math.cos(F[i])])
        for i, j in ((0, 30), (30, 60)): c1, c2, z, _ = cubic(Q[i:j+1], tg(i), -tg(j)); o.append(('C', tuple(Q[i]), tuple(c1), tuple(c2), tuple(z)))
        return o
    o = list(Rt)+(back(cap(q[-1], d[-1], l[-1], 0)) if b is None else [('L', Rt[-1][-1], Lf[-1][-1])])+back(Lf)+(back(cap(q[0], -d[0], l[0], 0)) if a is None else [])
    z = closed(o, False); z.ends = ((pt(Lf[0][1]), pt(Rt[0][1])), (pt(Lf[-1][-1]), pt(Rt[-1][-1]))); return [z]
